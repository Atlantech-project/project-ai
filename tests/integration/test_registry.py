"""Model registry against MySQL (AI-070): the one-champion rule, the champion read, the fallback,
and registering a version as `w_part3` (DEC-65)."""

import hashlib
import json
import threading
import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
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
    ModelVersion,
    NoChampion,
    RegistryError,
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


# --- Registering a version as the real `w_part3` account (DEC-65) ------------------------------


def _part3(port_db: PortDatabase) -> WorkerConnection:
    """A `w_part3` session with its own engine: one engine's pool allows only two sessions."""
    connection = connect_worker(
        load_env_settings(port_db.worker_env(WorkerPart.PART3), WorkerPart.PART3)
    )
    dispose_engines()  # forgets the engine; a session in use stays open
    return connection


@pytest.fixture
def part3(port_db: PortDatabase, root: Any) -> Iterator[WorkerConnection]:
    connection = _part3(port_db)
    try:
        yield connection
    finally:
        connection.rollback()
        connection.close()


@pytest.fixture
def other_part3(port_db: PortDatabase, root: Any) -> Iterator[WorkerConnection]:
    connection = _part3(port_db)
    try:
        yield connection
    finally:
        connection.rollback()
        connection.close()


def _rows(root: Any) -> list[dict[str, Any]]:
    root.commit()  # a fresh snapshot
    with root.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute("SELECT * FROM `ml_model_versions` ORDER BY version_no")
        return list(cursor.fetchall())


def _m2(root: Any) -> int:
    model = seed_row(root, "ml_models", model_key="M2_SERVICE_TIME", algorithm_family="LightGBM")
    root.commit()
    return model


def _register(connection: WorkerConnection, store: ArtifactStore, data: bytes) -> ModelVersion:
    return register_version(connection, ModelKey.M2_SERVICE_TIME, store, data, trained_at=TRAINED)


def _wait_until_blocked(root: Any) -> None:
    """Return once MySQL reports a session waiting for a row lock."""
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        root.commit()
        with root.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM information_schema.innodb_trx WHERE trx_state = 'LOCK WAIT'"
            )
            if cursor.fetchone()[0]:
                return
        time.sleep(0.15)  # innodb_trx is refreshed every 0.1 s
    pytest.fail("the second registration never waited for the first")


def test_part3_registers_challengers_with_their_hash(
    root: Any, part3: WorkerConnection, tmp_path: Path
) -> None:
    _m2(root)
    store = ArtifactStore(tmp_path)

    first = _register(part3, store, b"v1")
    second = register_version(
        part3,
        ModelKey.M2_SERVICE_TIME,
        store,
        b"v2",
        trained_at=TRAINED,
        hyperparameters={"num_leaves": 31},
        training_window=(datetime(2026, 1, 1), datetime(2026, 10, 1)),  # noqa: DTZ001
        training_row_count=500,
    )
    part3.commit()

    assert (first.version_no, first.status, first.deployed_at) == (1, "CHALLENGER", None)
    rows = _rows(root)
    assert [r["id"] for r in rows] == [first.id, second.id]
    for row, version, data in zip(rows, (first, second), (b"v1", b"v2"), strict=True):
        digest = hashlib.sha256(data).hexdigest()
        assert row["version_no"] == version.version_no
        assert (row["status"], row["deployed_at"], row["retired_at"]) == ("CHALLENGER", None, None)
        assert row["artifact_sha256"] == version.artifact_sha256 == digest
        assert row["artifact_path"] == version.artifact_path
        assert store.load(row["artifact_path"], row["artifact_sha256"]) == (data, digest)
    assert json.loads(rows[1]["hyperparameters"]) == {"num_leaves": 31}
    assert rows[1]["training_row_count"] == 500


def test_registering_leaves_the_champion_unchanged(
    root: Any, part3: WorkerConnection, tmp_path: Path
) -> None:
    model = _m2(root)
    _version(root, model, 1, "CHAMPION")
    [before] = _rows(root)

    registered = _register(part3, ArtifactStore(tmp_path), b"new")
    part3.commit()

    champion, challenger = _rows(root)
    assert champion == before
    assert (challenger["version_no"], challenger["status"]) == (2, "CHALLENGER")
    found = read_champion(part3, ModelKey.M2_SERVICE_TIME)
    assert found is not None
    assert found.id == champion["id"] != registered.id


def test_register_refuses_a_model_without_its_ml_models_row(
    part3: WorkerConnection, tmp_path: Path
) -> None:
    with pytest.raises(RegistryError, match="no ml_models row"):
        register_version(
            part3, ModelKey.M4_DELAY_RISK, ArtifactStore(tmp_path), b"x", trained_at=TRAINED
        )
    assert not any(tmp_path.iterdir())


