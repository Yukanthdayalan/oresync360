# Calibration Sources

Every bounded range used in `generate_telemetry.py` is anchored to a
published government or PSU source rather than an invented number.
This document lists exactly what each source supports.

## 1. Free-time, demurrage base rate, and escalation slabs

- **Source:** Konkan Railway (Government of India PSU, zonal railway
  under the Ministry of Railways) — public summary of Indian Railways'
  demurrage and wharfage rules.
  `https://konkanrailway.com/en/node/5508`
- **What it supports:** 5-hour mechanized loading free-time window for
  BOXN-type open wagons; base demurrage rate of ₹150 per wagon per hour
  (or part thereof) beyond free time; escalation slabs of +10% (6–12h),
  +25% (12–24h), +50% (24–48h), 2× (48–72h), 3× (beyond 72h).

## 2. Conveyor throughput and silo/bunker capacity

- **Source:** NTPC (Maharatna Central Public Sector Undertaking,
  Ministry of Power) coal handling plant tender specifications —
  Pakri Barwadih and North Karanpura projects.
- **What it supports:** Conveyor throughput ratings of 2,500 TPH and
  4,000 TPH; a 10,000-tonne RCC semi-above-ground bunker; RLS units
  rated at 4,000 TPH. A second tender shows a 2,000–2,950 TPH range,
  confirming the 2,500–4,000 TPH band used here sits within real
  published specifications.
- **Source:** Ministry of Coal, Press Information Bureau release
  (February 2025) on SECL's Dipka Megaproject silo commissioning.
- **What it supports:** Confirms RLS/silo infrastructure of this exact
  class is live and actively expanding in Indian coal operations today
  (capacity raised to 40 MTPA from a legacy 15 MTPA system).

## 3. Rake composition and wagon payload

- **Source:** Published BOXN open wagon specifications (Indian
  Railways rolling stock data).
- **What it supports:** 59 wagons per BOXN rake; ~66–68 tonnes payload
  per wagon (~3,950 tonnes per rake); used here as the 60–71t band for
  realistic per-wagon weighbridge variance and deadfreight calculation.

## 4. Grade and moisture assay structure

- **Source:** Mineral Conservation and Development Rules, 2017
  (Ministry of Mines, via the Indian Bureau of Mines), current to
  January 2026.
  `https://ibm.gov.in/writereaddata/files/1770927972698e376449ea2MCDR_2017_updated_up_to_31January2026.pdf`
- **What it supports:** The statutory basis for grade-wise ROM ore
  dispatch reporting (Fe% bands), which the assay_strata generator's
  per-pile, per-layer Fe% values are structured to mirror.

## What is NOT independently sourced

The specific per-tick random noise, the exact pile names/count (3
piles × 3 layers), and the disruption-scenario magnitudes
(+12% moisture, TPH drop ratios) are illustrative modeling choices
within the sourced bounds above — they are not themselves drawn from
a published dataset, since no real mine publishes minute-by-minute
telemetry publicly. This is stated plainly here rather than implied
otherwise.
