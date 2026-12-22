import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
from cx_pilot_roi.core import *

failures = []
def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}: {name}")
    if not cond: failures.append(name)

ranked = rank_use_cases(sample_cases())
check("sample cases rank and score", len(ranked) == 4 and ranked[0]["score"] >= ranked[-1]["score"])
check("good pilot reaches GO", any(r["decision"] == "GO" for r in ranked))
hot = UseCase("Hot but risky", 10000, 5, 5, 5, 0.9, 30, 2.0, 1000, reported_claim_pct=95)
check("high ROI cannot bypass high-risk gate", go_no_go(hot)["decision"] != "GO")
check("reported claim warned and excluded",
      any("unverified" in w for w in roi_estimate(hot)["warnings"]))
for label, kwargs in [("negative volume rejected", dict(monthly_volume=-5)),
                      ("absent readiness rejected", dict(readiness=None)),
                      ("containment >1 rejected", dict(containment_rate=2))]:
    base = dict(name="X", monthly_volume=100, impact=3, risk=2, readiness=3,
                containment_rate=0.5, minutes_saved_per_contact=3, cost_per_minute=1,
                monthly_platform_cost=100)
    base.update(kwargs)
    try:
        UseCase(**base); check(label, False)
    except ValueError:
        check(label, True)
print("GATE: " + ("PASS" if not failures else f"FAIL {failures}"))
sys.exit(0 if not failures else 1)
