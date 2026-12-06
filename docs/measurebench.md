# MeasureBench instrument reading

MeasureBench renders analog pressure gauges, paired panels, vernier calipers, and graduated cylinders from seeded numeric scenes. The generator computes each answer from the scene. Independent checks verify readings, numeric tolerances, and image consistency.

The published benchmark uses a paired gauge question with a signed change. Both evaluated models answered the selected example correctly.

![Paired analog pressure gauges from the benchmark](../tasks/final/images/measurebench_ext_analog_dial_one_tick_counterfactual_0006.png)

## Generate a fresh example

From the repository root, with the Docker image built as described in the [quick start](../README.md#run-in-docker):

```sh
docker run --rm -v "${PWD}/out:/app/out" team6-track2:latest --fresh --pipeline measurebench --question-type vernier_single_reading --seed 42 --out /app/out
```

Inspect the task record, image, and validation summary under out/tasks/fresh. Generation and validation require no model API credentials. Change the seed to get a different instrument scene.

See the [generator](../generators/measurebench_ext/), [validation code](../validate/measurebench_ext/), and [original member handoff](../member_notes/measurebench_ext/) for implementation and attribution.
