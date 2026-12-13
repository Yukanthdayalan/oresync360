"""
OreSync-360 Synthetic Siding Telemetry Generator
==================================================

Generates two calibrated synthetic datasets that stand in for the real
OT/SCADA and lab-assay feeds a live mine siding would produce:

1. Continuous telemetry (1-5 second cadence)
   - Conveyor belt throughput (TPH)
   - RLS overhead silo fill level (%)
   - Train crawl speed (km/h) while under the chute
   - Per-wagon weighbridge weight (t), 59 wagons/rake (BOXN)
   - Elapsed free-time and live demurrage cost, computed against the
     REAL Indian Railways free-time/slab rules (not invented numbers)

2. Periodic assay & moisture strata records (every 2-4 hours)
   - Per-stockpile, per-layer Fe% grade and moisture%

Calibration sources (see calibration_sources.md in this folder for links):
- Conveyor TPH / silo-bunker capacity: published NTPC tender
  specifications (2,500-4,000 TPH conveyor ratings, 3,000-10,000t
  silo/bunker capacities) and a Ministry of Coal PIB release on RLS
  silo commissioning.
- Free-time, base rate, and escalation slabs: Indian Railways'
  published demurrage/wharfage rules (5-hour mechanized loading free
  time for BOXN-type wagons; base rate Rs.150/wagon/hour or part
  thereof; +10% past 6h, +25% past 12h, +50% past 24h, 2x past 48h,
  3x past 72h).

Usage:
    python generate_telemetry.py --scenario baseline
    python generate_telemetry.py --scenario monsoon --out-dir ./data/sample_output
    python generate_telemetry.py --scenario reclaimer_drop
    python generate_telemetry.py --scenario rake_bunching

Scenarios model the same disruptions used in the What-If sandbox, so
the demo and this generator stay consistent with each other.
"""

import argparse
import os
import numpy as np
import pandas as pd

RNG_SEED = 42
WAGONS_PER_RAKE = 59
NOMINAL_WAGON_WEIGHT_T = 66.5          # mid-point of ~66-68t published range
FREE_TIME_MIN = 5 * 60                  # 5-hour mechanized loading free time
BASE_RATE_PER_WAGON_HR = 150            # Rs., base demurrage rate
TICK_SECONDS = 3                        # telemetry cadence (1-5s band, mid-point)

# Conveyor / silo ranges calibrated to published NTPC tender specs
TPH_MIN, TPH_MAX = 2500, 4000
SILO_CAPACITY_T = 6000                  # mid-point of 3,000-10,000t published range

SCENARIOS = ["baseline", "monsoon", "reclaimer_drop", "rake_bunching"]


def demurrage_for_elapsed_minutes(elapsed_min: float) -> float:
    """
    Computes live demurrage cost in rupees for the whole rake, given
    elapsed minutes since rake placement, using the REAL Indian
    Railways free-time + slab escalation rules (not an invented curve).
    Part of an hour counts as a full billable hour.
    """
    over_min = max(0.0, elapsed_min - FREE_TIME_MIN)
    if over_min <= 0:
        return 0.0

    billable_hours = int(np.ceil(over_min / 60.0))
    total = 0.0
    for h in range(1, billable_hours + 1):
        hour_mark = h  # which billable hour this is, counted from breach
        if hour_mark <= 6:
            rate = BASE_RATE_PER_WAGON_HR
        elif hour_mark <= 12:
            rate = BASE_RATE_PER_WAGON_HR * 1.10
        elif hour_mark <= 24:
            rate = BASE_RATE_PER_WAGON_HR * 1.25
        elif hour_mark <= 48:
            rate = BASE_RATE_PER_WAGON_HR * 1.50
        elif hour_mark <= 72:
            rate = BASE_RATE_PER_WAGON_HR * 2.00
        else:
            rate = BASE_RATE_PER_WAGON_HR * 3.00
        total += rate * WAGONS_PER_RAKE
    return round(total, 2)


