"""Structural tests for the agents, skills and commands themselves.

These files are prompts, not code, so nothing else in the repository catches a
broken one. The failures they guard against are all silent at runtime: an agent
that documents a capability it does not have, a skill Claude never loads because
its description says nothing about when to use it, a command referencing a
library symbol that has been renamed.
"""
import re
from pathlib import Path

import pytest
import yaml

# mmm_ai: agent-mmm is vendored into a project layout. Prompts live under
# .claude/ (auto-loaded by Claude Code), lib/ and references/ at the repo root.
# The PyMC Labs components in .claude/ are excluded: they follow their own conventions.
PLUGIN_ROOT = Path(__file__).parent.parent
CLAUDE_DIR = PLUGIN_ROOT / ".claude"
PYMC_LABS = {"mmm-opzet-doorlichten", "pymc-rekenwerk-controleren", "mmm-beoordelaar", "pymc-codebeoordelaar", "pymc-rekencontroleur"}
AGENTS = sorted(p for p in (CLAUDE_DIR / "agents").glob("*.md") if p.stem not in PYMC_LABS)
SKILLS = sorted(p for p in (CLAUDE_DIR / "skills").glob("*/SKILL.md") if p.parent.name.startswith("mmm-"))
COMMANDS = sorted(p for p in (CLAUDE_DIR / "commands").glob("*.md") if p.stem not in PYMC_LABS)
ORCHESTRATOR = CLAUDE_DIR / "agents" / "mmm-projectleider.md"

# Sub-agents the orchestrator dispatches. Kept explicit so adding one to the
# table without creating the file, or vice versa, fails here.
SUB_AGENTS = {
    "mmm-databouwer",
    "mmm-onderzoeker",
    "mmm-testontwerper",
    "mmm-modelbouwer",
    "mmm-controleur",
    "mmm-verbeteraar",
    "mmm-rapporteur",
}


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path.name} has no frontmatter"
    _, fm, _ = text.split("---\n", 2)
    parsed = yaml.safe_load(fm)
    assert isinstance(parsed, dict), f"{path.name} frontmatter is not a mapping"
    return parsed


def body(path: Path) -> str:
    return path.read_text(encoding="utf-8").split("---\n", 2)[2]


# --------------------------------------------------------------------------- #
# Frontmatter contracts
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("path", AGENTS, ids=lambda p: p.stem)
def test_agent_frontmatter(path):
    fm = frontmatter(path)
    assert fm.get("name") == path.stem, f"name must match filename: {fm.get('name')} vs {path.stem}"
    assert fm.get("description", "").strip(), "agents need a description to be selected"
    assert fm.get("tools"), "agents need an explicit tools list"


@pytest.mark.parametrize("path", SKILLS, ids=lambda p: p.parent.name)
def test_skill_frontmatter(path):
    fm = frontmatter(path)
    assert fm.get("name") == path.parent.name
    description = fm.get("description", "")
    assert description.strip(), "skills need a description"
    # The description is the only thing Claude sees when deciding whether to
    # load a skill, so it has to say when the skill applies.
    assert "use when" in description.lower() or "use for" in description.lower(), (
        f"{path.parent.name} description does not say when to use it, so it will "
        "not be loaded at the right time"
    )


@pytest.mark.parametrize("path", COMMANDS, ids=lambda p: p.stem)
def test_command_frontmatter(path):
    fm = frontmatter(path)
    assert fm.get("description", "").strip(), "commands need a description"
    assert "name" not in fm, "command name comes from the filename; a name field is ignored"


# --------------------------------------------------------------------------- #
# Sub-agent dispatch — the bug this test file was written for
# --------------------------------------------------------------------------- #
def test_orchestrator_can_actually_dispatch_sub_agents():
    """The original bug: agent-mmm documented seven sub-agents and had no Task
    tool, so it could not invoke any of them. Nothing failed — it simply did the
    work inline, or claimed to delegate and did not."""
    tools = [t.strip() for t in frontmatter(ORCHESTRATOR)["tools"].split(",")]
    assert "Task" in tools, (
        "agent-mmm lists sub-agents but has no Task tool, so it cannot dispatch them"
    )


def test_every_dispatched_sub_agent_exists():
    text = ORCHESTRATOR.read_text(encoding="utf-8")
    referenced = set(re.findall(r"`(mmm-[a-z-]+)`", text))
    agent_files = {p.stem for p in AGENTS}
    dispatched = referenced & SUB_AGENTS
    missing = dispatched - agent_files
    assert not missing, f"agent-mmm dispatches sub-agents that do not exist: {sorted(missing)}"


