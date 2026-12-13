# OreSync-360

Closed-loop, spatial and discrete-event Process Digital Twin for Mine
Stockyard Management and Bulk Rail-Road Evacuation Sidings — built for
the NLDSL DigiTwin Grand Challenge (Mining & Mineral Sectors track).

OreSync-360 bridges the gap between pithead mineral stockpiles and
Indian Railways freight rakes by predicting free-time breaches,
silo starvation, and off-spec blends up to 24 hours ahead, then
prescribing deterministic, auditable corrective actions — every rupee
figure traceable to a published Indian Railways tariff rule, not an
LLM guess.

## Repository layout

| Folder | Status | What it holds |
|---|---|---|
| [`data_generator/`](data_generator/) | **Working** | Synthetic OT/SCADA telemetry, weighbridge, and assay-strata generator, calibrated to published NTPC/Coal India/IR specs |
| `simulation/` | In progress | SimPy discrete-event engine modeling conveyor flow, silo surge, and 59-wagon rake loading |
| `optimizer/` | In progress | PuLP/CBC Linear Program + Theory-of-Constraints bottleneck solver for multi-pile blending and road-gate diversion |
| `backend/` | Planned | FastAPI + WebSocket server streaming simulation state and solver output |
| `frontend/` | Planned | React + Canvas/SVG 2.5D stockyard and siding command-center dashboard |
| `docs/` | In progress | Formula references and architecture notes |

## Why synthetic data, cited calibration

No real mine or private siding publishes live SCADA or weighbridge
feeds publicly, so the telemetry layer is explicitly synthetic — but
every bounded range it uses traces to a published government or PSU
source rather than an invented number. See
[`data_generator/calibration_sources.md`](data_generator/calibration_sources.md)
for the full source list (Indian Railways tariff rules, NTPC tender
specifications, Ministry of Coal releases, MCDR 2017 grade-reporting
rules).

## Quick start

```bash
git clone https://github.com/Yukanthdayalan/oresync360.git
cd oresync360
pip install -r requirements.txt

# Generate a 6-hour synthetic telemetry run for any disruption scenario
cd data_generator
python generate_telemetry.py --scenario monsoon --duration-hours 6
```

See each subfolder's own README as it's built out during Stage 3.

## Core references

- Indian Railways free-time & demurrage rules:
  `https://konkanrailway.com/en/node/5508`
- ULIP (Unified Logistics Interface Platform):
  `https://www.goulip.in/`
- Mineral Conservation and Development Rules, 2017:
  `https://ibm.gov.in/writereaddata/files/1770927972698e376449ea2MCDR_2017_updated_up_to_31January2026.pdf`

## License

MIT — see [LICENSE](LICENSE).
