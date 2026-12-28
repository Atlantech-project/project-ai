"""The yard solve (DEC-29): CP-SAT over columns, with a greedy fallback under the same rules.

The model counts how many containers of each group go in each column, not which container goes in
which slot, so its size doesn't grow with every slot. Nothing is lost by that: containers of one
group are interchangeable, and inside a column the new ones go latest departure at the bottom, so
they never cause a re-handle among themselves. A re-handle is then only possible above a container
that is already there and leaves earlier, which is known per group and column before the solve.

Objective (ruling Y1): place as many containers as possible, then the fewest expected re-handles.
"""

from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Final

from ortools.sat.python import cp_model

from common.config import ConfigurationError, PortSettings
from part2.yard.capacity import (
    SLOTS_PER_LENGTH,
    Column,
    StackKey,
    allowed_zones,
    columns,
    free_plugs,
    free_slots,
    kept_free,
)
from part2.yard.model import Container, ExpectedCall, Placement, Yard, length_class

# Name approved in AI-065 P7; it has no value yet (INT-L2, DEC-30).
KEY_YARD_TIME_LIMIT: Final = "yard_solver_time_limit_seconds"
_RANDOM_SEED: Final = 0
_WORKERS: Final = 1  # one thread keeps the search repeatable, as in B5

type _Counts = dict[tuple[int, int], int]  # (group index, column index) -> containers


class YardSolverError(RuntimeError):
    """The model is wrong, which is a bug: placing nothing is always a valid answer."""


@dataclass(frozen=True)
class YardSolution:
    placements: tuple[Placement, ...]  # by manifest entry id
    is_fallback: bool  # the solver found nothing in time, so the greedy plan is used
    is_optimal: bool


@dataclass(frozen=True)
class _Group:
    """Containers the rules can't tell apart."""

    length: int
    zones: frozenset[int]
    is_reefer: bool
    departs: datetime | None
    containers: tuple[Container, ...]

    @property
    def size(self) -> int:
        return len(self.containers)


@dataclass(frozen=True)
class _Problem:
    groups: tuple[_Group, ...]
    columns: tuple[Column, ...]
    allowed: Mapping[int, tuple[int, ...]]  # group index -> column indexes
    room: Mapping[int, int]  # zone -> slots this run may use
    plugs: Mapping[int, int]  # REEFER zone -> plugs left

    def costs(self, group: int, column: int) -> int:
        """1 when each container of the group in this column is one expected re-handle (P2)."""
        departs, below = self.groups[group].departs, self.columns[column].earliest_below
        return int(departs is not None and below is not None and below < departs)


def time_limit(settings: PortSettings) -> int:
    seconds = settings.get_int(KEY_YARD_TIME_LIMIT)
    if seconds <= 0:
        raise ConfigurationError(f"{KEY_YARD_TIME_LIMIT} must be positive: {seconds}")
    return seconds


def solve(
    yard: Yard,
    containers: Sequence[Container],
    calls: Iterable[ExpectedCall],
    *,
    request_id: int,
    time_limit_seconds: float,
) -> YardSolution:
    """Slots for as many containers as the hard rules allow. Containers left out are unplaced."""
    problem = _problem(yard, containers, calls, request_id)
    greedy = _greedy(problem)
    if not any(problem.allowed.values()):
        return YardSolution((), is_fallback=False, is_optimal=True)
    solved = _cp_sat(problem, greedy, time_limit_seconds)
    if solved is None:
        return YardSolution(_placements(problem, greedy), is_fallback=True, is_optimal=False)
    counts, is_optimal = solved
    return YardSolution(_placements(problem, counts), is_fallback=False, is_optimal=is_optimal)


def _problem(
    yard: Yard, containers: Sequence[Container], calls: Iterable[ExpectedCall], request_id: int
) -> _Problem:
    grouped: dict[tuple[int, frozenset[int], bool, datetime | None], list[Container]]
    grouped = defaultdict(list)
    for container in sorted(containers, key=lambda c: c.entry_id):
        length = length_class(container.length_ft)
        zones = allowed_zones(yard, container)
        if length is not None and zones:
            key = (length, zones, container.is_reefer, container.departure.at)
            grouped[key].append(container)
    groups = tuple(_Group(*key, tuple(members)) for key, members in grouped.items())
    usable = tuple(c for c in columns(yard) if c.slot_ids)
    allowed = {
        g: tuple(
            c
            for c, column in enumerate(usable)
            if column.length == group.length
            and column.zone_id in group.zones
            and column.accepts(group.departs is None, request_id)
        )
        for g, group in enumerate(groups)
    }
    free, kept = free_slots(yard), kept_free(yard, calls)
    room = {zone: free[zone] - kept[zone] for zone in yard.zones}
    return _Problem(groups, usable, allowed, room, free_plugs(yard))


