from dataclasses import dataclass

REPORTED_CLAIM_WARNING = ("Reported claim is unverified marketing or survey material: "
    "do not present it as a measured NorthHarvest Care result. Measure the pilot instead.")

@dataclass(frozen=True)
class UseCase:
    name: str
    monthly_volume: int
    impact: int
    risk: int
    readiness: int
    containment_rate: float
    minutes_saved_per_contact: float
    cost_per_minute: float
    monthly_platform_cost: float
    reported_claim_pct: float | None = None

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise ValueError("name is required")
        if self.monthly_volume is None or self.monthly_volume < 0:
            raise ValueError("monthly_volume must be >= 0")
        for field in ("impact", "risk", "readiness"):
            value = getattr(self, field)
            if value is None or not 1 <= value <= 5:
                raise ValueError(f"{field} must be 1..5")
        if not 0 <= self.containment_rate <= 1:
            raise ValueError("containment_rate must be 0..1")
        if self.minutes_saved_per_contact < 0 or self.cost_per_minute < 0:
            raise ValueError("minutes and cost_per_minute must be >= 0")
        if self.monthly_platform_cost < 0:
            raise ValueError("monthly_platform_cost must be >= 0")
        if self.reported_claim_pct is not None and not 0 <= self.reported_claim_pct <= 100:
            raise ValueError("reported_claim_pct must be 0..100")

def pilot_score(case: UseCase) -> float:
    volume_part = min(case.monthly_volume, 10000) / 10000 * 20
    score = (case.impact / 5 * 30 + volume_part
             + case.readiness / 5 * 25 + (6 - case.risk) / 5 * 25)
    return round(score, 1)

def roi_estimate(case: UseCase) -> dict:
    handled = case.monthly_volume * case.containment_rate
    gross_monthly = handled * case.minutes_saved_per_contact * case.cost_per_minute
    net_monthly = gross_monthly - case.monthly_platform_cost
    roi_pct = None
    if case.monthly_platform_cost > 0:
        roi_pct = round(net_monthly / case.monthly_platform_cost * 100, 1)
    warnings = []
    if case.reported_claim_pct is not None:
        warnings.append(REPORTED_CLAIM_WARNING)
        warnings.append(f"Claim of {case.reported_claim_pct}% was excluded from this estimate.")
    if case.containment_rate > 0.8:
        warnings.append("Containment above 80% is optimistic for a first pilot; sensitivity-test it.")
    return {
        "handled_per_month": round(handled, 1),
        "gross_monthly_saving": round(gross_monthly, 2),
        "net_monthly_saving": round(net_monthly, 2),
        "net_annual_saving": round(net_monthly * 12, 2),
        "roi_pct": roi_pct,
        "warnings": warnings,
    }

def go_no_go(case: UseCase) -> dict:
    score = pilot_score(case)
    roi = roi_estimate(case)
    reasons = []
    if case.risk >= 4:
        reasons.append("risk is 4-5: needs extra safeguards and human review before any pilot")
    if case.readiness < 3:
        reasons.append("readiness below 3: knowledge/data/integration not ready")
    if roi["net_monthly_saving"] <= 0:
        reasons.append("net monthly saving is not positive at stated assumptions")
    if score < 50:
        reasons.append("pilot score below 50")
    if score >= 65 and case.risk <= 3 and case.readiness >= 3 and roi["net_monthly_saving"] > 0:
        decision = "GO"
    elif score >= 50 and case.risk <= 4 and roi["net_monthly_saving"] > 0:
        decision = "CONDITIONAL"
    else:
        decision = "NO_GO"
    if decision == "GO" and not reasons:
        reasons.append("score, risk, readiness, and net saving all pass the gate")
    return {"use_case": case.name, "score": score, "decision": decision,
            "reasons": reasons, "roi": roi}

def rank_use_cases(cases):
    if not cases:
        raise ValueError("at least one use case is required")
    names = [c.name for c in cases]
    if len(set(names)) != len(names):
        raise ValueError("use case names must be unique")
    return sorted((go_no_go(c) for c in cases), key=lambda r: r["score"], reverse=True)

def sample_cases():
    return [
        UseCase("Appointment rescheduling", 8000, 4, 2, 4, 0.55, 4.0, 1.20, 6000, reported_claim_pct=70),
        UseCase("Benefits eligibility explanation", 5000, 5, 4, 3, 0.35, 6.0, 1.20, 6000),
        UseCase("Clinical advice triage", 3000, 5, 5, 2, 0.20, 8.0, 1.20, 6000, reported_claim_pct=90),
        UseCase("Opening-hours questions", 1200, 2, 1, 5, 0.80, 2.0, 1.20, 1500),
    ]
