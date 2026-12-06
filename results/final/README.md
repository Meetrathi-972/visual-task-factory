# Current eight-task evaluation

This folder contains 16 actual complete responses: both required models on every task in `tasks/final`. Each model scored 4/8. Settings were temperature 0, high reasoning, and a fixed 64,000-token maximum.

- `responses.csv` and `responses.jsonl`: identical standard result rows.
- `REPORT.md`: task-level outcomes and evaluation scope.
- `run_config.json`: exact model IDs, settings, prompt instructions and model registry.
- `raw/`: full provider replies, image hashes, request settings and completion metadata.
- `scoring_details.json`: detailed grading, including spatial placements.
- `history/`: earlier publication snapshots as the set grew; these are not extra independent trials.

PCB diagnostics remain under `supplementary/pcb_defect/current_diagnostic` and are excluded from reported accuracy because independent source validation is unavailable.
