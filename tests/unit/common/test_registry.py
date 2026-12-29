"""Model registry (AI-070): artefact store, hash check, champion read and Phase 1 fallback."""

import hashlib
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from common import registry
from common.registry import (
    ArtifactError,
    ArtifactStore,
    FallbackReason,
    LoadedModel,
    ModelKey,
    ModelVersion,
    NoChampion,
    RegistryError,
    load_champion,
    read_champion,
    resolve_champion,
)

TRAINED = datetime(2026, 11, 1, tzinfo=UTC)
NO_DB: Any = object()  # the fake `core_of` below never touches it


class _Rows:
    def __init__(self, rows: list[dict[str, Any]]) -> None:
        self._rows = rows

    def execute(self, _statement: object) -> _Rows:
        return self

    def mappings(self) -> list[dict[str, Any]]:
        return self._rows


def _row(version_id: int, version_no: int = 1) -> dict[str, Any]:
    return {
        "id": version_id,
        "version_no": version_no,
        "status": "CHAMPION",
        "artifact_path": f"M2_SERVICE_TIME/v{version_no}/model.bin",
        "artifact_sha256": None,
        "trained_at": TRAINED,
        "deployed_at": TRAINED,
    }


def _fake_db(monkeypatch: pytest.MonkeyPatch, rows: list[dict[str, Any]]) -> None:
    monkeypatch.setattr(registry, "core_of", lambda _connection: _Rows(rows))