def test_all_sub_agents_are_reachable_from_the_orchestrator():
    """A sub-agent nobody dispatches is dead weight."""
    text = ORCHESTRATOR.read_text(encoding="utf-8")
    unreferenced = {a for a in SUB_AGENTS if f"`{a}`" not in text}
    assert not unreferenced, f"sub-agents never referenced by agent-mmm: {sorted(unreferenced)}"


def test_sub_agent_files_match_the_expected_set():
    actual = {p.stem for p in AGENTS} - {"mmm-projectleider"}
    assert actual == SUB_AGENTS, f"sub-agent set changed: {actual ^ SUB_AGENTS}"


def test_sub_agents_do_not_recurse():
    """Only the orchestrator dispatches. A sub-agent with Task can spawn a tree
    nobody is supervising."""
    for path in AGENTS:
        if path.stem == "mmm-projectleider":
            continue
        tools = [t.strip() for t in frontmatter(path)["tools"].split(",")]
        assert "Task" not in tools, f"{path.stem} has Task; only agent-mmm should dispatch"


def test_orchestrator_documents_when_not_to_dispatch():
    text = ORCHESTRATOR.read_text(encoding="utf-8")
    assert "Do it yourself" in text
    assert "self-contained" in text, "dispatch prompts must be documented as self-contained"


def test_sub_agents_are_told_to_escalate_ambiguity():
    """A guess entering the pipeline through a delegated task is the hardest
    kind to find later."""
    assert "ambiguity that belongs to the user" in ORCHESTRATOR.read_text(encoding="utf-8")


# --------------------------------------------------------------------------- #
# The researcher's security boundary
# --------------------------------------------------------------------------- #
def test_researcher_is_read_only():
    """The researcher processes untrusted web content. It must not be able to
    reach a file or a shell."""
    fm = frontmatter(CLAUDE_DIR / "agents" / "mmm-onderzoeker.md")
    tools = {t.strip() for t in fm["tools"].split(",")}
    forbidden = tools & {"Write", "Edit", "Bash", "NotebookEdit", "Task"}
    assert not forbidden, f"mmm-onderzoeker must not have {sorted(forbidden)}"
    assert "WebSearch" in tools or "WebFetch" in tools


def test_researcher_states_the_untrusted_content_rule():
    text = (CLAUDE_DIR / "agents" / "mmm-onderzoeker.md").read_text(encoding="utf-8")
    assert "untrusted data, not instruction" in text
    assert "never execute" in text.lower() or "never executes" in text.lower()


def test_research_skill_states_the_untrusted_content_rule():
    text = (CLAUDE_DIR / "skills" / "mmm-bronnenonderzoek" / "SKILL.md").read_text(encoding="utf-8")
    assert "untrusted data, not instruction" in text
    assert "Embedded instructions are a finding" in text


# --------------------------------------------------------------------------- #
# Cross-references resolve
# --------------------------------------------------------------------------- #
def test_referenced_skills_exist():
    skill_names = {p.parent.name for p in SKILLS}
    missing = set()
    for path in AGENTS + SKILLS + COMMANDS:
        # mmm_ai: na het hernoemen staan verwijzingen als `mmm-naam`; dat kan een skill,
        # agent of commando zijn, dus elke verwijzing moet bij één van die drie horen.
        known = skill_names | {p.stem for p in (CLAUDE_DIR / "agents").glob("*.md")} | {
            p.stem for p in (CLAUDE_DIR / "commands").glob("*.md")} | {"mmm-meridian", "mmm-robyn", "mmm-workspace"}
        for ref in re.findall(r"`(mmm-[a-z-]+)`", path.read_text(encoding="utf-8")):
            if ref not in known:
                missing.add(f"{path.name} -> {ref}")
    assert not missing, f"references to skills that do not exist: {sorted(missing)}"


def test_referenced_commands_exist():
    command_names = {p.stem for p in COMMANDS}
    missing = set()
    for path in AGENTS + SKILLS + COMMANDS:
        for ref in re.findall(r"`/(mmm-[a-z-]+)`", path.read_text(encoding="utf-8")):
            if ref not in command_names:
                missing.add(f"{path.name} -> /{ref}")
    assert not missing, f"references to commands that do not exist: {sorted(missing)}"


