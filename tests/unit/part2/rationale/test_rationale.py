"""B6 template rationale and rationale factors (AI-057).

Every port value is SYNTHETIC (B2 builders). Template texts written here are test fixtures marked
`SYNTHETIC`; the real templates are read from the seed files (INT-Q4, PortHub PR #97), never
retyped.
"""

import json
import random
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from part2.outcomes import (
    PURPOSE_DELAY_REPLAN,
    PURPOSE_INITIAL,
    PlannedOption,
    RequestOutcome,
    SolveOutcome,
    handle_solve,
)
from part2.rationale import (
    BERTH_ALT_RESOURCES,
    BERTH_ALT_WAIT,
    BERTH_BEST_NO_WAIT,
    BERTH_BEST_WAIT,
    BERTH_FIFO,
    BERTH_REPLAN,
    BERTH_TEMPLATE_CODES,
    OPTION_PLACEHOLDERS,
    PLACEHOLDERS,
    FactorType,
    OptionRationale,
    RationaleError,
    RationaleTemplate,
    TemplateCatalog,
    TemplateError,
    berth_template_selector,
    build_rationales,
    objective_factors,
    option_params,
    placeholders,
    render,
)
from part2.solver import TERM_RESOURCE_COST, TERM_WAITING_TIME, TermValue
from part2.state.model import PortState
from tests.unit.part2.filter.builders import (
    BERTH,
    HOUR,
    OTHER_BERTH,
    OTHER_REQUEST,
    OTHER_TERMINAL,
    REQUEST,
    T0,
    berth,
    cargo,
    context,
    request,
    window,
)
from tests.unit.part2.solver.test_cpsat import (
    FOUR_HOURS,
    SETTINGS,
    random_instance,
    requirements,
    two_requests,
)
from tests.unit.part2.test_outcomes import timed_out

PAYLOADS = Path(__file__).resolve().parents[4] / "docs" / "drafts" / "ai-payloads"
SEED_SPEC = PAYLOADS / "seed-spec.json"
SEED_AR = PAYLOADS / "rationale-templates-ar.json"
SAMPLE: dict[str, object] = {
    "vessel": "SYNTHETIC VESSEL",
    "berth": "B11",
    "etb": "2026-01-05T00:00:00Z",
    "waiting_minutes": 0,
    "tug_count": 2,
    "window_start": "2026-01-05T00:00:00Z",
    "window_end": "2026-01-05T06:00:00Z",
}
FULL = "SYNTHETIC {vessel} at {berth} from {etb}, {waiting_minutes} min, {tug_count} tugs."


def template(text: str = FULL, code: str = "SYNTHETIC_BEST", **changes: Any) -> RationaleTemplate:
    return replace(RationaleTemplate(7, code, 1, text), **changes)


def solved(port: PortState | None = None, ids: tuple[int, ...] = (REQUEST,)) -> SolveOutcome:
    return handle_solve(port or two_requests(), ids, context(), FOUR_HOURS, SETTINGS)


def fifo(port: PortState | None = None) -> SolveOutcome:
    return handle_solve(
        port or two_requests(), [REQUEST], context(), FOUR_HOURS, SETTINGS, solve_fn=timed_out
    )


def always(code: str) -> Any:
    return lambda _source, _request, _option: code


# --- placeholders and templates (CT-18 §6) -----------------------------------------------------


def test_placeholders_are_read_in_first_use_order_once() -> None:
    assert placeholders("{berth} for {vessel}, again {berth}") == ("berth", "vessel")
    assert placeholders("No placeholder.") == ()


def test_every_ct18_placeholder_is_accepted() -> None:
    text = " ".join(f"{{{name}}}" for name in sorted(PLACEHOLDERS))
    assert set(placeholders(text)) == PLACEHOLDERS
    assert len(PLACEHOLDERS) == 13


@pytest.mark.parametrize(
    "text", ["{vessel_name}", "{}", "{Vessel}", "open { brace", "close } brace", "{{vessel}}"]
)
def test_a_placeholder_outside_ct18_or_a_stray_brace_is_a_seed_error(text: str) -> None:
    with pytest.raises(TemplateError):
        placeholders(text)