def _cp_sat(problem: _Problem, hint: _Counts, seconds: float) -> tuple[_Counts, bool] | None:
    model = cp_model.CpModel()
    counts: dict[tuple[int, int], cp_model.IntVar] = {}
    for g, group in enumerate(problem.groups):
        for c in problem.allowed[g]:
            most = min(group.size, len(problem.columns[c].slot_ids))
            counts[(g, c)] = model.new_int_var(0, most, f"n_{g}_{c}")
            model.add_hint(counts[(g, c)], hint.get((g, c), 0))
        model.add(
            cp_model.LinearExpr.sum([counts[(g, c)] for c in problem.allowed[g]]) <= group.size
        )

    by_column: dict[int, list[int]] = defaultdict(list)
    for g, c in counts:
        by_column[c].append(g)
    sharing: dict[StackKey, list[int]] = defaultdict(list)
    for c in by_column:
        for bay in problem.columns[c].bays:
            sharing[bay].append(c)
    contested = {c for shared in sharing.values() if len(shared) > 1 for c in shared}

    used: dict[int, cp_model.IntVar] = {}
    for c, members in by_column.items():
        room = len(problem.columns[c].slot_ids)
        total = cp_model.LinearExpr.sum([counts[(g, c)] for g in members])
        if c in contested:
            used[c] = model.new_bool_var(f"used_{c}")
            model.add(total <= room * used[c])
        else:
            model.add(total <= room)
        unknown = [counts[(g, c)] for g in members if problem.groups[g].departs is None]
        dated = [counts[(g, c)] for g in members if problem.groups[g].departs is not None]
        if unknown and dated:  # H11: one or the other
            is_unknown = model.new_bool_var(f"unknown_{c}")
            model.add(cp_model.LinearExpr.sum(unknown) <= room * is_unknown)
            model.add(cp_model.LinearExpr.sum(dated) <= room * (1 - is_unknown))
    for shared in sharing.values():
        if len(shared) > 1:  # ruling Y3
            model.add_at_most_one(used[c] for c in shared)

    for zone, room in problem.room.items():
        inside = [(k, v) for k, v in counts.items() if problem.columns[k[1]].zone_id == zone]
        spans = [SLOTS_PER_LENGTH[problem.columns[c].length] for (_, c), _ in inside]
        if inside:
            model.add(cp_model.LinearExpr.weighted_sum([v for _, v in inside], spans) <= room)
        reefers = [v for (g, _), v in inside if problem.groups[g].is_reefer]
        if reefers:
            model.add(cp_model.LinearExpr.sum(reefers) <= problem.plugs[zone])

    # Placing one more container always beats every possible re-handle (ruling Y1).
    weight = sum(group.size for group in problem.groups) + 1
    keys = list(counts)
    model.maximize(
        cp_model.LinearExpr.weighted_sum(
            [counts[key] for key in keys], [weight - problem.costs(*key) for key in keys]
        )
    )
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_workers = _WORKERS
    solver.parameters.random_seed = _RANDOM_SEED
    status = solver.solve(model)
    if status == cp_model.UNKNOWN:
        return None
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise YardSolverError(f"CP-SAT status {solver.status_name(status)}")
    found = {key: solver.value(variable) for key, variable in counts.items()}
    return {key: n for key, n in found.items() if n}, status == cp_model.OPTIMAL


def _greedy(problem: _Problem) -> _Counts:
    """DEC-29 rule 7's fallback: the groups with the fewest columns first, each into the columns
    without a re-handle first, then the ones already in use."""
    counts: _Counts = {}
    left = {c: len(column.slot_ids) for c, column in enumerate(problem.columns)}
    room, plugs = dict(problem.room), dict(problem.plugs)
    owner: dict[StackKey, int] = {}
    unknown_in: dict[int, bool] = {}
    for g in sorted(range(len(problem.groups)), key=lambda g: (len(problem.allowed[g]), g)):
        group = problem.groups[g]
        waiting = group.size
        is_unknown = group.departs is None

        def rank(c: int, g: int = g) -> tuple[int, bool, int]:
            return problem.costs(g, c), c not in unknown_in, c

        for c in sorted(problem.allowed[g], key=rank):
            column = problem.columns[c]
            if any(owner.get(bay, c) != c for bay in column.bays):
                continue
            if unknown_in.get(c, is_unknown) != is_unknown:
                continue
            fits = min(waiting, left[c], room[column.zone_id] // SLOTS_PER_LENGTH[group.length])
            if group.is_reefer:
                fits = min(fits, plugs[column.zone_id])
            if fits <= 0:
                continue
            counts[(g, c)] = fits
            waiting -= fits
            left[c] -= fits
            room[column.zone_id] -= fits * SLOTS_PER_LENGTH[group.length]
            if group.is_reefer:
                plugs[column.zone_id] -= fits
            unknown_in[c] = is_unknown
            owner.update(dict.fromkeys(column.bays, c))
    return counts


def _placements(problem: _Problem, counts: Mapping[tuple[int, int], int]) -> tuple[Placement, ...]:
    """Name the containers and slots: latest departure at the bottom of each column."""
    waiting = {g: list(group.containers) for g, group in enumerate(problem.groups)}
    inside: dict[int, list[Container]] = defaultdict(list)
    for (g, c), count in sorted(counts.items()):
        inside[c].extend(waiting[g][:count])
        del waiting[g][:count]
    placed: list[Placement] = []
    for c, members in inside.items():
        column = problem.columns[c]
        members.sort(key=lambda m: m.entry_id)
        members.sort(key=_departs_at, reverse=True)
        placed.extend(
            Placement(member.entry_id, column.block_id, slot)
            for member, slot in zip(members, column.slot_ids, strict=False)
        )
    return tuple(sorted(placed, key=lambda p: p.entry_id))


def _departs_at(container: Container) -> float:
    at = container.departure.at
    return 0.0 if at is None else at.timestamp()  # a column never mixes the two (H11)
