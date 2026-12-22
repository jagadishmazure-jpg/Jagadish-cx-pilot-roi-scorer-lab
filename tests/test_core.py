import pytest
from cx_pilot_roi.core import *

def case(**kw):
    base = dict(name="Rescheduling", monthly_volume=8000, impact=4, risk=2, readiness=4,
                containment_rate=0.55, minutes_saved_per_contact=4.0, cost_per_minute=1.2,
                monthly_platform_cost=6000)
    base.update(kw); return UseCase(**base)

def test_score_in_range():
    assert 0 <= pilot_score(case()) <= 100
def test_score_rewards_impact_and_readiness():
    assert pilot_score(case(impact=5, readiness=5)) > pilot_score(case(impact=1, readiness=1))
def test_score_penalises_risk():
    assert pilot_score(case(risk=1)) > pilot_score(case(risk=5))
def test_volume_capped():
    assert pilot_score(case(monthly_volume=10000)) == pilot_score(case(monthly_volume=99999))
def test_roi_math():
    r = roi_estimate(case())
    assert r["handled_per_month"] == 4400.0
    assert r["gross_monthly_saving"] == 21120.0
    assert r["net_monthly_saving"] == 15120.0
    assert r["net_annual_saving"] == 181440.0
def test_roi_pct():
    assert roi_estimate(case())["roi_pct"] == 252.0
def test_reported_claim_warning_present():
    r = roi_estimate(case(reported_claim_pct=70))
    assert any("unverified" in w for w in r["warnings"])
    assert any("excluded" in w for w in r["warnings"])
def test_reported_claim_does_not_change_estimate():
    assert roi_estimate(case(reported_claim_pct=99))["net_monthly_saving"] == roi_estimate(case())["net_monthly_saving"]
def test_no_claim_no_warning():
    assert roi_estimate(case())["warnings"] == []
def test_optimistic_containment_warned():
    assert any("optimistic" in w for w in roi_estimate(case(containment_rate=0.95))["warnings"])
def test_go_decision():
    assert go_no_go(case())["decision"] == "GO"
def test_high_roi_cannot_bypass_high_risk():
    r = go_no_go(case(monthly_volume=10000, impact=5, readiness=5, risk=5,
                      containment_rate=0.9, minutes_saved_per_contact=20))
    assert r["decision"] != "GO"
    assert any("risk" in x for x in r["reasons"])
def test_low_readiness_blocks_go():
    assert go_no_go(case(readiness=1))["decision"] != "GO"
def test_negative_net_saving_no_go():
    assert go_no_go(case(monthly_volume=10, monthly_platform_cost=9000))["decision"] == "NO_GO"
def test_conditional_band():
    r = go_no_go(case(impact=3, risk=4, readiness=3, monthly_volume=4000))
    assert r["decision"] in ("CONDITIONAL", "NO_GO") and r["decision"] != "GO"
def test_rank_orders_by_score():
    ranked = rank_use_cases(sample_cases())
    assert [r["score"] for r in ranked] == sorted((r["score"] for r in ranked), reverse=True)
def test_sample_clinical_advice_not_go():
    ranked = {r["use_case"]: r for r in rank_use_cases(sample_cases())}
    assert ranked["Clinical advice triage"]["decision"] == "NO_GO"
def test_reject_negative_volume():
    with pytest.raises(ValueError): case(monthly_volume=-1)
def test_reject_out_of_range_scores():
    with pytest.raises(ValueError): case(impact=6)
    with pytest.raises(ValueError): case(risk=0)
def test_absent_readiness_rejected():
    with pytest.raises(ValueError): case(readiness=None)
def test_reject_containment_over_one():
    with pytest.raises(ValueError): case(containment_rate=1.5)
def test_reject_empty_and_duplicate_ranking():
    with pytest.raises(ValueError): rank_use_cases([])
    with pytest.raises(ValueError): rank_use_cases([case(), case()])
