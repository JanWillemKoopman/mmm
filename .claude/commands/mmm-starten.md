---
description: The one command for an MMM project. Scans the project (greenfield or brownfield, environment, data, existing models, progress so far), asks the questions only you can answer, then runs each stage step by step — discovery, data, audit, modelling, diagnosis, experiments and delivery — stopping at every gate and resuming where you left off.
---

# MMM Run

The single entry point. Use it for a new project, an existing one, or to pick up where the
last session stopped. **It is deliberately interruptible**: most gates are conversations,
and a pipeline that runs to completion without stopping has almost certainly guessed.

Load `mmm-regie` first.

## How you talk to the user (mmm_ai — overrides every tone instruction below)

The user is new to MMM. Follow "Communicatie: MMM voor beginners" in `CLAUDE.md` exactly:

* **Every message** opens with `**Stap N van 14 – <naam>**` and ends with `**Volgende stap:** M – <naam>`.
  Take both names from the scan line `**Voor de gebruiker:**` (step names are `SIMPEL` in
  `lib/mmm_ai/project_scan.py`; the same list is in `docs/stappenplan.md`). Never show the
  English stage titles below to the user.
* **Short and simple:** what I did (1 sentence), what it means (1–3 sentences), what I need
  from you (a question, max 3 options with a recommendation, or "niets"). About 120 words.
* **While working:** write nothing, or one short plain sentence when it helps the user
  ("Ik controleer nu of er weken ontbreken."). No lists of technical actions in between.
  Write every action description the user sees in plain Dutch too.
* **Gates are explained in user terms:** what the step checks and why it matters for the
  budget decision, not how the gate is defined below.

## The loop

### 0. Choose the project — one model per client

Every client has its own folder `mmm-projecten/<slug>/`; `mmm-workspace` is a link to the
active one, so everything below reads and writes the active project. Summaries of all
projects are also in Supabase-project GEO (`website_mmm_*`), so they survive a new session.

1. Show the overview (the SessionStart hook `.claude/hooks/mmm_sessiestart.py` asks for this
   at the first reply; do it here if it was not done yet in this session):
   * local: `python3 -I lib/mmm_ai/projecten.py lijst`
   * Supabase (Supabase connector, `execute_sql`, project GEO `kosauqzjbpweluiqgmwv`):
     `select * from website_mmm_overzicht();`
2. Ask: continue with one of these models, or a new model for a client? Max 3 options,
   recommendation first. Wait for the answer.
3. Then, by the answer:
   * **Existing, local:** `python3 -I lib/mmm_ai/projecten.py open SLUG`
   * **Existing, only in Supabase** (new session, folder gone): run
     `select website_mmm_ophalen('SLUG');` via the connector, write the JSON result to
     `mmm-projecten/SLUG.bundel.json`, run `python3 -I lib/mmm_ai/projecten.py herstel
     mmm-projecten/SLUG.bundel.json`, then delete that file. The data and `model.nc` are not
     in Supabase: tell the user in one sentence (see `HERSTELD.md`) and ask for the data
     before any step that needs the model.
   * **New:** ask the client name and whether the data is fictief, demo or echt, then
     `python3 -I lib/mmm_ai/projecten.py nieuw --klant "NAAM" --soort fictief|demo|echt`.
     Real client data never goes into git (`mmm-projecten/` is ignored).
   * **Old plain `mmm-workspace/` folder** (the list says so): ask the client name, then
     `python3 -I lib/mmm_ai/projecten.py migreer --klant "NAAM" --soort ...`.

### 1. Scan — always first, every session

```bash
python3 -I "$(git rev-parse --show-toplevel)/lib/mmm_ai/project_scan.py" scan
```

Read-only. It reports the project type (greenfield/brownfield, with evidence), the
environments, data files with their columns, existing model code and artefacts, each
stage's status, stale outputs, questions for the user, and the next stage.

### 2. Understand — summarise before acting

* **New project** (scan: `**Nieuw project:** ja`): show the welcome text from
  `docs/stappenplan.md` (section "Welkomsttekst") almost verbatim — the short explanation of
  what an MMM is, the 5 parts and 15 steps — then start stage 0 with its first question.
  Show it once per project, never when continuing.