def test_save_then_load_verifies_the_hash(tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    expected = hashlib.sha256(b"model bytes").hexdigest()
    path = store.path_for(ModelKey.M2_SERVICE_TIME, 3, expected)
    digest = store.save(path, b"model bytes")

    assert digest == expected
    assert path == f"M2_SERVICE_TIME/v3/model-{digest[:12]}.bin"
    assert (tmp_path / f"{path}.sha256").read_text().strip() == digest
    assert store.load(path) == (b"model bytes", digest)


def test_a_changed_artefact_fails_its_hash(tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    store.save("M2_SERVICE_TIME/v1/model.bin", b"original")
    (tmp_path / "M2_SERVICE_TIME/v1/model.bin").write_bytes(b"tampered")

    with pytest.raises(ArtifactError, match="mismatch"):
        store.load("M2_SERVICE_TIME/v1/model.bin")


def test_missing_artefact_or_hash_is_an_error(tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    with pytest.raises(ArtifactError, match="artefact missing"):
        store.load("M2_SERVICE_TIME/v1/model.bin")
    store.save("M2_SERVICE_TIME/v1/model.bin", b"x")
    (tmp_path / "M2_SERVICE_TIME/v1/model.bin.sha256").unlink()
    with pytest.raises(ArtifactError, match="hash missing"):
        store.load("M2_SERVICE_TIME/v1/model.bin")


def test_an_artefact_is_never_overwritten(tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    store.save("M4_DELAY_RISK/v1/model.bin", b"first")
    with pytest.raises(ArtifactError, match="already exists"):
        store.save("M4_DELAY_RISK/v1/model.bin", b"second")
    assert store.load("M4_DELAY_RISK/v1/model.bin")[0] == b"first"


@pytest.mark.parametrize(
    "path",
    ["", "/etc/model.bin", "../outside.bin", "a/../../outside.bin", "C:/model.bin", "s3://b/m"],
)
def test_paths_outside_the_store_are_refused(tmp_path: Path, path: str) -> None:
    with pytest.raises(ArtifactError):
        ArtifactStore(tmp_path / "store").load(path)


def test_version_number_must_be_positive(tmp_path: Path) -> None:
    with pytest.raises(ArtifactError):
        ArtifactStore(tmp_path).path_for(ModelKey.M3_DEMAND_FORECAST, 0, "0" * 64)


def test_read_champion_returns_the_row(monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_db(monkeypatch, [_row(7, 2)])

    assert read_champion(NO_DB, ModelKey.M2_SERVICE_TIME) == ModelVersion(
        7, ModelKey.M2_SERVICE_TIME, 2, "CHAMPION", "M2_SERVICE_TIME/v2/model.bin", TRAINED, TRAINED
    )


def test_two_champions_are_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    _fake_db(monkeypatch, [_row(7), _row(8, 2)])
    with pytest.raises(RegistryError, match="2 CHAMPION versions"):
        read_champion(NO_DB, ModelKey.M2_SERVICE_TIME)


def test_no_champion_falls_back_to_phase_1(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _fake_db(monkeypatch, [])
    assert load_champion(NO_DB, ModelKey.M4_DELAY_RISK, ArtifactStore(tmp_path)) is None


def test_champion_loads_with_verified_artefact(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    store = ArtifactStore(tmp_path)
    digest = store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
    _fake_db(monkeypatch, [_row(7)])
    loaded = load_champion(NO_DB, ModelKey.M2_SERVICE_TIME, store)

    assert loaded is not None
    assert (loaded.version.id, loaded.artifact, loaded.sha256) == (7, b"weights", digest)


def test_champion_with_a_damaged_artefact_raises(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _fake_db(monkeypatch, [_row(7)])
    with pytest.raises(ArtifactError):
        load_champion(NO_DB, ModelKey.M2_SERVICE_TIME, ArtifactStore(tmp_path))


# --- AI-070 completion: the fallback result, never a crash (registry-completion) -------------


def _events(caplog: pytest.LogCaptureFixture) -> list[dict[str, Any]]:
    return [
        {**getattr(r, "fields", {}), "event": r.getMessage(), "level": r.levelno}
        for r in caplog.records
        if hasattr(r, "fields")
    ]


@pytest.mark.parametrize("model_key", list(ModelKey))
def test_every_model_user_gets_the_phase_1_fallback_without_a_champion(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
    model_key: ModelKey,
) -> None:
    # One model user per key: M2 → B3, M3 → A7, M4 → B4, FORECAST_BIAS_CORRECTION → C4.
    caplog.set_level(logging.INFO, logger="common.runtime")
    _fake_db(monkeypatch, [])

    result = resolve_champion(NO_DB, model_key, ArtifactStore(tmp_path))

    assert result == NoChampion(model_key, FallbackReason.NO_CHAMPION, None)
    [event] = [e for e in _events(caplog) if e["event"] == "model_champion_fallback"]
    assert (event["model_key"], event["reason"], event["level"]) == (
        model_key.value,
        "NO_CHAMPION",
        logging.INFO,
    )


def test_a_tampered_artefact_is_refused_and_the_fallback_is_used(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO, logger="common.runtime")
    store = ArtifactStore(tmp_path)
    store.save("M2_SERVICE_TIME/v1/model.bin", b"original")
    (tmp_path / "M2_SERVICE_TIME/v1/model.bin").write_bytes(b"tampered")
    _fake_db(monkeypatch, [_row(7)])

    result = resolve_champion(NO_DB, ModelKey.M2_SERVICE_TIME, store)

    assert result == NoChampion(ModelKey.M2_SERVICE_TIME, FallbackReason.HASH_MISMATCH, 7)
    [event] = [e for e in _events(caplog) if e["event"] == "model_champion_fallback"]
    assert (event["reason"], event["model_version_id"], event["level"]) == (
        "HASH_MISMATCH",
        7,
        logging.ERROR,
    )


def test_a_missing_artefact_or_hash_falls_back(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    store = ArtifactStore(tmp_path)
    _fake_db(monkeypatch, [_row(7)])
    missing = resolve_champion(NO_DB, ModelKey.M2_SERVICE_TIME, store)
    assert isinstance(missing, NoChampion)
    assert missing.reason is FallbackReason.ARTIFACT_MISSING

    store.save("M2_SERVICE_TIME/v1/model.bin", b"x")
    (tmp_path / "M2_SERVICE_TIME/v1/model.bin.sha256").unlink()
    no_hash = resolve_champion(NO_DB, ModelKey.M2_SERVICE_TIME, store)
    assert isinstance(no_hash, NoChampion)
    assert no_hash.reason is FallbackReason.HASH_MISSING


def test_an_unsafe_artifact_path_falls_back(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    row = {**_row(7), "artifact_path": "../outside/model.bin"}
    _fake_db(monkeypatch, [row])
    result = resolve_champion(NO_DB, ModelKey.M2_SERVICE_TIME, ArtifactStore(tmp_path))
    assert result == NoChampion(ModelKey.M2_SERVICE_TIME, FallbackReason.UNSAFE_PATH, 7)


def test_two_champions_fall_back_instead_of_crashing_the_worker(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _fake_db(monkeypatch, [_row(7), _row(8, 2)])
    result = resolve_champion(NO_DB, ModelKey.M2_SERVICE_TIME, ArtifactStore(tmp_path))
    assert result == NoChampion(ModelKey.M2_SERVICE_TIME, FallbackReason.MULTIPLE_CHAMPIONS, None)


def test_a_sound_champion_is_resolved(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    digest = store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
    _fake_db(monkeypatch, [_row(7)])

    result = resolve_champion(NO_DB, ModelKey.M2_SERVICE_TIME, store)

    assert isinstance(result, LoadedModel)
    assert (result.version.id, result.artifact, result.sha256) == (7, b"weights", digest)


@pytest.mark.parametrize("recorded", [b"weights", b"original"])
def test_the_database_hash_is_checked_too(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, recorded: bytes
) -> None:
    # The sidecar matches the file in both cases; only `artifact_sha256` (DEC-65) can differ.
    store = ArtifactStore(tmp_path)
    store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
    in_database = hashlib.sha256(recorded).hexdigest()
    _fake_db(monkeypatch, [{**_row(7), "artifact_sha256": in_database}])

    result = resolve_champion(NO_DB, ModelKey.M2_SERVICE_TIME, store)

    if recorded == b"weights":
        assert isinstance(result, LoadedModel)
        assert result.version.artifact_sha256 == in_database
    else:
        assert result == NoChampion(ModelKey.M2_SERVICE_TIME, FallbackReason.HASH_MISMATCH, 7)
        with pytest.raises(ArtifactError, match="artifact_sha256"):
            load_champion(NO_DB, ModelKey.M2_SERVICE_TIME, store)


def test_artifact_errors_carry_their_reason(tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    with pytest.raises(ArtifactError) as missing:
        store.load("M2_SERVICE_TIME/v1/model.bin")
    assert missing.value.reason is FallbackReason.ARTIFACT_MISSING
    with pytest.raises(ArtifactError) as unsafe:
        store.load("/etc/passwd")
    assert unsafe.value.reason is FallbackReason.UNSAFE_PATH


def test_saving_the_same_bytes_again_is_accepted_without_rewriting(tmp_path: Path) -> None:
    # A register whose commit failed leaves the file behind; the retry writes the same bytes.
    store = ArtifactStore(tmp_path)
    first = store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
    target = tmp_path / "M2_SERVICE_TIME/v1/model.bin"
    before = target.stat().st_mtime_ns

    assert store.save("M2_SERVICE_TIME/v1/model.bin", b"weights") == first
    assert target.stat().st_mtime_ns == before
    with pytest.raises(ArtifactError, match="already exists"):
        store.save("M2_SERVICE_TIME/v1/model.bin", b"other weights")


def test_a_save_that_stopped_halfway_can_be_repeated(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    store = ArtifactStore(tmp_path)
    write = registry._atomic_write
    calls: list[Path] = []

    def stops_after_one(target: Path, data: bytes) -> None:
        if calls:
            raise OSError("disk gone")
        calls.append(target)
        write(target, data)

    monkeypatch.setattr(registry, "_atomic_write", stops_after_one)
    with pytest.raises(OSError, match="disk gone"):
        store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
    monkeypatch.setattr(registry, "_atomic_write", write)

    digest = store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
    assert store.load("M2_SERVICE_TIME/v1/model.bin") == (b"weights", digest)


def test_an_unreadable_artefact_falls_back(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
    _fake_db(monkeypatch, [_row(7)])

    def denied(_self: Path) -> bytes:
        raise PermissionError("denied")

    monkeypatch.setattr(Path, "read_bytes", denied)
    result = resolve_champion(NO_DB, ModelKey.M2_SERVICE_TIME, store)
    assert result == NoChampion(ModelKey.M2_SERVICE_TIME, FallbackReason.ARTIFACT_UNREADABLE, 7)


def test_a_corrupt_hash_file_falls_back(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
    (tmp_path / "M2_SERVICE_TIME/v1/model.bin.sha256").write_bytes("é".encode())
    _fake_db(monkeypatch, [_row(7)])

    result = resolve_champion(NO_DB, ModelKey.M2_SERVICE_TIME, store)
    assert result == NoChampion(ModelKey.M2_SERVICE_TIME, FallbackReason.HASH_MISMATCH, 7)


def test_an_unreadable_hash_file_falls_back(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    store = ArtifactStore(tmp_path)
    store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
    _fake_db(monkeypatch, [_row(7)])

    def denied(_self: Path, *_args: object, **_kwargs: object) -> str:
        raise PermissionError("denied")

    monkeypatch.setattr(Path, "read_text", denied)
    result = resolve_champion(NO_DB, ModelKey.M2_SERVICE_TIME, store)
    assert result == NoChampion(ModelKey.M2_SERVICE_TIME, FallbackReason.ARTIFACT_UNREADABLE, 7)


def test_saving_over_a_file_with_a_corrupt_hash_is_refused(tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)
    store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
    (tmp_path / "M2_SERVICE_TIME/v1/model.bin.sha256").write_bytes("é".encode())
    with pytest.raises(ArtifactError, match="already exists"):
        store.save("M2_SERVICE_TIME/v1/model.bin", b"weights")
