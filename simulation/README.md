# Simulation Engine (Stage 3 build)

SimPy discrete-event model of the physical flow:

```
Stockpile Voxels -> Reclaimer (TPH) -> Conveyor Belt -> RLS Silo -> Chute Gate -> 59-Wagon Rake
```

Consumes telemetry from [`../data_generator/`](../data_generator/) as
its input stream (live during the demo, replayed from
`sample_output/` during development). Feeds projected completion
time and demurrage exposure to [`../optimizer/`](../optimizer/).

Status: not yet started — this file is a placeholder for Stage 3.
