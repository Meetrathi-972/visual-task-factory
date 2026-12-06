# Evaluation of the current validated task set

Evidence paths below are relative to `results/final/`.

8 validated tasks; 16 complete model responses. Every response has status `ok`, finish_reason `stop`, and an empty error field.

Requested settings: temperature `0`, reasoning effort `high`, fixed max_tokens `64000` for both models. The exact prompts, image hashes and settings are in each `raw/` record; the full model registry and input contract are in `run_config.json`.

OpenRouter's registry omits temperature from these models' supported parameters. The requests include temperature 0, but the API responses do not attest whether a provider enforces it.

| Model | Correct | Accuracy |
|---|---:|---:|
| `anthropic/claude-haiku-5.5` | 4/8 | 50.0% |
| `openai/gpt-6-luna` | 4/8 | 50.0% |

## Per-task outcomes

| Task | Reference | anthropic/claude-haiku-5.5 | openai/gpt-6-luna |
|---|---|---|---|
| `akhil_heads_401` | [1, 29] | Incorrect; answer [5.0, 82.0] | Incorrect; answer [6.0, 42.0] |
| `akhil_fiber_trace_22` | 8 | Incorrect; answer 3.0 | Incorrect; answer 3.0 |
| `akhil_brain_p306_spike` | T5 | Incorrect; answer Cz | Incorrect; answer P3 |
| `akhil_xsec_hard_max_cut_interval_20260707` | 15+75-16+50 | Correct; answer 15+75-16+50 | Correct; answer 15+75-16+50 |
| `fin-02400-pri-h-L0` | 5.15 | Correct; answer 5.15 | Correct; answer 5.15 |
| `measurebench_ext_analog_dial_one_tick_counterfactual_0006` | -0.6 | Correct; answer -0.6 | Correct; answer -0.6 |
| `visual_reconstruction_global_spatial_reconstruction_s20261114` | Five-placement array (see task record) | Incorrect; 1/5 placements fully correct | Incorrect; 2/5 placements fully correct |
| `connectome_critical_count_L6_s1` | 4 | Correct; answer 4.0 | Correct; answer 4.0 |

## Scope and audit trail

All reported validated tasks and both models are retained, including correct answers. There is no selection of the best reply from repeated attempts. Cached replies are reused only when the exact question, images, instructions, model and settings match.

`responses.csv` and `responses.jsonl` contain the same scored rows. `scoring_details.json` records placement-level reconstruction checks. `raw/` contains full provider responses, including available reasoning, completion metadata, request fingerprints and usage. `history/` contains superseded publication snapshots, not additional independent experiments.

The PCB handoff and unvalidated diagnostic observations are supplementary material and are excluded from these accuracy totals. This current set is still below the ten-task target.
