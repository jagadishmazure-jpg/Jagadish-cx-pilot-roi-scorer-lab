import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
from cx_pilot_roi.core import rank_use_cases, sample_cases

print("NorthHarvest Care (fictional) pilot use-case scoring")
for r in rank_use_cases(sample_cases()):
    print(f"- {r['use_case']}: score={r['score']} decision={r['decision']} "
          f"net_monthly={r['roi']['net_monthly_saving']} roi_pct={r['roi']['roi_pct']}")
    for reason in r["reasons"]:
        print(f"    reason: {reason}")
    for warning in r["roi"]["warnings"]:
        print(f"    warning: {warning}")