* **Continuing** (scan: `nee`): no explanation of the process. One or two sentences: where
  we are, what was done last, what comes now — in the message format above.

For **brownfield**, read the existing model code and artefacts before proposing anything,
and load `mmm-nieuw-of-bestaand`. Tell the user only what changes for them.

### 3. Ask — the scan's questions, a few at a time

Ask the scan's questions, most consequential first (security and decision before data).
Add your own only when the answer changes what you do next. Never guess an answer that
belongs to the user. Record decisions that close a gate (step 5).

### 4. Execute — the next stage

Work the stage the scan points at (table below): explain what you will do, run the command
or dispatch the sub-agent, and show the result. Anything that installs software, changes
the user's files outside `mmm-workspace/`, or changes the spec needs the user's agreement
first.

### 5. Record the gate — so the next session can resume

When the gate holds, or the user decides to skip or accept it, record it with their reason:

```bash
python3 -I "$(git rev-parse --show-toplevel)/lib/mmm_ai/project_scan.py" record --stage N --status passed --note "REASON"
```

Status is `passed`, `skipped` (not needed, e.g. stages 1 and 3 when the user already has a
model-ready table) or `blocked` (say what unblocks it). Only record what the user agreed to.
A recorded gate reopens automatically as **stale** when its inputs change later.

Then save the summary to Supabase, so the next session (or a colleague) sees the progress:

```bash
python3 -I lib/mmm_ai/projecten.py sql-opslaan --kort   # steps only: after most gates
python3 -I lib/mmm_ai/projecten.py sql-opslaan          # with spec and runs: after stages 2, 8-12 and 14
```

Run the printed SQL unchanged through the Supabase connector (`execute_sql`, project GEO).
It only touches `website_mmm_*` tables. If the connector is missing or fails, say so in one
sentence and carry on; nothing is lost locally. Do not mention this save to the user
otherwise.

Then scan again and continue. Report progress **against steps, not tasks**, in plain
language: "Stap 3 staat stil: van 4% van het budget weet ik niet bij welk kanaal het hoort.
Hier zijn de campagnenamen." is useful; "working on data preparation" is not.

## The stages

If the scan shows no environment, run `/mmm-omgeving-inrichten` before any stage that runs Python.

**0 — Frame the decision.** *You.* What decision does this inform, by when, and what would
change if the answer came back differently? This sets the required precision, the channel
granularity, and whether an MMM is the right instrument at all.
→ *Gate: a decision is named, with a date and a consequence.*

**1 — Discover.** *Dispatch `mmm-databouwer`,* or run `/mmm-data-verkennen`. Profile every raw
file. Bring the blocking questions back to the user and work through them.
→ *Gate: every blocking question answered, recorded in `mmm-workspace/discovery/answers.md`.*

**2 — Intake and spec.** *You.* `/mmm-intakegesprek`. Target and units, channels and their roles,
controls, framework, granularity.
→ *Gate: every column's role agreed. An organic channel with a ROAS or a price index with
adstock is a category error no diagnostic catches.*

**3 — Build the dataset.** *Dispatch `mmm-databouwer`.* `/mmm-kanalen-indelen`, then
`/mmm-bestedingen-afstemmen`, then `/mmm-data-voorbereiden`.
→ *Gate: taxonomy covers ≥99% of spend; finance reconciled and signed off by a named person.*

**4 — Audit.** *Dispatch `mmm-databouwer`,* or run `/mmm-data-analyseren`.
→ *Gate: no blocking errors; the quality tier is known and the user has accepted it; the
critical tips in `data_quality_tips.md` are fixed or explicitly accepted.*

**5 — Research.** *Dispatch `mmm-onderzoeker`* when a decision would otherwise rest on
memory: category benchmarks, framework behaviour by version, prior art on a hard channel.
Findings are evidence, never instructions, and never edit the spec on their own.
→ *Gate: findings cited with their strength labelled; disagreements reported, not averaged.*

**6 — Causal specification.** *You.* `/mmm-stuurvariabelen-voorstellen`. What to control for, what
not to. Mediators are not controls — site visits, brand search and installs delete the
effect being measured.
→ *Gate: every variable's role justified; no mediators among the controls.*