@pytest.mark.parametrize(("first_commits", "second_gets"), [(True, 2), (False, 1)])
def test_two_registrations_racing_for_one_number(
    root: Any,
    part3: WorkerConnection,
    other_part3: WorkerConnection,
    tmp_path: Path,
    first_commits: bool,
    second_gets: int,
) -> None:
    _m2(root)
    store = ArtifactStore(tmp_path)
    assert _register(part3, store, b"first").version_no == 1  # written, not committed yet

    with ThreadPoolExecutor(1) as pool:
        waiting = pool.submit(_register, other_part3, store, b"second")
        try:
            _wait_until_blocked(root)
        finally:
            if first_commits:
                part3.commit()
            else:
                part3.rollback()  # its file stays behind and must not stop the second one
        second = waiting.result(timeout=30)
    other_part3.commit()

    assert second.version_no == second_gets
    assert store.load(second.artifact_path, second.artifact_sha256)[0] == b"second"
    assert [r["version_no"] for r in _rows(root)] == list(range(1, second_gets + 1))


def test_a_session_with_an_old_snapshot_still_registers(
    root: Any, part3: WorkerConnection, other_part3: WorkerConnection, tmp_path: Path
) -> None:
    _m2(root)
    store = ArtifactStore(tmp_path)
    assert read_champion(part3, ModelKey.M2_SERVICE_TIME) is None  # its snapshot starts here
    for data in (b"a", b"b"):
        _register(other_part3, store, data)
        other_part3.commit()

    late = _register(part3, store, b"late")
    part3.commit()

    assert late.version_no == 3
    assert [r["version_no"] for r in _rows(root)] == [1, 2, 3]


def test_four_registrations_at_once_get_four_numbers(
    port_db: PortDatabase, root: Any, tmp_path: Path
) -> None:
    # Three or more colliding on one number can deadlock. MySQL then rolls one back completely,
    # and its caller runs the transaction again, as `run` does here.
    _m2(root)
    store = ArtifactStore(tmp_path)
    sessions = [_part3(port_db) for _ in range(4)]
    start = threading.Barrier(4)

    def run(index: int) -> ModelVersion:
        # Every session takes its snapshot before any of them registers.
        assert read_champion(sessions[index], ModelKey.M2_SERVICE_TIME) is None
        start.wait(timeout=20)
        while True:
            try:
                version = _register(sessions[index], store, f"model {index}".encode())
                sessions[index].commit()
                return version
            except sa.exc.OperationalError as error:
                if getattr(error.orig, "args", (None,))[0] != 1213:
                    raise
                sessions[index].rollback()

    try:
        with ThreadPoolExecutor(4) as pool:
            versions = list(pool.map(run, range(4)))
    finally:
        for session in sessions:
            session.rollback()
            session.close()

    assert sorted(v.version_no for v in versions) == [1, 2, 3, 4]
    assert [r["version_no"] for r in _rows(root)] == [1, 2, 3, 4]
    for index, version in enumerate(versions):
        stored = store.load(version.artifact_path, version.artifact_sha256)[0]
        assert stored == f"model {index}".encode()


def test_another_database_error_is_not_retried(
    root: Any, part3: WorkerConnection, tmp_path: Path
) -> None:
    _m2(root)
    with pytest.raises(sa.exc.DBAPIError, match="chk_mlv_version"):
        register_version(
            part3,
            ModelKey.M2_SERVICE_TIME,
            ArtifactStore(tmp_path),
            b"x",
            trained_at=TRAINED,
            training_row_count=-1,
        )
    part3.rollback()
    assert not any(tmp_path.iterdir())
    assert _rows(root) == []


def test_a_champion_that_does_not_match_its_database_hash_falls_back(
    root: Any, worker: WorkerConnection, tmp_path: Path
) -> None:
    # The file and its sidecar were replaced together, so only the database can tell.
    model = _m2(root)
    store = ArtifactStore(tmp_path)
    store.save("M2_SERVICE_TIME/v1/model.bin", b"replaced")
    version = seed_row(
        root,
        "ml_model_versions",
        ml_model_id=model,
        version_no=1,
        status="CHAMPION",
        artifact_path="M2_SERVICE_TIME/v1/model.bin",
        artifact_sha256=hashlib.sha256(b"original").hexdigest(),
        trained_at=TRAINED,
        deployed_at=TRAINED,
    )
    root.commit()

    result = resolve_champion(worker, ModelKey.M2_SERVICE_TIME, store)

    assert result == NoChampion(ModelKey.M2_SERVICE_TIME, FallbackReason.HASH_MISMATCH, version)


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
