"""Model registry (AI-070): the CHAMPION version per model key, and its artefact on the local
volume with a hash check.

- `read_champion` reads `ml_models` and `ml_model_versions` (every worker may read them).
- `resolve_champion` is what a model user calls: the champion with its verified artefact, or a
  `NoChampion` with its reason (no CHAMPION row, missing or unsafe artefact, missing or wrong
  hash), logged, so the caller takes its Phase 1 / CT-10 path (rule, formula or NULL). It never
  raises for those cases, so a damaged model never crashes a worker and is never used.
- `load_champion` is the strict form: `None` without a champion, `ArtifactError` on a damaged one.
- `ArtifactStore` keeps artefacts under one root directory on the local volume (D8: never
  uploaded anywhere). Each artefact has a SHA-256 sidecar file next to it, and its row holds the
  same hash in `artifact_sha256` (DEC-65); a load checks both, or only the sidecar when the row
  has none. `artifact_path` is relative to the root.

- `register_version` writes a new artefact (and its hash) and inserts its row, which MySQL makes a
  CHALLENGER (DEC-65). Promotion to CHAMPION is the Backend's, after a human review. Phase 1
  methods (rules and formulas) get no version rows.
"""

import hashlib
import logging
import os
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path, PurePosixPath
from typing import Any, Final

import sqlalchemy as sa

from common.config import WorkerPart
from common.db.connection import core_of
from common.db.repository import WorkerRepository
from common.db.tables import ML_MODEL_VERSIONS, ML_MODELS
from common.runtime.logs import log_event
from common.runtime.runs import Connection

HASH_SUFFIX: Final = ".sha256"
CHAMPION: Final = "CHAMPION"
CHALLENGER: Final = "CHALLENGER"
FALLBACK_EVENT: Final = "model_champion_fallback"
_DUPLICATE_ENTRY: Final = 1062
_VERSION_KEY: Final = "uq_mlv_model_version"
_NAME_HASH_LENGTH: Final = 12


class ModelKey(StrEnum):
    """`ml_models.model_key` (schema ENUM)."""

    M2_SERVICE_TIME = "M2_SERVICE_TIME"
    M3_DEMAND_FORECAST = "M3_DEMAND_FORECAST"
    M4_DELAY_RISK = "M4_DELAY_RISK"
    FORECAST_BIAS_CORRECTION = "FORECAST_BIAS_CORRECTION"


class FallbackReason(StrEnum):
    """Why a model user gets no champion and takes its Phase 1 / CT-10 path."""

    NO_CHAMPION = "NO_CHAMPION"
    MULTIPLE_CHAMPIONS = "MULTIPLE_CHAMPIONS"
    UNSAFE_PATH = "UNSAFE_PATH"
    ARTIFACT_MISSING = "ARTIFACT_MISSING"
    HASH_MISSING = "HASH_MISSING"
    HASH_MISMATCH = "HASH_MISMATCH"
    ARTIFACT_UNREADABLE = "ARTIFACT_UNREADABLE"


class RegistryError(RuntimeError):
    """The registry rows break a rule the schema should already hold (for example two CHAMPIONs),
    or a register request does not fit them."""


class ArtifactError(RuntimeError):
    """An artefact path is unsafe, or the file or its hash is missing or does not match."""

    def __init__(self, message: str, reason: FallbackReason | None = None) -> None:
        super().__init__(message)
        self.reason = reason


@dataclass(frozen=True)
class ModelVersion:
    id: int
    model_key: ModelKey
    version_no: int
    status: str
    artifact_path: str
    trained_at: datetime
    deployed_at: datetime | None
    artifact_sha256: str | None = None


@dataclass(frozen=True)
class LoadedModel:
    version: ModelVersion
    artifact: bytes
    sha256: str


@dataclass(frozen=True)
class NoChampion:
    """No usable champion: the caller runs its Phase 1 path. `version_id` names a damaged one."""

    model_key: ModelKey
    reason: FallbackReason
    version_id: int | None


def read_champion(connection: Connection, model_key: ModelKey) -> ModelVersion | None:
    """The CHAMPION version of a model, or None. More than one is a `RegistryError`."""
    m, v = ML_MODELS, ML_MODEL_VERSIONS
    statement = (
        sa.select(
            v.c.id,
            v.c.version_no,
            v.c.status,
            v.c.artifact_path,
            v.c.artifact_sha256,
            v.c.trained_at,
            v.c.deployed_at,
        )
        .select_from(v.join(m, m.c.id == v.c.ml_model_id))
        .where(m.c.model_key == model_key.value, v.c.status == CHAMPION)
        .order_by(v.c.id)
    )
    rows = list(core_of(connection).execute(statement).mappings())
    if len(rows) > 1:
        ids = ", ".join(str(r["id"]) for r in rows)
        raise RegistryError(f"{model_key} has {len(rows)} CHAMPION versions: {ids}")
    if not rows:
        return None
    return _version_of(model_key, rows[0])


