"""The database lock that prevents overlapping evaluations (AI-073, DEC-31).

MySQL's `GET_LOCK` belongs to the session, not the transaction: it needs no table and no grant,
outlives commit and rollback, and is freed by MySQL when the session ends, so a crashed worker
never blocks the next run. It prevents overlap only: a second worker may still run the same slot
after the first has finished.
"""

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Final

import sqlalchemy as sa

from common.db.connection import core_of
from common.runtime.logs import log_event
from common.runtime.runs import Connection

# These locks are shared by the whole MySQL server, so the name carries the database.
_NAME: Final = "CONCAT(DATABASE(), '.part3_evaluation')"
_ACQUIRE: Final = sa.text(f"SELECT GET_LOCK({_NAME}, 0)")
_RELEASE: Final = sa.text(f"SELECT RELEASE_LOCK({_NAME})")


@contextmanager
def evaluation_lock(connection: Connection) -> Iterator[bool]:
    """Yield whether the lock was free, and hold it for the block. Never waits."""
    core = core_of(connection)
    answer = core.execute(_ACQUIRE).scalar_one()
    connection.rollback()  # end the read's transaction; the lock stays
    if answer is None:
        raise RuntimeError("MySQL could not take the evaluation lock")
    if answer != 1:
        yield False
        return
    try:
        yield True
    finally:
        _release(connection, core)


def _release(connection: Connection, core: sa.Connection) -> None:
    """Free the lock, or discard the session so that it can't return to the pool holding it."""
    try:
        connection.rollback()
        released = core.execute(_RELEASE).scalar_one() == 1
        connection.rollback()
    except Exception:
        log_event(logging.WARNING, "part3_lock_release_failed", {}, exc_info=True)
        released = False
    if not released:
        core.invalidate()
