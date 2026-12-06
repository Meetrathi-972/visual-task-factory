# Evaluation of the current validated task set

1 validated tasks; 2 complete model responses. Every response has status `ok`, finish_reason `stop`, and an empty error field.

Requested settings: temperature `0`, reasoning effort `high`, fixed max_tokens `64000` for both models. The exact prompts, image hashes and settings are in each `raw/` record; the full model registry and input contract are in `run_config.json`.

OpenRouter's registry omits temperature from these models' supported parameters. The requests include temperature 0, but the API responses do not attest whether a provider enforces it.

| Model | Correct | Accuracy |
|---|---:|---:|
| `anthropic/claude-haiku-5.5` | 0/1 | 0.0% |
| `openai/gpt-6-luna` | 1/1 | 100.0% |

## Per-task outcomes

| Task | Reference | anthropic/claude-haiku-5.5 | openai/gpt-6-luna |
|---|---|---|---|
| `akhil_fiber_trace_7001` | 9 | Incorrect; answer 2.0 | Correct; answer 9.0 |

## Scope and audit trail

All reported validated tasks and both models are retained, including correct answers. There is no selection of the best reply from repeated attempts. Cached replies are reused only when the exact question, images, instructions, model and settings match.

`responses.csv` and `responses.jsonl` contain the same scored rows. `scoring_details.json` records placement-level reconstruction checks. `raw/` contains full provider responses, including available reasoning, completion metadata, request fingerprints and usage. `history/` contains superseded publication snapshots, not additional independent experiments.

The PCB handoff and unvalidated diagnostic observations are supplementary material and are excluded from these accuracy totals. This current set is still below the ten-task target.
