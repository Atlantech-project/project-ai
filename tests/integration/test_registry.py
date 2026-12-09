"""Model registry against MySQL (AI-070): the one-champion rule, the champion read, the fallback,
and register / promote."""

from collections.abc import Iterator
from datetime import datetime
from pathlib import Path
from typing import Any

import pymysql
import pytest
import sqlalchemy as sa

from common.config import WorkerPart, load_env_settings
from common.db.connection import WorkerConnection, connect_worker, dispose_engines
from common.registry import (
    ArtifactStore,
    FallbackReason,
    ModelKey,
    NoChampion,
    RegistryError,
    promote,
    read_champion,
    register_version,
    resolve_champion,
)
from tests.support.port_db import PortDatabase, seed_row

pytestmark = pytest.mark.integration

TRAINED = datetime(2026, 11, 1)  # noqa: DTZ001 - MySQL DATETIME holds UTC without an offset


@pytest.fixture(autouse=True)
def fresh_sessions() -> Iterator[None]:
    yield
    dispose_engines()


@pytest.fixture
def root(port_db: PortDatabase) -> Iterator[pymysql.connections.Connection[Any]]:
    conn = port_db.root()
    try:
        yield conn
    finally:
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM `ml_model_versions`")
                cursor.execute("DELETE FROM `ml_models`")
            conn.commit()
        finally:
            conn.close()


@pytest.fixture
def worker(port_db: PortDatabase, root: Any) -> Iterator[WorkerConnection]:
    settings = load_env_settings(port_db.worker_env(WorkerPart.PART2), WorkerPart.PART2)
    connection = connect_worker(settings)
    try:
        yield connection
    finally:
        connection.rollback()
        connection.close()


def _version(root: Any, model_id: int, version_no: int, status: str) -> int:
    return seed_row(
        root,
        "ml_model_versions",
        ml_model_id=model_id,
        version_no=version_no,
        status=status,
        artifact_path=f"M2_SERVICE_TIME/v{version_no}/model.bin",
        trained_at=TRAINED,
        deployed_at=TRAINED if status == "CHAMPION" else None,
    )


def test_the_schema_allows_one_champion_per_model(root: Any) -> None:
    model = seed_row(root, "ml_models", model_key="M2_SERVICE_TIME", algorithm_family="LightGBM")
    _version(root, model, 1, "CHAMPION")
    with pytest.raises(pymysql.err.IntegrityError):
        _version(root, model, 2, "CHAMPION")
    root.rollback()


def test_worker_reads_the_champion_or_none(root: Any, worker: WorkerConnection) -> None:
    model = seed_row(root, "ml_models", model_key="M2_SERVICE_TIME", algorithm_family="LightGBM")
    _version(root, model, 1, "CHALLENGER")
    assert read_champion(worker, ModelKey.M2_SERVICE_TIME) is None
    worker.rollback()

    champion = _version(root, model, 2, "CHAMPION")
    found = read_champion(worker, ModelKey.M2_SERVICE_TIME)
    assert found is not None
    assert (found.id, found.version_no, found.status) == (champion, 2, "CHAMPION")
    assert read_champion(worker, ModelKey.M4_DELAY_RISK) is None


# --- AI-070 completion: register and promote (write side, blocked on INT-B6 in production) ----
#
# No worker account may write `ml_model_versions` until the DEC-08 retraining grants (INT-B6)
# exist, so these tests write through the test database's own admin account, and one test shows
# that the real `w_part3` account is refused.

NOW = datetime(2026, 12, 9, 12)  # noqa: DTZ001 - MySQL DATETIME holds UTC without an offset


@pytest.fixture
def admin(port_db: PortDatabase, root: Any) -> Iterator[WorkerConnection]:
    """A session on the test database's admin account, the only one that may register today."""
    env = port_db.worker_env(WorkerPart.PART3)
    env["AI_DB_USER_PART3"] = port_db.service.mysql_user
    env["AI_DB_PASSWORD_PART3"] = port_db.service.mysql_password
    connection = connect_worker(load_env_settings(env, WorkerPart.PART3))
    try:
        yield connection
    finally:
        connection.rollback()
        connection.close()


def _statuses(root: Any) -> list[tuple[int, str, Any, Any]]:
    root.commit()  # a fresh snapshot
    with root.cursor() as cursor:
        cursor.execute(
            "SELECT version_no, status, deployed_at, retired_at FROM `ml_model_versions`"
            " ORDER BY version_no"
        )
        return [tuple(row) for row in cursor.fetchall()]


def _m2(root: Any) -> int:
    model = seed_row(root, "ml_models", model_key="M2_SERVICE_TIME", algorithm_family="LightGBM")
    root.commit()
    return model