def generate_continuous_telemetry(scenario: str, duration_hours: float, rng) -> pd.DataFrame:
    n_ticks = int(duration_hours * 3600 / TICK_SECONDS)
    timestamps = np.arange(n_ticks) * TICK_SECONDS

    base_tph = rng.uniform(TPH_MIN, TPH_MAX)
    tph = base_tph + rng.normal(0, 60, size=n_ticks)

    moisture_shift = 0.0
    tph_multiplier = np.ones(n_ticks)

    if scenario == "monsoon":
        # +12% ore moisture -> chute throttling drags throughput down
        moisture_shift = 12.0
        onset = int(0.25 * n_ticks)
        tph_multiplier[onset:] = 0.75
    elif scenario == "reclaimer_drop":
        # Reclaimer #1 speed drop: ~3800 -> 2100 TPH equivalent fractional hit
        onset = int(0.20 * n_ticks)
        tph_multiplier[onset:] = 2100 / 3800
    elif scenario == "rake_bunching":
        # Two rakes queued back-to-back -> effective free-time clock
        # keeps running while the second rake waits on the first
        duration_hours = duration_hours * 1.6

    tph = np.clip(tph * tph_multiplier, 300, TPH_MAX + 200)

    # Silo fill level: simple inflow (reclaimer feed) vs outflow (chute to wagons)
    silo_fill_t = np.zeros(n_ticks)
    silo_fill_t[0] = 0.85 * SILO_CAPACITY_T  # pre-staged per Workflow A
    outflow_tph = base_tph * 0.95
    for i in range(1, n_ticks):
        inflow = tph[i] * (TICK_SECONDS / 3600.0)
        outflow = outflow_tph * (TICK_SECONDS / 3600.0)
        silo_fill_t[i] = np.clip(silo_fill_t[i - 1] + inflow - outflow, 0, SILO_CAPACITY_T)
    silo_fill_pct = 100 * silo_fill_t / SILO_CAPACITY_T

    train_crawl_kmph = np.clip(rng.normal(6.5, 0.3, size=n_ticks), 4.0, 8.0)

    elapsed_min = timestamps / 60.0
    demurrage_rs = np.array([demurrage_for_elapsed_minutes(m) for m in elapsed_min])

    df = pd.DataFrame({
        "timestamp_s": timestamps,
        "scenario": scenario,
        "conveyor_tph": np.round(tph, 1),
        "silo_fill_pct": np.round(silo_fill_pct, 2),
        "train_crawl_kmph": np.round(train_crawl_kmph, 2),
        "moisture_shift_pct": moisture_shift,
        "elapsed_free_time_min": np.round(elapsed_min, 2),
        "free_time_remaining_min": np.round(FREE_TIME_MIN - elapsed_min, 2),
        "live_demurrage_rs": demurrage_rs,
    })
    return df


def generate_wagon_weighbridge(scenario: str, rng) -> pd.DataFrame:
    weights = np.round(rng.normal(NOMINAL_WAGON_WEIGHT_T, 0.6, size=WAGONS_PER_RAKE), 2)
    weights = np.clip(weights, 60.0, 71.0)  # published BOXN payload band
    df = pd.DataFrame({
        "scenario": scenario,
        "wagon_no": np.arange(1, WAGONS_PER_RAKE + 1),
        "wagon_weight_t": weights,
    })
    df["deadfreight_t"] = np.round(np.clip(68.0 - df["wagon_weight_t"], 0, None), 2)
    return df


def generate_assay_strata(scenario: str, duration_hours: float, rng) -> pd.DataFrame:
    """Periodic 2-4 hour XRF/PGNAA-style batch assay records across 3 piles x 3 layers."""
    piles = {
        "Pile_A_HighGrade": 63.5,
        "Pile_B_MediumGrade": 58.0,
        "Pile_C_DryBuffer": 60.0,
    }
    n_batches = max(1, int(duration_hours / 3))  # ~every 3 hours, mid-point of 2-4h band
    rows = []
    for b in range(n_batches):
        batch_time_h = b * 3
        for pile, base_fe in piles.items():
            for layer in range(1, 4):
                fe_pct = np.round(base_fe + rng.normal(0, 0.8), 2)
                moisture_pct = np.round(rng.uniform(3.0, 6.0), 2)
                if scenario == "monsoon":
                    moisture_pct = np.round(moisture_pct + 12.0, 2)
                rows.append({
                    "scenario": scenario,
                    "batch_hour": batch_time_h,
                    "stockpile": pile,
                    "layer": layer,
                    "fe_pct": fe_pct,
                    "moisture_pct": moisture_pct,
                })
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="OreSync-360 synthetic siding telemetry generator")
    parser.add_argument("--scenario", choices=SCENARIOS, default="baseline")
    parser.add_argument("--duration-hours", type=float, default=6.0,
                         help="Simulated window length in hours (default 6, i.e. past the 5h free-time line)")
    parser.add_argument("--out-dir", default="./sample_output")
    parser.add_argument("--seed", type=int, default=RNG_SEED)
    args = parser.parse_args()

    rng = np.random.default_rng(args.seed)
    os.makedirs(args.out_dir, exist_ok=True)

    telemetry_df = generate_continuous_telemetry(args.scenario, args.duration_hours, rng)
    weighbridge_df = generate_wagon_weighbridge(args.scenario, rng)
    assay_df = generate_assay_strata(args.scenario, args.duration_hours, rng)

    telemetry_path = os.path.join(args.out_dir, f"continuous_telemetry_{args.scenario}.csv")
    weighbridge_path = os.path.join(args.out_dir, f"wagon_weighbridge_{args.scenario}.csv")
    assay_path = os.path.join(args.out_dir, f"assay_strata_{args.scenario}.csv")

    telemetry_df.to_csv(telemetry_path, index=False)
    weighbridge_df.to_csv(weighbridge_path, index=False)
    assay_df.to_csv(assay_path, index=False)

    final_demurrage = telemetry_df["live_demurrage_rs"].iloc[-1]
    total_deadfreight = weighbridge_df["deadfreight_t"].sum()

    print(f"[{args.scenario}] wrote {len(telemetry_df)} telemetry rows -> {telemetry_path}")
    print(f"[{args.scenario}] wrote {len(weighbridge_df)} wagon records -> {weighbridge_path}")
    print(f"[{args.scenario}] wrote {len(assay_df)} assay records -> {assay_path}")
    print(f"[{args.scenario}] final live demurrage at {args.duration_hours}h: Rs.{final_demurrage:,.2f}")
    print(f"[{args.scenario}] total deadfreight across rake: {total_deadfreight:.2f} t")


if __name__ == "__main__":
    main()
