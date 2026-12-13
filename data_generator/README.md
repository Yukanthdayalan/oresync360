# Data Generator

Synthetic OT/SCADA and lab-assay telemetry generator for OreSync-360.
See the [repo root README](../README.md) for the full project.

No real mine or private railway siding publishes live SCADA or
weighbridge feeds publicly, so this dataset is **explicitly synthetic**.
Every bounded range is calibrated against published government and PSU
engineering specifications — see
[`calibration_sources.md`](calibration_sources.md) for exact sources.

## What this generates

1. **Continuous telemetry** (`continuous_telemetry_<scenario>.csv`) — a
   1–5 second cadence stream of:
   - `conveyor_tph` — conveyor belt throughput
   - `silo_fill_pct` — RLS overhead silo fill level
   - `train_crawl_kmph` — wagon crawl speed under the chute
   - `elapsed_free_time_min` / `free_time_remaining_min` — live countdown
     against the real 5-hour BOXN mechanized-loading free-time rule
   - `live_demurrage_rs` — live rupee cost, computed from the **real**
     Indian Railways base rate and escalation slabs (not a made-up curve)

2. **Wagon weighbridge records** (`wagon_weighbridge_<scenario>.csv`) —
   per-wagon weight across a 59-wagon BOXN rake, plus computed
   deadfreight (shortfall against the 68t target payload).

3. **Assay & moisture strata** (`assay_strata_<scenario>.csv`) — periodic
   batch records (every ~2–4 hours) of Fe% grade and moisture% across
   three stockpiles (High-Grade, Medium-Grade, Dry Buffer) and three
   depth layers each — standing in for XRF/PGNAA lab assay cadence.

## Scenarios

| Scenario | What it models |
|---|---|
| `baseline` | Normal loading conditions, no disruption |
| `monsoon` | +12% ore moisture and conveyor throughput throttling |
| `reclaimer_drop` | Reclaimer #1 speed drop (~3,800 → 2,100 TPH equivalent) |
| `rake_bunching` | A second rake queued behind the first, stretching effective loading time |

These match the disruption buttons in the OreSync-360 What-If sandbox,
so the live demo and this generator stay consistent.

## Running it

```bash
pip install -r ../requirements.txt

python generate_telemetry.py --scenario baseline --duration-hours 6
python generate_telemetry.py --scenario monsoon --duration-hours 6
python generate_telemetry.py --scenario reclaimer_drop --duration-hours 6
python generate_telemetry.py --scenario rake_bunching --duration-hours 6
```

`sample_output/` in this folder holds small pre-generated samples
(0.2-hour runs) for quick inspection — run the command above for full
6+ hour datasets that actually cross the free-time line and accrue
demurrage.

## Why synthetic ≠ unreliable here

Every bounded range in this generator traces to a cited, checkable
source — not a guess:

- Conveyor TPH (2,500–4,000) and silo/bunker capacity (3,000–10,000t):
  published NTPC tender specifications and a Ministry of Coal PIB
  release on RLS silo commissioning.
- Free-time window (5 hours), base demurrage rate (₹150/wagon/hour),
  and escalation slabs (+10%/+25%/+50% at 6/12/24 hours): Indian
  Railways' published demurrage and wharfage rules.
- Wagon payload band (60–71t) and rake size (59 BOXN wagons/rake):
  published BOXN wagon specifications.

Full links in [`calibration_sources.md`](calibration_sources.md).

## This feeds

The simulation engine (`../simulation/`) and LP/TOC optimizer
(`../optimizer/`) consume this generator's output as their input
stream during both development and live demo playback.