@pytest.mark.parametrize(
    ("changes", "message"),
    [({"version": 0}, "version"), ({"template_text": "  "}, "no text")],
)
def test_template_row_checks(changes: dict[str, Any], message: str) -> None:
    with pytest.raises(TemplateError, match=message):
        template(**changes)


def test_catalog_keeps_one_active_version_per_code() -> None:
    old = template(id=1, version=1, is_active=False)
    new = template(id=2, version=2)
    catalog = TemplateCatalog([old, new, template(id=3, code="SYNTHETIC_ALT")])

    assert catalog.require("SYNTHETIC_BEST") is new
    assert catalog.codes == ("SYNTHETIC_ALT", "SYNTHETIC_BEST")
    with pytest.raises(TemplateError, match="two active versions"):
        TemplateCatalog([template(id=1), template(id=2, version=2)])
    with pytest.raises(TemplateError, match="no active rationale template"):
        TemplateCatalog([old]).require("SYNTHETIC_BEST")


def test_render_fills_every_placeholder_and_needs_all_of_them() -> None:
    text = render(template(), SAMPLE)
    assert text == "SYNTHETIC SYNTHETIC VESSEL at B11 from 2026-01-05T00:00:00Z, 0 min, 2 tugs."
    with pytest.raises(TemplateError, match="needs tug_count"):
        render(template(), {k: v for k, v in SAMPLE.items() if k != "tug_count"})


def _rows(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))["rationale_templates"]
    return rows


def _row_id(row: dict[str, Any]) -> str:
    return f"{row['code']}-v{row['version']}"


def seeded_catalog(path: Path = SEED_SPEC) -> TemplateCatalog:
    """The INT-Q4 rows (PortHub PR #97) as a catalogue, ids 1 to 6 in file order."""
    return TemplateCatalog(
        RationaleTemplate(n, row["code"], row["version"], row["template_text"])
        for n, row in enumerate(_rows(path), start=1)
    )


def _renders(row: dict[str, Any]) -> None:
    seeded = RationaleTemplate(1, row["code"], row["version"], row["template_text"])
    assert set(seeded.placeholders) <= OPTION_PLACEHOLDERS  # the worker can fill every one
    text = render(seeded, {name: f"<{name}>" for name in OPTION_PLACEHOLDERS})
    assert "{" not in text and "}" not in text
    for name in seeded.placeholders:
        assert f"<{name}>" in text


@pytest.mark.parametrize("row", _rows(SEED_SPEC), ids=_row_id)
def test_every_seeded_template_parses_and_renders(row: dict[str, Any]) -> None:
    """Rendering test per English template (backlog criterion 2), one run per seeded row."""
    _renders(row)


@pytest.mark.parametrize("row", _rows(SEED_AR), ids=_row_id)
def test_every_arabic_template_parses_and_renders(row: dict[str, Any]) -> None:
    """Rendering test per Arabic template (backlog criterion 2; INT-Q4 language decision)."""
    _renders(row)


def test_the_seed_holds_the_six_int_q4_templates_and_both_files_load() -> None:
    assert sorted(seeded_catalog().codes) == sorted(BERTH_TEMPLATE_CODES)
    assert len(_rows(SEED_SPEC)) == 6
    assert seeded_catalog(SEED_AR).codes == seeded_catalog().codes


def test_arabic_rows_match_the_english_rows_and_their_placeholders() -> None:
    english = {(r["code"], r["version"]): r["template_text"] for r in _rows(SEED_SPEC)}
    arabic = {(r["code"], r["version"]): r["template_text"] for r in _rows(SEED_AR)}
    assert len(arabic) == len(_rows(SEED_AR))  # no (code, version) twice
    assert set(arabic) == set(english)
    for key, text in english.items():
        assert set(placeholders(arabic[key])) == set(placeholders(text)), key


# --- factors (AI options) ----------------------------------------------------------------------


