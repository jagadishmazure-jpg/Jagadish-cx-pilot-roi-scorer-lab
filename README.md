# CX Pilot ROI Scorer Lab

By Aventure Cloud

## Recruiter summary

Scores contact-center pilot use cases for fictional NorthHarvest Care on impact, volume, readiness, and risk, estimates return on investment (ROI) with an explicit reported-claim warning, and applies a go / conditional / no-go gate that high ROI alone cannot bypass. Offline, deterministic, standard library only, fictional NorthHarvest Care data. 22 tests.

## Architecture

```mermaid
flowchart LR
  Cases[Use cases: volume impact risk readiness] --> Score[Pilot score 0-100]
  Cases --> ROI[ROI estimate + reported-claim warning]
  Score --> Gate[Go / conditional / no-go gate]
  ROI --> Gate
```

## How it works

Core logic lives in `src/cx_pilot_roi/core.py` as small dataclasses and pure functions. `demo.py` prints a worked example; `eval_gate.py` checks real behaviour including bypass, reject, and absent-input cases and exits non-zero on failure. Knowledge notes are in `knowledge/`.

## Real run output

`python3 demo.py`:

```text
NorthHarvest Care (fictional) pilot use-case scoring
- Appointment rescheduling: score=80.0 decision=GO net_monthly=15120.0 roi_pct=252.0
    reason: score, risk, readiness, and net saving all pass the gate
    warning: Reported claim is unverified marketing or survey material: do not present it as a measured NorthHarvest Care result. Measure the pilot instead.
    warning: Claim of 70% was excluded from this estimate.
- Benefits eligibility explanation: score=65.0 decision=CONDITIONAL net_monthly=6600.0 roi_pct=110.0
    reason: risk is 4-5: needs extra safeguards and human review before any pilot
- Opening-hours questions: score=64.4 decision=CONDITIONAL net_monthly=804.0 roi_pct=53.6
- Clinical advice triage: score=51.0 decision=NO_GO net_monthly=-240.0 roi_pct=-4.0
    reason: risk is 4-5: needs extra safeguards and human review before any pilot
    reason: readiness below 3: knowledge/data/integration not ready
    reason: net monthly saving is not positive at stated assumptions
    warning: Reported claim is unverified marketing or survey material: do not present it as a measured NorthHarvest Care result. Measure the pilot instead.
    warning: Claim of 90% was excluded from this estimate.
```

`python3 eval_gate.py`:

```text
PASS: sample cases rank and score
PASS: good pilot reaches GO
PASS: high ROI cannot bypass high-risk gate
PASS: reported claim warned and excluded
PASS: negative volume rejected
PASS: absent readiness rejected
PASS: containment >1 rejected
GATE: PASS
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
python3 -m pytest -q   # with PYTHONPATH=src, or uv run --with pytest python -m pytest -q
```

## Honest limits

Scores and ROI are arithmetic on stated assumptions, not a forecast. Containment, minutes saved, and cost per minute must be measured in a real pilot. Nothing is deployed and no real customer data is used.
