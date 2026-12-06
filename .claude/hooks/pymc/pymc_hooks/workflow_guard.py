"""Workflow & diagnostic guardrail: tracks MCMC fits and nudges diagnostic inspection."""

from __future__ import annotations

import os
import re
from typing import Any

from .adapter import NormalizedEvent, SessionStateStore, format_stop

FIT_COMMAND_RE = re.compile(
    r"\b(?:pm\.sample|pymc\.sample|nutpie\.sample|mmm\.fit|model\.fit|clv\.fit|sample_mcmc)\s*\(",
    re.IGNORECASE,
)

# A command that runs a Python script whose *file name* suggests fitting. Matching on the
# file name (not the whole command line) avoids treating test runs or helper scripts in a
# folder such as lib/mmm_ai/ as model fits.
RUNNER_RE = re.compile(r"(?:python[\d.]*|pixi\s+run|uv\s+run|\$\{?PY\}?|\$\{?MER\}?)\b", re.IGNORECASE)
SCRIPT_NAME_RE = re.compile(r"([\w.-]+)\.py\b")
FIT_NAME_RE = re.compile(r"fit|sample|train|runner|iter_loop|cv_time_slice", re.IGNORECASE)
TEST_RUN_RE = re.compile(r"\bpytest\b|\bunittest\b")


def _looks_like_fit_script(cmd: str) -> bool:
    if TEST_RUN_RE.search(cmd) or not RUNNER_RE.search(cmd):
        return False
    return any(FIT_NAME_RE.search(name) for name in SCRIPT_NAME_RE.findall(cmd))

DIAGNOSTIC_RE = re.compile(
    r"\b(?:az\.summary|arviz\.summary|arviz_stats|az\.rhat|az\.ess|az\.bfmi|az\.plot_trace|az\.plot_rank|"
    r"az\.plot_ppc|az\.loo|diverging|r_hat|rhat|ess_bulk|ess_tail|mcse|sample_stats)\b",
    re.IGNORECASE,
)

DIVERGENCE_OUTPUT_RE = re.compile(
    r"(?:there\s+were\s+[1-9]\d*\s+divergences|diverging\s*[:=]\s*[1-9]\d*|r[-_]?hat\s*(?:>|is\s+greater\s+than)\s*1\.0[1-9])",
    re.IGNORECASE,
)


def record_workflow_activity(
    event: NormalizedEvent,
    store: SessionStateStore,
) -> None:
    """Update per-session fit and diagnostic counters from PostToolUse activity."""
    if event.tool_kind != "shell":
        return

    text_cmd = event.command or ""
    text_out = event.tool_output or ""
    combined = f"{text_cmd}\n{text_out}"

    saw_fit = bool(
        FIT_COMMAND_RE.search(text_cmd)
        or (_looks_like_fit_script(text_cmd) and not event.tool_error)
        or re.search(r"Sampling\s+\d+\s+chains", text_out)
    )
    saw_diag = bool(DIAGNOSTIC_RE.search(combined))
    div_match = DIVERGENCE_OUTPUT_RE.search(text_out)

    if not (saw_fit or saw_diag or div_match):
        return

    state = store.load()
    if saw_fit:
        state["fit_count"] = int(state.get("fit_count", 0)) + 1
        state["diagnostics_checked"] = saw_diag
    elif saw_diag:
        state["diagnostics_checked"] = True

    if div_match:
        state["divergence_signal"] = div_match.group(0)
    elif saw_diag:
        state["divergence_signal"] = ""

    store.save(state)


def run_stop_guard(
    event: NormalizedEvent,
    store: SessionStateStore,
) -> dict[str, Any]:
    """Nudge once before stopping if MCMC ran without diagnostic verification."""
    mode = os.environ.get("PYMC_WORKFLOW_GUARD_MODE", "nudge").strip().lower()
    if mode in ("off", "0", "false", "disabled"):
        return {}

    # Strict loop protection on both harnesses
    if event.continuation_active:
        return {}
    if event.termination_reason and event.termination_reason not in ("", "NO_TOOL_CALL"):
        return {}

    state = store.load()
    fit_count = int(state.get("fit_count", 0))
    last_nudged = int(state.get("last_fit_nudged", 0))
    diagnostics_checked = bool(state.get("diagnostics_checked", False))
    divergence_signal = str(state.get("divergence_signal") or "")

    if fit_count <= 0 or fit_count <= last_nudged:
        return {}

    if diagnostics_checked and not divergence_signal:
        return {}

    state["last_fit_nudged"] = fit_count
    store.save(state)

    if divergence_signal:
        reason = (
            f"[pymc-plugin workflow-guard] Sampling output included a diagnostic warning ({divergence_signal!r}). "
            "Before presenting posterior conclusions, inspect divergences by chain, rank R-hat, bulk/tail ESS, "
            "and MCSE (using `pymc-rekencontroles`), or explicitly label the fit exploratory/unresolved."
        )
    else:
        reason = (
            "[pymc-plugin workflow-guard] An MCMC/model fit ran without observed diagnostic checks. "
            "Before concluding, inspect divergences, rank-normalized R-hat, bulk/tail ESS, and MCSE "
            '(from `idata["sample_stats"]` and `idata["posterior"]`, per `pymc-rekencontroles`), '
            "or explicitly state that the run is exploratory."
        )

    return format_stop(event.harness, True, reason)