def test_objective_factors_are_score_shares_largest_first() -> None:
    terms = (
        TermValue(TERM_WAITING_TIME, Decimal(1) / 3, Decimal("1.0")),
        TermValue(TERM_RESOURCE_COST, Decimal("0.5"), Decimal("2.0")),
    )
    factors = objective_factors(terms)

    assert [(f.code, f.factor_value, f.display_order) for f in factors] == [
        (TERM_RESOURCE_COST, Decimal("1000.0000"), 1),
        (TERM_WAITING_TIME, Decimal("333.3333"), 2),
    ]
    assert {f.factor_type for f in factors} == {FactorType.OBJECTIVE_TERM}


def test_equal_shares_are_ordered_by_code() -> None:
    terms = (
        TermValue(TERM_WAITING_TIME, Decimal(0), Decimal(1)),
        TermValue(TERM_RESOURCE_COST, Decimal(0), Decimal(1)),
    )
    assert [f.code for f in objective_factors(terms)] == [TERM_RESOURCE_COST, TERM_WAITING_TIME]


def test_every_ai_option_has_a_factor_and_the_shares_make_its_score() -> None:
    outcome = solved()
    rationales = build_rationales(two_requests(), outcome)
    options = {(r.request_id, o.rank): o for r in outcome.requests for o in r.options}

    assert [(r.request_id, r.rank) for r in rationales] == sorted(options)
    for rationale in rationales:
        assert len(rationale.factors) >= 1
        planned = options[(rationale.request_id, rationale.rank)]
        assert planned.objective_score is not None
        total = sum((f.factor_value or Decimal(0) for f in rationale.factors), Decimal(0))
        # Each share is rounded to 4 decimals, the score once: at most half a unit each apart.
        assert abs(total - planned.objective_score) <= Decimal("0.0001")


@pytest.mark.parametrize("seed", range(6))
def test_every_ai_option_has_a_factor_on_random_instances(seed: int) -> None:
    rng = random.Random(seed)  # noqa: S311 (seeded test data)
    port, ids, times = random_instance(rng, requests=8, berths=2, tugs=4, pilots=2)
    ctx = context(tug_requirements=requirements(port, ids))
    outcome = handle_solve(port, ids, ctx, times, SETTINGS)
    assert outcome.source == "AI"

    rationales = build_rationales(port, outcome)
    assert rationales, "the instance must place something, or the test checks nothing"
    assert len(rationales) == sum(len(r.options) for r in outcome.requests)
    assert all(len(r.factors) >= 1 for r in rationales)


def test_ai_option_without_terms_is_refused() -> None:
    outcome = solved()
    first = outcome.requests[0]
    bare = replace(first, options=(replace(first.options[0], terms=()),))
    with pytest.raises(RationaleError, match="no objective terms"):
        build_rationales(two_requests(), replace(outcome, requests=(bare,)))


def test_unknown_source_is_refused() -> None:
    with pytest.raises(RationaleError, match="unknown recommendation source"):
        build_rationales(two_requests(), replace(solved(), source="MANUAL"))


# --- FIFO options (R11 (a) decided: Option 1, 2026-12-09) -------------------------------------


def test_fifo_options_get_no_factor_and_are_explained_by_berth_fifo() -> None:
    """R11 (a) Option 1: no factor row for a FIFO option (scope exception to criterion 1); the
    option is explained by its BERTH_FIFO template and `recommendations.source = FIFO`."""
    outcome = fifo()
    assert outcome.source == "FIFO" and outcome.requests[0].options

    rationales = build_rationales(
        two_requests(), outcome, seeded_catalog(), berth_template_selector(two_requests())
    )
    assert [r.factors for r in rationales] == [()]
    assert [r.template.code if r.template else None for r in rationales] == [BERTH_FIFO]
    assert all(r.params is not None for r in rationales)


def test_fifo_options_take_the_same_placeholder_values() -> None:
    outcome = fifo()
    rationales = build_rationales(
        two_requests(), outcome, TemplateCatalog([template()]), always("SYNTHETIC_BEST")
    )
    option = outcome.requests[0].options[0].option
    assert rationales[0].params == {
        name: value
        for name, value in option_params(two_requests(), option).items()
        if name in template().placeholders
    }


# --- placeholder values and the template link --------------------------------------------------