def test_register_writes_the_artefact_its_hash_and_a_challenger(
    root: Any, admin: WorkerConnection, tmp_path: Path
) -> None:
    _m2(root)
    store = ArtifactStore(tmp_path)

    first = register_version(admin, ModelKey.M2_SERVICE_TIME, store, b"v1", trained_at=TRAINED)
    second = register_version(admin, ModelKey.M2_SERVICE_TIME, store, b"v2", trained_at=TRAINED)
    admin.commit()

    assert (first.version_no, first.status, first.deployed_at) == (1, "CHALLENGER", None)
    assert (second.version_no, second.artifact_path) == (2, "M2_SERVICE_TIME/v2/model.bin")
    assert store.load(second.artifact_path)[0] == b"v2"
    assert (tmp_path / "M2_SERVICE_TIME/v2/model.bin.sha256").is_file()
    assert [(v, s) for v, s, _, _ in _statuses(root)] == [(1, "CHALLENGER"), (2, "CHALLENGER")]


def test_register_refuses_a_model_without_its_ml_models_row(
    admin: WorkerConnection, tmp_path: Path
) -> None:
    with pytest.raises(RegistryError, match="no ml_models row"):
        register_version(
            admin, ModelKey.M4_DELAY_RISK, ArtifactStore(tmp_path), b"x", trained_at=TRAINED
        )
    assert not any(tmp_path.iterdir())


def test_promote_leaves_exactly_one_champion(
    root: Any, admin: WorkerConnection, tmp_path: Path
) -> None:
    _m2(root)
    store = ArtifactStore(tmp_path)
    v1 = register_version(admin, ModelKey.M2_SERVICE_TIME, store, b"v1", trained_at=TRAINED)
    v2 = register_version(admin, ModelKey.M2_SERVICE_TIME, store, b"v2", trained_at=TRAINED)
    admin.commit()

    promote(admin, ModelKey.M2_SERVICE_TIME, v1.id, now=NOW)
    admin.commit()
    assert _statuses(root) == [(1, "CHAMPION", NOW, None), (2, "CHALLENGER", None, None)]

    later = datetime(2026, 12, 10, 8)  # noqa: DTZ001
    promoted = promote(admin, ModelKey.M2_SERVICE_TIME, v2.id, now=later)
    admin.commit()

    assert (promoted.status, promoted.deployed_at) == ("CHAMPION", later)
    assert _statuses(root) == [(1, "ARCHIVED", NOW, later), (2, "CHAMPION", later, None)]
    assert [s for _, s, _, _ in _statuses(root)].count("CHAMPION") == 1


def test_promote_refuses_a_version_that_is_not_a_challenger(
    root: Any, admin: WorkerConnection, tmp_path: Path
) -> None:
    model = _m2(root)
    champion = _version(root, model, 1, "CHAMPION")
    rejected = _version(root, model, 2, "REJECTED")
    root.commit()

    with pytest.raises(RegistryError, match="not a CHALLENGER"):
        promote(admin, ModelKey.M2_SERVICE_TIME, rejected, now=NOW)
    with pytest.raises(RegistryError, match="not a CHALLENGER"):
        promote(admin, ModelKey.M4_DELAY_RISK, champion, now=NOW)
    admin.rollback()
    assert [(v, s) for v, s, _, _ in _statuses(root)] == [(1, "CHAMPION"), (2, "REJECTED")]


def test_the_part3_worker_account_cannot_register_yet(
    port_db: PortDatabase, root: Any, tmp_path: Path
) -> None:
    # INT-B6: DEC-08 gives w_part3 no INSERT on ml_model_versions until retraining is built.
    _m2(root)
    settings = load_env_settings(port_db.worker_env(WorkerPart.PART3), WorkerPart.PART3)
    connection = connect_worker(settings)
    try:
        with pytest.raises(sa.exc.DBAPIError, match="1142"):
            register_version(
                connection,
                ModelKey.M2_SERVICE_TIME,
                ArtifactStore(tmp_path),
                b"x",
                trained_at=TRAINED,
            )
    finally:
        connection.rollback()
        connection.close()


def test_a_tampered_champion_falls_back_end_to_end(
    root: Any, worker: WorkerConnection, tmp_path: Path
) -> None:
    model = _m2(root)
    store = ArtifactStore(tmp_path)
    store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
    (tmp_path / "M2_SERVICE_TIME/v1/model.bin").write_bytes(b"tampered")
    version = _version(root, model, 1, "CHAMPION")
    root.commit()

    result = resolve_champion(worker, ModelKey.M2_SERVICE_TIME, store)

    assert result == NoChampion(ModelKey.M2_SERVICE_TIME, FallbackReason.HASH_MISMATCH, version)
