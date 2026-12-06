# Visual Task Factory

A reproducible multimodal reasoning benchmark built by Team 6 for Innodata Hackathon Track 2. Each task pairs a generated visual with a question, a code-computed answer, and an independent check.

The released benchmark contains **8 validated tasks and 16 scored model responses**. Claude Haiku 5.5 and GPT-6 Luna each scored **4/8** on this set. The hackathon target was 10 tasks. The PCB handoff remains supplementary because its generator and independent validation source are missing.

- [Browse the task gallery](review.html) by opening it locally after cloning.
- [Generate a MeasureBench instrument-reading example](docs/measurebench.md).
- [Read the evaluation report](EVALUATION_REPORT.md) and [hand-check notes](HANDCHECK.md).
- [Reproduce the benchmark with Docker](#run-in-docker). Generation and fingerprint verification work without an API key.

## Repository layout

| Path | Contents |
| --- | --- |
| [factory.py](factory.py), [selection.json](selection.json) | Generation entry point and the seeds and question types used for the release |
| [generators/](generators/), [validate/](validate/) | Task generation and independent checks |
| [tasks/final/](tasks/final/) | Released questions, images, and reference answers |
| [eval/](eval/), [results/final/](results/final/) | Evaluation and scoring code alongside the saved results |
| [evidence/](evidence/), [prior_results/](prior_results/) | Reproduction evidence and earlier pilot summaries |
| [member_notes/](member_notes/), [supplementary/](supplementary/) | Contributor handoffs and supplementary material |

## Problem statement

Generate realistic visual reasoning problems with code-computed answers and independently checked images, then measure where multimodal models misread or misreason about those images. The tasks cover manufacturing, fiber networks, EEG education, civil engineering, financial reconciliation, instrument reading, spatial reconstruction, and synthetic brain-network resilience.

## How the pipeline works

`selection.json` fixes each reported pipeline, question type and seed. `factory.py` generates structured data, code-rendered images, and reference answers, then executes the member checks through `validate/`. Invalid tasks are rejected. The shared evaluator in `eval/` sends only the public question, image(s), and response instructions; it never sends the answer or hidden data. Scoring is deterministic, with explicit numeric tolerances and equivalent-transform handling for reconstruction.

| Pipeline | Selected question | Seed |
|---|---|---:|
| SPC | First control-rule signal among six filling heads | 401 |
| Fiber | Trace a port through two MTP trunks | 22 |
| EEG | Locate a sharp wave by phase reversal | 306 |
| Roadway cross sections | Identify the interval with largest cut volume | 20260707 |
| Finance reconciliation | Reconcile dated PO rates and merchandise overcharges | 2400 |
| MeasureBench | Calculate the signed change between two gauges | 6 |
| Visual reconstruction | Match and transform five photo patches | 20261114 |
| Connectome | Count connections critical to the fastest directed route | 1 |

Exactly one task is selected per runnable pipeline. Additional supported question types remain in the source. Tennis is omitted because its generator was not supplied. PCB assets and earlier results are included, but are not represented as a runnable ninth pipeline.

## Reported folders

- Task folder: `tasks/final`
- Results folder: `results/final`

These folders contain eight accepted tasks and sixteen scored responses. Finance's `images` array supplies all six full-resolution pages in order; the primary contact sheet is a review overview. Every evaluation record preserves input image hashes and the exact public prompt.



## Current evaluation results

Actual models: `anthropic/claude-haiku-5.5` and `openai/gpt-6-luna`, through OpenRouter. Both used temperature 0, high reasoning, and a fixed 64,000-token cap. All sixteen replies have status `ok`, finish_reason `stop`, and an empty error field. No response was truncated or selected from competing retries. All accepted tasks remain in the results, including those both models solved.

| Task family | Claude Haiku 5.5 | GPT-6 Luna |
|---|---|---|
| SPC | Incorrect: [5, 82] | Incorrect: [6, 42] |
| Fiber | Incorrect: 3 | Incorrect: 3 |
| EEG | Incorrect: Cz | Incorrect: P3 |
| Cross sections | Correct | Correct |
| Finance | Correct | Correct |
| MeasureBench | Correct | Correct |
| Reconstruction | Incorrect overall; 1/5 complete placements | Incorrect overall; 2/5 complete placements |
| Connectome | Correct | Correct |
| **Total** | **4/8** | **4/8** |

`results/final/responses.csv` and `.jsonl` contain the same standard ten fields. Full provider replies, including available reasoning and usage, are in `results/final/raw/`. Request fingerprints bind each response to the exact images, question, instructions and settings. `run_config.json`, `scoring_details.json`, and `REPORT.md` preserve the configuration and grading evidence. Cached replies for the unchanged first seven tasks were retained when the eighth was added; each unique pair was evaluated once.

The model registry omits temperature from its supported-parameter lists. The requests explicitly include temperature 0, but responses do not attest provider-side enforcement; no claim of verifying that internal behavior is made.

## PCB supplementary material

`supplementary/pcb_defect/` contains the supplied PCB images, board descriptions, and historical results. `supplementary/pcb_defect/current_diagnostic/` contains new complete replies on `pcb_03` using the current fair settings, explicitly unscored. Its supplied reference is U1; the new parsed replies were D3 and C9. These observations do not establish model failure because we cannot independently validate the reference/image without the missing source. See `member_notes/pcb_defect/INTEGRATION_STATUS.md` for the exact missing-file request.

## Pilot results


The supplied historical runs inform the project, but they used earlier task versions and sometimes different model routes/settings. They are preserved under `prior_results/` with their original member notes under `member_notes/`.

- Akhil's SPC v1.1 pilot: Claude 4/20 and GPT 2/20 correct. Fiber v3: Claude 8/16 and GPT 2/16. The brain spike pilot reported Claude 2/8 and GPT 6/8. Cross sections were comparatively easy. These are member-reported historical measurements.
- Finance's prior focused set reported GPT 10/12 and Claude 5/12. Review found an unstated unit-rounding convention that explains several marked misses. The repaired questions now state the policy, so those scores must not be attributed to the revised tasks.
- MeasureBench's saved counterfactual pilot used Claude Sonnet 4.5 and reported 1/9 through each of two routes. It did not evaluate the required final pair of models. The current generator varies the signed change and repairs the cylinder scale; the old scores do not measure this revision.
- Reconstruction's old five-hole pilot reported Claude 0/50 fully correct placements and GPT 19/45 over nine completed instances. Exact transform scoring and fixed answers were flawed. Revised scoring accepts equivalent transforms, and the generator varies labels, positions, and transforms. Prior failures are not clean difficulty evidence for this version.

- Connectome (devtcu) historical pilots reported Haiku 52/57 and Luna 42/57 overall, with 14/18 and 8/18 at level 6. Those pilots predate the delivered devtcu-1.2 validation repairs. Their original settings used a 32,000-token cap and are not the current run.
- PCB supplied historical results report 5/10 for each model at a 64,000-token cap. They remain in the supplementary handoff; without its generator and validators, they are not accepted evidence for a reproducible pipeline.

## How the tasks were made hard and what made the models fail

The current failures are concentrated in chart tracking, crossing cords, waveform localization, and spatial transformations. On SPC, Haiku selected the conspicuous later H5 event, while Luna selected a later H6 event; both missed H1's first eight-point run below the center line. Haiku's fiber explanation misread the very first cord as leading to port 7 instead of 11, and both models ended at port 3 rather than 8. For EEG they localized the event to Cz or P3 rather than the verified T5 reversal.

Both models estimated reconstruction centers accurately, but made candidate or orientation mistakes. Equivalent rotations/reflections are accepted: Haiku correctly restored one complete placement and Luna two, but neither restored all five. Both models solved the revised finance, gauge, roadway and connectome examples. These successes are retained and limit claims about the overall set's difficulty; broader seed variation and further piloting would be needed to show a robust failure rate.

## Key findings

Independent image/data checks matter: format-only validation missed hidden rounding conventions, wrong scale geometry, weak EEG checks, equivalent spatial transforms, and skipped OCR marked as a pass. The merged validators repair these issues before evaluation. Reproduction hashes verify the exact delivered image/data bytes and question/answer values. All eight tasks validate in Docker, and the original seven fingerprints are unchanged by the extension.

## Hand-check notes


The [per-task review notes](HANDCHECK.md) and [offline task gallery](review.html) cover the eight delivered tasks. These are Codex-assisted visual inspections and independent numerical checks, not human team signoff or model scores. Automatic validation results are stored in `tasks/final/validation.json`. Add the remaining two reviews when those tasks arrive and have Team 6 inspect the final set before upload.

| Task ID | Review finding |
|---|---|
| `akhil_heads_401` | H1's eight samples below the center line first signal at sample 29; markers and labels are visible. |
| `akhil_fiber_trace_22` | Both Type C polarity swaps give route 03 -> 11 -> 12 -> 01 -> 02 -> 08; port labels and crossing cords are visible. |
| `akhil_brain_p306_spike` | Opposite deflections in T3-T5 and T5-O1 identify T5; the blink is separate. |
| `akhil_xsec_hard_max_cut_interval_20260707` | Interval 15+75-16+50 has approximately 1,908.062 cubic yards of cut, exceeding the runner-up by 346.078. Review the dense sheet at full resolution. |
| `fin-02400-pri-h-L0` | All six pages inspected. Dated PO rules and rounded unit differences yield $0.36 + $3.92 + $0.87 = $5.15. |
| `measurebench_ext_analog_dial_one_tick_counterfactual_0006` | Visible readings A=3.0 and B=2.4 bar give signed change -0.6 bar. |
| `visual_reconstruction_global_spatial_reconstruction_s20261114` | H1-H5 labels, rulers, and candidates are readable; independent pixel matching verifies the five placements and equivalent-transform scoring. |
| `connectome_critical_count_L6_s1` | A1 -> dlPFC -> BG -> PMv -> SMA takes 15 ms. Removing any of its four edges increases the optimum or disconnects the target; all other edges are noncritical. |

## Reused components

Raw responses from historical pilots are omitted from this public release. Original member documentation, manifests and references are retained in `member_notes/`, with old runs separated in `prior_results/`. The runtime uses Python, NumPy, Matplotlib, Pillow, SciPy, Shapely, NetworkX, Requests, and Playwright/Chromium. Visual-domain references are included in each task and member reference files. The reconstruction photograph is by Warren LeMay under CC BY-SA 4.0; its attribution and license remain beside the source asset and must be preserved. The organizer's format checker is included unchanged in `tools/check_submission.py`.

## Manual interventions

Codex assisted with adapters, validation/scoring repairs, visible rounding and coordinate conventions, dependency normalization, Docker reproduction, and packaging. Fixes live in the source; reference answers were not hand-edited. Seed selections were fixed before the current model run. The repaired tasks were not selected based on current model failures. The PCB handoff was preserved as supplied, with its missing-source limitation made explicit.

## Limitations

- Only eight of the target ten tasks are currently reproducible and accepted. PCB source and one further valid task remain outstanding.
- Eight examples do not establish general accuracy or difficulty. Four were solved by both models; all outcomes are reported.
- Historical pilots concern earlier versions and settings; they are not interchangeable with this evaluation.
- Reconstruction uses one licensed source photograph; broader source diversity is future work.
- Dense cross-section and chart images need native-resolution review. Cross-section and connectome generation can reject seeds that fail readability checks; rejected examples must never be scored as model failures.
- Reproduction is contracted to the pinned Linux Docker environment, not arbitrary host rendering.
- Connectome level-six layout search can take tens of seconds per task. No optional OCR check is falsely counted as passed.
- Human contributor names beyond known handoff handles still need completion. Temperature provider enforcement is not independently attested.

## Team contributions

- Akhil: SPC, fiber, EEG and cross-section bundle, historical pilots and documentation. His handoff credits cross-section source to another teammate; confirm that contributor's name.
- Finance contributor: business-document generator and prior reconciliation pilots.
- MeasureBench contributor: instrument renderers, templates and gauge pilot.
- Reconstruction contributor: photo reconstruction, source attribution and spatial pilots.
- devtcu contributor: synthetic connectome generator, graph reasoning and earlier pilots.
- PCB contributor: supplied board images, specifications and previous model results; runnable source still required.
- Team 6 merge owner, assisted by Codex: integration, validation/scoring repairs, Docker verification, current model evaluation and submission assembly.

The available handoff records identify some contributors by role or handle.

## Run in Docker

From the extracted repository root, only Docker is needed on the host. Build and reproduce the eight reported tasks without any API key:

```bash
docker build -t team6-track2:latest .
docker run --rm -v "${PWD}/out:/app/out" team6-track2:latest --build-reported --verify-reported --out /app/out
docker run --rm -v "${PWD}/out:/app/out" team6-track2:latest --fresh --pipeline fiber --seed 7001 --out /app/out
```

To rebuild, evaluate both required models and score the reported set, put the OpenRouter key in the host environment first. Pass the environment variable by name; never place its value in files or images.

```bash
docker run --rm -e OPENROUTER_API_KEY -v "${PWD}/out:/app/out" team6-track2:latest --build-reported --verify-reported --evaluate --max-tokens 64000 --out /app/out
docker run --rm -e OPENROUTER_API_KEY -v "${PWD}/out:/app/out" team6-track2:latest --fresh --pipeline fiber --seed 7001 --evaluate --max-tokens 64000 --out /app/out
```

Both models are the default. `--model anthropic/claude-haiku-5.5` or `--model openai/gpt-6-luna` chooses one for a diagnostic run. Use `--pipeline` from `spc`, `fiber`, `brain`, `cross_sections`, `finance`, `measurebench`, `reconstruction`, or `connectome`; `--seed` controls generation and `--question-type` selects a supported variant. Keep the same settings across the reported set; if settings change, rerun every task. The cache includes all requested settings and input hashes.

Outputs are in `out/tasks/final`, `out/results/final` and `out/evidence`; fresh examples use `fresh` instead of `final`. Existing submitted results remain under repository `results/final`. For an offline scorer check, run `docker run --rm --entrypoint python -v "${PWD}:/submission" team6-track2:latest /submission/tools/check_scoring.py`.

The PCB diagnostic can be repeated separately, using supplied images rather than a generator:

```bash
docker run --rm -e OPENROUTER_API_KEY --entrypoint python -v "${PWD}/supplementary/pcb_defect:/pcb:ro" -v "${PWD}/out:/app/out" team6-track2:latest -m eval.run_pcb_diagnostic --handoff /pcb --out /app/out/pcb_diagnostic --max-tokens 64000
```

## Extending and checking the package

Obtain the complete PCB source listed in `member_notes/pcb_defect/INTEGRATION_STATUS.md`, then adapt and validate one PCB task. Add one further valid task. Update `selection.json`, generate and review the complete set, freeze its fingerprints, and evaluate all added tasks under the existing 64,000-token settings. Current replies may be reused only if their exact input/settings fingerprints remain unchanged. Changed settings require a full rerun.

Optional Python packaging tools: `python tools/build_review.py` refreshes the gallery; `python tools/package_submission.py --out ../Team6_Track2.zip` creates a clean archive. These utilities need Python, while generation/evaluation need only Docker on the host.

Run the organizer's unchanged checker inside Linux Docker; its native path handling gives false folder errors when run directly on Windows:

```bash
docker run --rm --entrypoint python -v "${PWD}/../Team6_Track2.zip:/input/Team6_Track2.zip:ro" team6-track2:latest tools/check_submission.py /input/Team6_Track2.zip
```

The eight-task count remains an expected warning against the ten-task target. See `evidence/README.md` for actual build, reproduction, scoring and ZIP-format evidence.