def test_option_params_come_from_the_option_request_berth_and_window() -> None:
    late = replace(solved().requests[0].options[0].option, start=T0 + 90 * HOUR / 60 + HOUR)
    params = option_params(two_requests(), late)

    assert params == {
        "vessel": "SYNTHETIC VESSEL",
        "berth": f"B{late.berth_id}",
        "etb": "2026-01-05T02:30:00Z",
        "waiting_minutes": 150,
        "tug_count": len(late.tug_ids),
        "window_start": "2026-01-05T00:00:00Z",
        "window_end": "2026-01-05T06:00:00Z",
    }
    assert set(params) == OPTION_PLACEHOLDERS


def test_waiting_minutes_match_the_solver_waiting_term() -> None:
    outcome = solved()
    for planned in outcome.requests[0].options:
        params = option_params(two_requests(), planned.option)
        waiting = next(t for t in planned.terms if t.code == TERM_WAITING_TIME)
        # Window T0 to T0 + 6 h: start minutes 0 to 359, so the term is minutes / 359.
        assert waiting.normalised * 359 == params["waiting_minutes"]


def test_no_template_selected_leaves_link_and_params_null() -> None:
    rationales = build_rationales(two_requests(), solved())
    assert rationales
    assert all(r.template is None and r.params is None for r in rationales)
    assert all(r.rationale_template_id is None for r in rationales)


def test_selected_template_links_its_row_and_writes_only_its_placeholders() -> None:
    short = template("SYNTHETIC {vessel} at {berth}.")
    outcome = solved()
    rationales = build_rationales(
        two_requests(), outcome, TemplateCatalog([short]), always("SYNTHETIC_BEST")
    )
    first: OptionRationale = rationales[0]
    berth_id = outcome.requests[0].options[0].option.berth_id

    assert first.rationale_template_id == 7
    assert first.params == {"vessel": "SYNTHETIC VESSEL", "berth": f"B{berth_id}"}
    assert first.template is not None and first.params is not None
    assert render(first.template, first.params).startswith("SYNTHETIC SYNTHETIC VESSEL at B")


@pytest.mark.parametrize("name", sorted(PLACEHOLDERS - OPTION_PLACEHOLDERS))
def test_a_placeholder_the_worker_cannot_fill_is_refused(name: str) -> None:
    catalog = TemplateCatalog([template(f"SYNTHETIC {{{name}}}.")])
    with pytest.raises(TemplateError, match=f"uses {name}"):
        build_rationales(two_requests(), solved(), catalog, always("SYNTHETIC_BEST"))


def test_selecting_a_code_without_an_active_row_is_a_configuration_error() -> None:
    with pytest.raises(TemplateError, match="no active rationale template"):
        build_rationales(two_requests(), solved(), TemplateCatalog([]), always("SYNTHETIC_BEST"))


# --- template selection (INT-Q4 rule, PortHub PR #97; rule 5 reading Proposed) -----------------


def _ai_request(**changes: Any) -> RequestOutcome:
    """Request REQUEST of the AI solve with its rank 1 option alone, starting at its window."""
    request = solved().requests[0]
    first = request.options[0]
    at_window = replace(first, option=replace(first.option, start=T0))
    return replace(request, options=(at_window,), **changes)


def _late(planned: PlannedOption, delay: timedelta) -> PlannedOption:
    return replace(planned, option=replace(planned.option, start=T0 + delay))


def _with_alternative(tug_ids: tuple[int, ...]) -> tuple[RequestOutcome, PlannedOption]:
    request = _ai_request()
    first = request.options[0]
    second = replace(first, rank=2, option=replace(first.option, tug_ids=tug_ids))
    return replace(request, options=(first, second)), second


def _select(request: RequestOutcome, planned: PlannedOption, source: str = "AI") -> str | None:
    return berth_template_selector(two_requests())(source, request, planned)


def test_rule_1_a_fifo_option_is_berth_fifo() -> None:
    request = _ai_request()
    assert _select(request, request.options[0], "FIFO") == BERTH_FIFO


def test_rule_2_a_delay_replan_option_is_berth_replan() -> None:
    request = _ai_request(purpose=PURPOSE_DELAY_REPLAN)
    assert _select(request, _late(request.options[0], HOUR)) == BERTH_REPLAN