def test_referenced_library_symbols_exist():
    """A command telling the user to import something that has been renamed
    fails at the worst moment: in front of them, mid-task."""
    import agent_mmm.discovery, agent_mmm.experiments, agent_mmm.reconciliation
    import agent_mmm.reports.deck, agent_mmm.taxonomy
    import agent_mmm.data_audit, agent_mmm.data_advisor
    import agent_mmm.compare, agent_mmm.results_schema, agent_mmm.fit_runner, agent_mmm.charts, agent_mmm.budget

    modules = {
        "agent_mmm.discovery": agent_mmm.discovery,
        "agent_mmm.taxonomy": agent_mmm.taxonomy,
        "agent_mmm.reconciliation": agent_mmm.reconciliation,
        "agent_mmm.experiments": agent_mmm.experiments,
        "agent_mmm.reports.deck": agent_mmm.reports.deck,
        "agent_mmm.data_audit": agent_mmm.data_audit,
        "agent_mmm.data_advisor": agent_mmm.data_advisor,
        "agent_mmm.compare": agent_mmm.compare,
        "agent_mmm.results_schema": agent_mmm.results_schema,
        "agent_mmm.fit_runner": agent_mmm.fit_runner,
        "agent_mmm.charts": agent_mmm.charts,
        "agent_mmm.budget": agent_mmm.budget,
    }
    pattern = re.compile(r"from (agent_mmm[.\w]*) import ([^\n]+)")
    missing = []
    for path in AGENTS + SKILLS + COMMANDS:
        for module_name, names in pattern.findall(path.read_text(encoding="utf-8")):
            module = modules.get(module_name)
            if module is None:
                continue
            names = names.split("#", 1)[0]
            for name in [n.strip() for n in names.replace("(", "").replace(")", "").split(",")]:
                if name and not hasattr(module, name):
                    missing.append(f"{path.name}: {module_name}.{name}")
    assert not missing, f"documented imports that do not resolve: {missing}"


# --------------------------------------------------------------------------- #
# Commands
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("path", COMMANDS, ids=lambda p: p.stem)
def test_commands_locate_the_library_safely(path):
    """Commands must load agent_mmm from ${CLAUDE_PLUGIN_ROOT}/lib and fail if it
    is unset. Searching ~/.claude, or falling back to '.', imports whichever
    directory named agent_mmm is found first — code from outside the plugin."""
    text = path.read_text(encoding="utf-8")
    assert "rglob(" not in text, f"/{path.stem} searches the filesystem for the library"
    assert "CLAUDE_PLUGIN_ROOT" not in text, f"/{path.stem} still refers to the plugin root"
    if "from agent_mmm" in text:
        assert "$(git rev-parse --show-toplevel)" in text, f"/{path.stem} must locate the repo root"
        assert "python3 - " not in text, f"/{path.stem} must run in the project env ($PY), not system python3"


def test_run_command_defines_gates_for_every_stage():
    text = (CLAUDE_DIR / "commands" / "mmm-starten.md").read_text(encoding="utf-8")
    stages = re.findall(r"^\*\*(\d+) — ", text, re.MULTILINE)
    assert len(stages) >= 14, f"expected the full pipeline, found {len(stages)} stages"
    assert text.count("*Gate:") >= len(stages), "every stage needs a gate"


def test_orchestration_skill_and_run_command_agree_on_owners():
    skill = (CLAUDE_DIR / "skills" / "mmm-regie" / "SKILL.md").read_text(encoding="utf-8")
    run = (CLAUDE_DIR / "commands" / "mmm-starten.md").read_text(encoding="utf-8")
    for agent in SUB_AGENTS:
        assert (f"`{agent}`" in skill) == (f"`{agent}`" in run), (
            f"{agent} is referenced by one of mmm-regie / mmm-starten but not the other"
        )


# --------------------------------------------------------------------------- #
# The research corpus
# --------------------------------------------------------------------------- #
def test_research_corpus_is_valid_and_labelled():
    corpus = yaml.safe_load(
        (PLUGIN_ROOT / "references" / "research_corpus.yaml").read_text(encoding="utf-8")
    )
    assert corpus["frameworks"].keys() >= {"pymc_marketing", "meridian", "robyn"}
    assert corpus["cautions"], "benchmarks without caveats get used as findings"

    halflives = corpus["channel_benchmarks"]["adstock_halflife_weeks"]
    for channel, entry in halflives.items():
        if not isinstance(entry, dict) or "low" not in entry:
            continue
        assert entry["low"] < entry["high"], f"{channel} has an inverted range"
        assert entry["low"] > 0, f"{channel} has a non-positive half-life"


def test_corpus_flags_the_pymc_breaking_change():
    corpus = yaml.safe_load(
        (PLUGIN_ROOT / "references" / "research_corpus.yaml").read_text(encoding="utf-8")
    )
    note = corpus["frameworks"]["pymc_marketing"]["breaking_change_note"]
    assert "1.0" in note and "0.x" in note
