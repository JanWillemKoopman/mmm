---
description: Set up Modal (pay-per-minute cloud compute) for fits that are too heavy for the Claude Code session — only when the compute check (lib/mmm_ai/rekenkracht.py) or a failed fit says so. Guides the user through an account, a token in the environment settings, and a test run.
---

# Modal inrichten — extra rekenkracht, alleen als het nodig is

Most models fit fine inside the Claude Code session. Use this only when
`python3 -I lib/mmm_ai/rekenkracht.py check ...` says `modal`, or `na-fout` says a fit ran out of
memory or time. Follow "MMM voor beginners" in `CLAUDE.md`; every message opens with
`**Modal, stap N van 4 – <naam>**`.

## 1. Uitleggen en akkoord

In at most 4 sentences: the model is too heavy for this session (say why, from the check: time,
memory or disk); Modal rents a bigger computer per minute and stops when the work is done; a
new account comes with free monthly credit (check the current offer on modal.com, do not quote a
number from memory); costs show in the Modal dashboard, where a spending limit can be set.
Also give the alternatives in one sentence: a lighter profile, fewer runs, or fewer regions.
**Vraag:** Modal set up now, or a lighter alternative first?

## 2. Account en sleutel (the user does this)

Tell the user, step by step:
1. Make an account at https://modal.com (log in with GitHub is fine).
2. In the Modal dashboard: Settings → API Tokens → New Token. It shows a **token id** and a
   **token secret**.
3. Put both in the settings of the Claude Code environment, never in the chat:
   on claude.ai/code, open the environment menu in the session's title bar → the environment
   → Edit → Environment variables, and add
   `MODAL_TOKEN_ID=...` and `MODAL_TOKEN_SECRET=...`. Then start a new session (variables are
   read at the start).
   Say plainly: these are stored with the environment, so only use an environment that is
   yours, not one shared with the organization.
4. Optional, advised: set a monthly spending limit in the Modal dashboard.

Do not use `request_credential` or `update_environment` for these tokens: the Modal client reads
them from environment variables, and secrets never go through the chat or a tool you call.

## 3. Verbinding testen

In the new session:

```bash
test -n "$MODAL_TOKEN_ID" && test -n "$MODAL_TOKEN_SECRET" && echo "sleutels aanwezig"
uvx --from modal modal token info
```

* Keys missing → step 2.3 was not done, or the session started before; ask for a new session.
* A network refusal from the proxy (not a login error) → the environment does not allow Modal.
  Read the environment tools' guidance (`get_environment`) and, with the user's approval,
  allow the hosts `api.modal.com` and `modal.com`.
* A login error → the token is wrong or revoked; make a new one in step 2.

## 4. Proefrit, dan de echte berekening

Smallest possible run first (a few minutes, a few cents), so the first real run does not fail
on setup:

```bash
uvx --from modal modal run scripts/modal_fit.py --profiel smoke --run-id modal_proef
```

The first run builds the software on Modal (several minutes); later runs start faster. When it
says `Klaar:`, the run folder is in `mmm-workspace/runs/modal_proef/`. Delete that test run
afterwards (`rm -r mmm-workspace/runs/modal_proef`).

Then the real fit, with the profile the user chose:

```bash
uvx --from modal modal run scripts/modal_fit.py --profiel final [--holdout auto]
```

Bigger machine for regional (geo) models: `MMM_MODAL_CPU=16 MMM_MODAL_GB=64` in front of the
command. Then continue with the normal steps (diagnose, validation) on the downloaded run, exactly
as for a run fitted here; `metrics.json` records `gerekend_op: modal`.

Long runs: start the command in the background and tell the user how long it may take (the
check gives an estimate; Modal is usually 2 to 4 times faster than this session).

## Rules

* Never ask for, show or store a Modal token in the chat, the repository or `mmm-instellingen.json`.
* Modal costs money: always say so before the first run, and never start a run the user did not
  agree to.
* Record that Modal is set up: `python3 -I lib/mmm_ai/projecten.py instellingen --modal`.