def test_rule_3_rank_1_without_waiting_is_berth_best_no_wait() -> None:
    request = _ai_request()
    assert request.purpose == PURPOSE_INITIAL
    assert _select(request, request.options[0]) == BERTH_BEST_NO_WAIT


def test_rule_4_rank_1_with_waiting_is_berth_best_wait() -> None:
    request = _ai_request()
    assert _select(request, _late(request.options[0], HOUR)) == BERTH_BEST_WAIT


def test_rule_5_an_alternative_with_another_tug_count_is_berth_alt_resources() -> None:
    first_tugs = _ai_request().options[0].option.tug_ids
    request, second = _with_alternative((*first_tugs, 999))
    assert _select(request, second) == BERTH_ALT_RESOURCES


def test_rule_6_an_alternative_with_the_same_tug_count_is_berth_alt_wait() -> None:
    first_tugs = _ai_request().options[0].option.tug_ids
    other_tugs = tuple(900 + n for n in range(len(first_tugs)))  # other tugs, same count
    request, second = _with_alternative(other_tugs)
    assert _select(request, second) == BERTH_ALT_WAIT
    assert _select(request, _late(second, HOUR)) == BERTH_ALT_WAIT


def test_fifo_beats_delay_replan() -> None:
    request = _ai_request(purpose=PURPOSE_DELAY_REPLAN)
    assert _select(request, request.options[0], "FIFO") == BERTH_FIFO


def test_delay_replan_beats_rank_1() -> None:
    request = _ai_request(purpose=PURPOSE_DELAY_REPLAN)
    assert _select(request, request.options[0]) == BERTH_REPLAN  # rank 1, no waiting
    first_tugs = request.options[0].option.tug_ids
    alt, second = _with_alternative((*first_tugs, 999))
    assert _select(replace(alt, purpose=PURPOSE_DELAY_REPLAN), second) == BERTH_REPLAN


@pytest.mark.parametrize(
    ("delay", "code"),
    [
        (timedelta(0), BERTH_BEST_NO_WAIT),
        (timedelta(seconds=59), BERTH_BEST_NO_WAIT),  # waiting_minutes is whole minutes: 0
        (timedelta(minutes=1), BERTH_BEST_WAIT),
    ],
)
def test_waiting_minutes_boundary_0_and_1(delay: timedelta, code: str) -> None:
    request = _ai_request()
    planned = _late(request.options[0], delay)
    expected = 0 if code == BERTH_BEST_NO_WAIT else 1
    assert option_params(two_requests(), planned.option)["waiting_minutes"] == expected
    assert _select(request, planned) == code


def test_an_alternative_without_a_rank_1_option_is_refused() -> None:
    request, second = _with_alternative(())
    with pytest.raises(RationaleError, match="no rank 1 option"):
        _select(replace(request, options=(second,)), second)


def test_the_selector_refuses_an_unknown_source() -> None:
    request = _ai_request()
    with pytest.raises(RationaleError, match="unknown recommendation source"):
        _select(request, request.options[0], "MANUAL")


def test_the_selector_only_returns_seeded_codes() -> None:
    assert set(BERTH_TEMPLATE_CODES) == set(seeded_catalog().codes)


@pytest.mark.parametrize("outcome_of", [solved, fifo], ids=["AI", "FIFO"])
def test_every_option_gets_a_seeded_template_and_params_that_render(outcome_of: Any) -> None:
    port = two_requests()
    outcome = outcome_of()
    rationales = build_rationales(port, outcome, seeded_catalog(), berth_template_selector(port))

    assert len(rationales) == sum(len(r.options) for r in outcome.requests) >= 1
    arabic = seeded_catalog(SEED_AR)
    for rationale in rationales:
        assert rationale.template is not None and rationale.params is not None
        assert rationale.rationale_template_id is not None
        assert set(rationale.params) == set(rationale.template.placeholders)
        for text in (
            render(rationale.template, rationale.params),
            render(arabic.require(rationale.template.code), rationale.params),
        ):
            assert "{" not in text and "}" not in text
            assert "SYNTHETIC VESSEL" in text
    if outcome.source == "FIFO":
        assert {r.template.code for r in rationales if r.template} == {BERTH_FIFO}
    else:
        assert rationales[0].template is not None
        assert rationales[0].template.code in {BERTH_BEST_NO_WAIT, BERTH_BEST_WAIT}