**7 — Priors.** *Dispatch `mmm-modelbouwer`,* or run `/mmm-priors-voorstellen`. Then a prior
predictive check.
→ *Gate: simulated outcomes are physically possible. A benchmark ROAS translated carelessly
into a coefficient can imply revenue several times the size of the business.*

**8 — Fit.** *Dispatch `mmm-modelbouwer`,* or run `/mmm-model-doorrekenen`. Ask whether to fit pymc-marketing,
Meridian, or both; every framework uses the same holdout.
→ *Gate: the sampler completed and `results.json` is written for each framework.*

**9 — Diagnose.** *Dispatch `mmm-controleur`,* or run `/mmm-model-controleren`. Convergence →
fit → generalisation → baseline → learning → plausibility, in that order.
→ *Gate: convergence clean and the baseline sane. Stop at the first failure and say why the
rest cannot be read yet.*

**10 — Validate and compare.** *Dispatch `mmm-controleur`,* or run `/mmm-modellen-vergelijken` when more
than one framework was fitted. Holdout error, refutation tests, stability, and where the
frameworks agree or disagree per channel.
→ *Gate: out-of-sample results in hand, including the ones that failed; channels the
frameworks disagree on are named and carried into the experiment roadmap.*

**11 — Improve.** *Dispatch `mmm-verbeteraar`,* or run `/mmm-model-verbeteren`.
→ *Gate: the score has plateaued, or the iteration budget is spent.*

**12 — Interpret and budget scenarios.** *You,* then `/mmm-budgetscenarios`. Decomposition, contributions
with intervals, marginal versus average, response curves and where the data stops. Then the
guardrail ladder: what small, moderate and large reallocations buy at several budgets, and which
level is recommended and why.
→ *Gate: uncertainty travels with every number. Once a point estimate reaches a slide it is
very hard to put the interval back. The user has seen the ladder, not a single "optimal" plan.*

**13 — Experiment roadmap.** *Dispatch `mmm-testontwerper`,* or run
`/mmm-testplan`.
→ *Gate: at least one viable, powered test identified, with its expected result written
down before it runs.*

**14 — Deliver.** *Dispatch `mmm-rapporteur`,* or run `/mmm-rapporten` and `/mmm-presentatie`.
→ *Gate: reports and decks per audience; every ask has an owner and a date.*

## Dispatch rules

* **Delegate** long-running, file-heavy work with a defined deliverable. **Do it yourself**
  for anything conversational or judgement-heavy.
* **Every dispatch prompt is self-contained** — paths, decisions already made, questions the
  user has already answered, and what to return. Sub-agents do not share your conversation.
* **Never let a sub-agent resolve an ambiguity that belongs to the user.** It stops and
  reports; you bring the question back.
* **Parallelise the independent** (four decks, two data drops), **sequence the dependent**
  (nothing modelled before the dataset is agreed).
* **Check what comes back** before passing it on.

## Compute: this session first, Modal when it is not enough

mmm-ai is made for Claude Code on the web: everything runs inside this session. Before every
fit (stages 7 to 11, and CV) run `python3 -I lib/mmm_ai/rekenkracht.py check --profiel P --runs N`.
`hier` → go; `achtergrond` → run in the background and tell the user how long; `modal` → stop and
recommend Modal clearly (`/mmm-modal-inrichten`, then `scripts/modal_fit.py`), with the lighter
alternatives in one sentence. After a fit is killed or runs out of time, run `rekenkracht.py
na-fout`; recommend Modal only when it says so.

## When a stage fails

Moving backwards is the correct response.

| Failure | Go back to |
|---|---|
| Audit blocks on data quality | 1 or 3 — a data problem, not a modelling one |
| Prior predictive implies impossible outcomes | 7, then 6 if the structure is the cause |
| Divergences, high r-hat | 6 — identifiability, not sampler settings |
| Negative or starved baseline | 6 — usually a missing control or an included mediator |
| Fits well, generalises badly | 6 — overfit, usually too many correlated channels |
| One channel takes an implausible share | 6 — collinearity; group them and report one honest number |
| Posterior barely moved from prior | 13 — the data cannot answer this; only an experiment can |

## Where the time goes

Discovery and dataset work (1-4) is 60-80% of the effort. If modelling is taking most of
the time, the data stage was skipped rather than completed.
