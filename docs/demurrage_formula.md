# Demurrage Formula Reference

The single source of truth for every rupee figure OreSync-360 displays.
Mirrors `data_generator/generate_telemetry.py`'s
`demurrage_for_elapsed_minutes()` function exactly — the optimizer and
dashboard must compute from this same formula, not a re-derived one.

## Rule (Indian Railways, BOXN-type open wagons, mechanized loading)

- **Free time:** 5 hours (300 minutes) from rake placement.
- **Base rate:** ₹150 per wagon per hour, or part thereof, once free
  time is breached.
- **Escalation slabs**, applied per billable hour counted from the
  moment free time is breached:

  | Billable hour range (past free time) | Rate |
  |---|---|
  | 1–6 | ₹150/wagon/hr (base) |
  | 7–12 | ₹165/wagon/hr (base + 10%) |
  | 13–24 | ₹187.50/wagon/hr (base + 25%) |
  | 25–48 | ₹225/wagon/hr (base + 50%) |
  | 49–72 | ₹300/wagon/hr (2× base) |
  | 73+ | ₹450/wagon/hr (3× base) |

- **Rounding:** any part of an hour counts as a full billable hour.
- **Rake size:** 59 BOXN wagons — total cost = per-wagon rate × 59.

## Worked example (matches the pitch's headline figure)

A rake breaches free time by 48 minutes — rounds up to 1 billable hour,
still within the base-rate slab:

```
1 billable hour × 59 wagons × ₹150/wagon = ₹8,850
```

If the same rake instead breaches by 6 hours 48 minutes (crossing into
the second slab for that final hour):

```
Hours 1–6 (base rate):     6 × 59 × ₹150   = ₹53,100
Hour 7 (base + 10%):       1 × 59 × ₹165   = ₹9,735
Total:                                       ₹62,835
```

## Source

Indian Railways' published demurrage and wharfage rules, as
summarized by Konkan Railway (Government of India PSU):
`https://konkanrailway.com/en/node/5508`

Full calibration source list for all other generated quantities
(TPH, silo capacity, grade bands) is in
[`../data_generator/calibration_sources.md`](../data_generator/calibration_sources.md).