def test_an_ai_outcome_with_alternatives_uses_the_alternative_templates() -> None:
    port = two_requests()
    outcome = solved()
    request = outcome.requests[0]
    assert len(request.options) >= 2, "the solve must give alternatives, or this checks nothing"
    rationales = build_rationales(port, outcome, seeded_catalog(), berth_template_selector(port))
    codes = {r.rank: r.template.code for r in rationales if r.template}
    assert all(codes[rank] in {BERTH_ALT_WAIT, BERTH_ALT_RESOURCES} for rank in codes if rank > 1)


def test_a_selected_code_without_an_active_row_stays_a_configuration_error() -> None:
    port = two_requests()
    partial = TemplateCatalog(
        t
        for t in (seeded_catalog().require(c) for c in seeded_catalog().codes)
        if t.code != BERTH_FIFO
    )
    with pytest.raises(TemplateError, match=f"no active rationale template with code {BERTH_FIFO}"):
        build_rationales(port, fifo(), partial, berth_template_selector(port))


def test_an_option_without_its_window_is_refused() -> None:
    option = solved().requests[0].options[0].option
    with pytest.raises(RationaleError, match="windows=0"):
        option_params(two_requests(confirmed_windows=(window(OTHER_REQUEST),)), option)


# --- isolation (backlog criterion 3; Architecture §8.11) ---------------------------------------


def test_no_other_terminal_data_appears_in_an_option_rationale() -> None:
    port = two_requests(
        requests=(
            request(vessel_name="SYNTHETIC ALPHA"),
            request(
                request_id=OTHER_REQUEST,
                vessel_id=OTHER_REQUEST,
                requested_terminal_id=OTHER_TERMINAL,
                vessel_name="SYNTHETIC BRAVO",
            ),
        ),
        berths=(
            berth(BERTH, code="SYN-ALPHA-QUAY"),
            berth(OTHER_BERTH, code="SYN-BRAVO-QUAY", terminal_ids=frozenset({OTHER_TERMINAL})),
        ),
        confirmed_windows=(window(REQUEST), window(OTHER_REQUEST, T0 + HOUR, T0 + 7 * HOUR)),
        manifest_entries=(cargo("1.1", OTHER_REQUEST),),
    )
    outcome = solved(port, (REQUEST, OTHER_REQUEST))
    assert {r.request_id for r in outcome.requests if r.options} == {REQUEST, OTHER_REQUEST}
    catalog = TemplateCatalog([template(" ".join(f"{{{n}}}" for n in sorted(OPTION_PLACEHOLDERS)))])

    for rationale in build_rationales(port, outcome, catalog, always("SYNTHETIC_BEST")):
        assert rationale.params is not None
        dumped = json.dumps(rationale.params)
        own, other = ("ALPHA", "BRAVO") if rationale.request_id == REQUEST else ("BRAVO", "ALPHA")
        assert own in dumped and other not in dumped
        assert "1.1" not in dumped  # the other request's cargo never appears
        assert set(rationale.params) <= OPTION_PLACEHOLDERS

    # The seeded templates (EN and AR) with the real selector: each rendered text names only its
    # own vessel and berth.
    arabic = seeded_catalog(SEED_AR)
    selected = build_rationales(port, outcome, seeded_catalog(), berth_template_selector(port))
    assert len(selected) == sum(len(r.options) for r in outcome.requests)
    for rationale in selected:
        assert rationale.template is not None and rationale.params is not None
        own, other = ("ALPHA", "BRAVO") if rationale.request_id == REQUEST else ("BRAVO", "ALPHA")
        for text in (
            render(rationale.template, rationale.params),
            render(arabic.require(rationale.template.code), rationale.params),
        ):
            assert f"SYNTHETIC {own}" in text and f"SYN-{own}-QUAY" in text
            assert other not in text
            assert "1.1" not in text