def _version_of(model_key: ModelKey, row: Mapping[Any, Any]) -> ModelVersion:
    return ModelVersion(
        id=row["id"],
        model_key=model_key,
        version_no=row["version_no"],
        status=row["status"],
        artifact_path=row["artifact_path"],
        trained_at=row["trained_at"],
        deployed_at=row["deployed_at"],
        artifact_sha256=row["artifact_sha256"],
    )


def load_champion(
    connection: Connection, model_key: ModelKey, store: ArtifactStore
) -> LoadedModel | None:
    """The champion with its verified artefact, or None: then the caller uses its Phase 1 path.

    A champion whose artefact is missing or fails its hash raises `ArtifactError`; a damaged
    model is never used, and the failure is never hidden by a silent fallback.
    """
    version = read_champion(connection, model_key)
    if version is None:
        return None
    data, digest = store.load(version.artifact_path, version.artifact_sha256)
    return LoadedModel(version, data, digest)


def resolve_champion(
    connection: Connection, model_key: ModelKey, store: ArtifactStore
) -> LoadedModel | NoChampion:
    """The champion with its verified artefact, or `NoChampion` (logged) for the Phase 1 path.

    A database error still propagates: that is the job's retry (DEC-04), not a missing model.
    """
    try:
        version = read_champion(connection, model_key)
    except RegistryError:
        return _fallback(model_key, FallbackReason.MULTIPLE_CHAMPIONS, None)
    if version is None:
        return _fallback(model_key, FallbackReason.NO_CHAMPION, None)
    try:
        data, digest = store.load(version.artifact_path, version.artifact_sha256)
    except ArtifactError as error:
        return _fallback(model_key, error.reason or FallbackReason.UNSAFE_PATH, version.id)
    return LoadedModel(version, data, digest)


def _fallback(model_key: ModelKey, reason: FallbackReason, version_id: int | None) -> NoChampion:
    # No champion is a normal MVP state (CT-18: no row at go-live); anything else is a fault.
    level = logging.INFO if reason is FallbackReason.NO_CHAMPION else logging.ERROR
    log_event(
        level,
        FALLBACK_EVENT,
        {"model_key": model_key.value, "reason": reason.value, "model_version_id": version_id},
    )
    return NoChampion(model_key, reason, version_id)


def register_version(
    connection: Connection,
    model_key: ModelKey,
    store: ArtifactStore,
    artifact: bytes,
    *,
    trained_at: datetime,
    hyperparameters: Mapping[str, object] | None = None,
    training_window: tuple[datetime, datetime] | None = None,
    training_row_count: int | None = None,
) -> ModelVersion:
    """Insert the next version and write its artefact and hash, as `w_part3` (DEC-65).

    `status` is left to its default, CHALLENGER. The row is inserted first and the file written
    second, both before the caller commits: a failed write raises and the caller rolls the row
    back. A file left behind that way stops nobody, because its name holds its own hash.

    A number taken meanwhile is skipped. When three or more registrations of one model collide,
    MySQL may instead end one with a deadlock (1213). That rolls back the caller's whole
    transaction, so it propagates and the caller runs its transaction again.
    """
    core = core_of(connection)
    m, v = ML_MODELS, ML_MODEL_VERSIONS
    model_id = core.execute(sa.select(m.c.id).where(m.c.model_key == model_key.value)).scalar()
    if model_id is None:
        raise RegistryError(f"{model_key} has no ml_models row (CT-18 seed)")
    last = core.execute(
        sa.select(sa.func.max(v.c.version_no)).where(v.c.ml_model_id == model_id)
    ).scalar()
    digest = hashlib.sha256(artifact).hexdigest()
    start, end = training_window if training_window is not None else (None, None)
    repository = WorkerRepository(connection, WorkerPart.PART3)
    version_no = (last or 0) + 1
    while True:
        artifact_path = store.path_for(model_key, version_no, digest)
        row = {
            "ml_model_id": model_id,
            "version_no": version_no,
            "hyperparameters": dict(hyperparameters) if hyperparameters is not None else None,
            "training_window_start": start,
            "training_window_end": end,
            "training_row_count": training_row_count,
            "artifact_path": artifact_path,
            "artifact_sha256": digest,
            "trained_at": trained_at,
        }
        try:
            version_id = repository.insert(ML_MODEL_VERSIONS.name, row)
            break
        except sa.exc.IntegrityError as error:
            if not _number_is_taken(error):
                raise
            # Another registration committed this number. Reading the maximum again would not show
            # it (REPEATABLE READ), and a locking read could deadlock two registrations.
            version_no += 1
    store.save(artifact_path, artifact)
    return ModelVersion(
        version_id, model_key, version_no, CHALLENGER, artifact_path, trained_at, None, digest
    )


