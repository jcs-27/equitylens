#!/usr/bin/env python3
"""
EquityLens — Childhood Cancer Survival Gap Simulator
======================================================

An educational / advocacy command-line tool that models how healthcare
access factors shift survival probability for pediatric Burkitt lymphoma
patients, illustrating the real-world gap between high-income and
low-income treatment settings.

IMPORTANT: This is an educational and advocacy tool, NOT a clinical or
diagnostic instrument. It does not predict outcomes for any real patient
and must never be used to guide treatment decisions. All baseline figures
are drawn from published epidemiological literature on Burkitt lymphoma
outcomes and are used here to illustrate systemic, not individual, risk.

Author: Njooh Jim-Carey Toh
"""

import argparse
import sys
from dataclasses import dataclass
from datetime import datetime

# ---------------------------------------------------------------------------
# Baseline published figures (illustrative, sourced from public epidemiological
# literature on endemic Burkitt lymphoma outcomes in Africa vs high-income
# settings). These are the two anchor points the model interpolates between.
# ---------------------------------------------------------------------------
BASELINE_SURVIVAL = {
    "high-income": 0.90,
    "low-income": 0.45,
}

SETTING_LABELS = {
    "high-income": "High-Income Healthcare Setting",
    "low-income": "Low-Income Healthcare Setting (endemic region, e.g. Sub-Saharan Africa)",
}


@dataclass
class PatientProfile:
    setting: str
    diagnosis_delay_days: int
    chemo_access: float       # 0.0 - 1.0 (fraction of full standard-of-care access)
    nutrition_status: str     # "good", "moderate", "poor"
    followup_adherence: float # 0.0 - 1.0


NUTRITION_PENALTY = {
    "good": 0.0,
    "moderate": -0.05,
    "poor": -0.12,
}


NUTRITION_FACTOR = {
    "good": 1.00,
    "moderate": 0.95,
    "poor": 0.88,
}


def compute_survival_probability(profile: PatientProfile) -> float:
    """
    Illustrative weighted model. NOT a clinical prediction tool.

    Starts from the published baseline for the setting, then applies
    multiplicative factors for the elements known in the literature to
    most affect real-world outcomes in resource-limited settings:
    diagnostic delay, treatment access, nutritional status, and
    follow-up adherence. Factors are deliberately bounded so no single
    input can collapse the estimate to zero — the point is to show a
    realistic spread, not a worst-case cliff.
    """
    base = BASELINE_SURVIVAL[profile.setting]

    # Diagnostic delay: Burkitt lymphoma's ~25hr cell doubling time means
    # delay matters a lot, but the factor is floored at 0.6.
    delay_factor = max(0.6, 1 - profile.diagnosis_delay_days / 500)

    # Chemo access: floored at 0.8 so partial access still means a real chance.
    chemo_factor = 0.8 + 0.2 * profile.chemo_access

    # Nutrition status
    nutrition_factor = NUTRITION_FACTOR[profile.nutrition_status]

    # Follow-up adherence (missed follow-up -> missed relapse detection)
    followup_factor = 0.9 + 0.1 * profile.followup_adherence

    probability = base * delay_factor * chemo_factor * nutrition_factor * followup_factor
    return max(0.05, min(0.99, probability))


def render_bar(label: str, value: float, width: int = 40) -> str:
    filled = int(value * width)
    bar = "█" * filled + "░" * (width - filled)
    return f"{label:<32} [{bar}] {value*100:5.1f}%"


def cmd_simulate(args):
    profile = PatientProfile(
        setting=args.setting,
        diagnosis_delay_days=args.delay,
        chemo_access=args.chemo_access,
        nutrition_status=args.nutrition,
        followup_adherence=args.followup,
    )
    prob = compute_survival_probability(profile)

    print("\nEquityLens — Simulation Result")
    print("=" * 60)
    print(f"Setting:              {SETTING_LABELS[profile.setting]}")
    print(f"Diagnosis delay:       {profile.diagnosis_delay_days} days")
    print(f"Chemo access:          {profile.chemo_access*100:.0f}% of standard of care")
    print(f"Nutrition status:      {profile.nutrition_status}")
    print(f"Follow-up adherence:   {profile.followup_adherence*100:.0f}%")
    print("-" * 60)
    print(render_bar("Estimated survival probability", prob))
    print("=" * 60)
    print("\nThis is an educational estimate, not a clinical prediction.\n")


def cmd_compare(args):
    print("\nEquityLens — Baseline Comparison")
    print("=" * 60)
    high = PatientProfile("high-income", 3, 1.0, "good", 1.0)
    low = PatientProfile("low-income", 45, 0.5, "moderate", 0.6)

    print(render_bar("High-income baseline", compute_survival_probability(high)))
    print(render_bar("Low-income baseline", compute_survival_probability(low)))
    print("=" * 60)
    gap = compute_survival_probability(high) - compute_survival_probability(low)
    print(f"\nModeled survival gap: {gap*100:.1f} percentage points.")
    print("Same disease. Same biology. Different odds — driven by access, not fate.\n")


def cmd_report(args):
    profile = PatientProfile(
        setting=args.setting,
        diagnosis_delay_days=args.delay,
        chemo_access=args.chemo_access,
        nutrition_status=args.nutrition,
        followup_adherence=args.followup,
    )
    prob = compute_survival_probability(profile)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    report = f"""EQUITYLENS SIMULATION REPORT
Generated: {timestamp}
{'=' * 60}

SETTING: {SETTING_LABELS[profile.setting]}

INPUT FACTORS
  Diagnosis delay:      {profile.diagnosis_delay_days} days
  Chemo access:         {profile.chemo_access*100:.0f}%
  Nutrition status:     {profile.nutrition_status}
  Follow-up adherence:  {profile.followup_adherence*100:.0f}%

RESULT
  Estimated survival probability: {prob*100:.1f}%

CONTEXT
  Published baseline survival for endemic Burkitt lymphoma:
    High-income settings:  ~90% (4-year survival)
    Low-income settings:   ~45% (4-year survival)

  This tool illustrates how modifiable systemic factors — not the
  disease itself — drive the gap between these two numbers.

DISCLAIMER
  This is an educational and advocacy tool. It does not predict
  outcomes for any real patient and must never inform treatment
  decisions.
{'=' * 60}
"""
    if args.output:
        with open(args.output, "w") as f:
            f.write(report)
        print(f"Report written to {args.output}")
    else:
        print(report)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="equitylens",
        description="Childhood cancer survival gap simulator — educational/advocacy tool.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    def add_common_args(p):
        p.add_argument("--setting", choices=["high-income", "low-income"], default="low-income")
        p.add_argument("--delay", type=int, default=30, help="Diagnosis delay in days")
        p.add_argument("--chemo-access", type=float, default=0.6, dest="chemo_access",
                        help="Fraction of standard-of-care chemo access (0.0-1.0)")
        p.add_argument("--nutrition", choices=["good", "moderate", "poor"], default="moderate")
        p.add_argument("--followup", type=float, default=0.6, help="Follow-up adherence (0.0-1.0)")

    sim_p = subparsers.add_parser("simulate", help="Run a single simulation")
    add_common_args(sim_p)
    sim_p.set_defaults(func=cmd_simulate)

    cmp_p = subparsers.add_parser("compare", help="Compare high-income vs low-income baselines")
    cmp_p.set_defaults(func=cmd_compare)

    rep_p = subparsers.add_parser("report", help="Generate a text report")
    add_common_args(rep_p)
    rep_p.add_argument("--output", type=str, default=None, help="File path to write the report to")
    rep_p.set_defaults(func=cmd_report)

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