def _number_is_taken(error: sa.exc.IntegrityError) -> bool:
    code, message = (*getattr(error.orig, "args", ()), None, None)[:2]
    return code == _DUPLICATE_ENTRY and _VERSION_KEY in str(message)


@dataclass(frozen=True)
class ArtifactStore:
    """Artefacts under `root` on the local volume; each has a `<name>.sha256` sidecar."""

    root: Path

    def path_for(self, model_key: ModelKey, version_no: int, sha256: str) -> str:
        """The `artifact_path` of a new version: `<model_key>/v<version_no>/model-<hash>.bin`.

        `<hash>` is the start of the artefact's SHA-256, so a file left by a registration that never
        committed can't take the name of another artefact with the same number.
        """
        if version_no <= 0:
            raise ArtifactError(f"version_no must be positive: {version_no}")
        return f"{model_key.value}/v{version_no}/model-{sha256[:_NAME_HASH_LENGTH]}.bin"

    def save(self, artifact_path: str, data: bytes) -> str:
        """Write the artefact and its hash; refuse to overwrite. Returns the SHA-256 hex digest."""
        target = self._resolve(artifact_path)
        digest = hashlib.sha256(data).hexdigest()
        if target.exists():
            if self._holds(target, digest):
                return digest  # the same bytes again (a retried register): nothing rewritten
            raise ArtifactError(f"artefact already exists: {artifact_path}")
        target.parent.mkdir(parents=True, exist_ok=True)
        # The hash first: a save that stops halfway leaves no artefact, so it can be repeated.
        _atomic_write(_sidecar(target), f"{digest}\n".encode("ascii"))
        _atomic_write(target, data)
        return digest

    def load(self, artifact_path: str, recorded_sha256: str | None = None) -> tuple[bytes, str]:
        """The artefact bytes and digest, after checking them against the sidecar and, when given,
        the hash recorded in `artifact_sha256`."""
        target = self._resolve(artifact_path)
        sidecar = _sidecar(target)
        if not target.is_file():
            raise ArtifactError(
                f"artefact missing: {artifact_path}", FallbackReason.ARTIFACT_MISSING
            )
        if not sidecar.is_file():
            raise ArtifactError(
                f"artefact hash missing: {artifact_path}{HASH_SUFFIX}", FallbackReason.HASH_MISSING
            )
        try:
            expected = sidecar.read_text(encoding="ascii").strip().lower()
        except UnicodeDecodeError as error:
            raise ArtifactError(
                f"artefact hash unreadable for {artifact_path}", FallbackReason.HASH_MISMATCH
            ) from error
        except OSError as error:
            raise ArtifactError(
                f"artefact hash unreadable: {artifact_path}{HASH_SUFFIX}",
                FallbackReason.ARTIFACT_UNREADABLE,
            ) from error
        try:
            data = target.read_bytes()
        except OSError as error:
            raise ArtifactError(
                f"artefact unreadable: {artifact_path}", FallbackReason.ARTIFACT_UNREADABLE
            ) from error
        actual = hashlib.sha256(data).hexdigest()
        if actual != expected:
            raise ArtifactError(
                f"artefact hash mismatch for {artifact_path}", FallbackReason.HASH_MISMATCH
            )
        if recorded_sha256 is not None and actual != recorded_sha256:
            raise ArtifactError(
                f"artefact does not match its artifact_sha256: {artifact_path}",
                FallbackReason.HASH_MISMATCH,
            )
        return data, actual

    @staticmethod
    def _holds(target: Path, digest: str) -> bool:
        sidecar = _sidecar(target)
        if not target.is_file() or not sidecar.is_file():
            return False
        try:
            recorded = sidecar.read_text(encoding="ascii").strip().lower()
        except UnicodeDecodeError:
            return False
        return recorded == digest and hashlib.sha256(target.read_bytes()).hexdigest() == digest

    def _resolve(self, artifact_path: str) -> Path:
        """Only a relative path inside the root: no absolute path, drive, URL or `..`."""
        posix = PurePosixPath(artifact_path.replace("\\", "/"))
        if not artifact_path or posix.is_absolute() or ":" in artifact_path or ".." in posix.parts:
            raise ArtifactError(
                f"artifact_path must be relative to the store root: {artifact_path}",
                FallbackReason.UNSAFE_PATH,
            )
        root = self.root.resolve()
        target = (root / Path(*posix.parts)).resolve()
        if not target.is_relative_to(root):
            raise ArtifactError(
                f"artifact_path leaves the store root: {artifact_path}", FallbackReason.UNSAFE_PATH
            )
        return target


def _sidecar(target: Path) -> Path:
    return target.with_name(target.name + HASH_SUFFIX)


def _atomic_write(target: Path, data: bytes) -> None:
    fd, temp = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, target)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise
