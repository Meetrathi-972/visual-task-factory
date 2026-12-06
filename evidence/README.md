# Current verification evidence

- All eight tasks validate in Linux Docker. `final_build.json` records exact reproduction of every submitted image, data file, question and reference answer (`verified_reported: true`).
- `extension_checks.json`: original seven fingerprints remain unchanged.
- `connectome_integration.json`: independent answer check, repeat generation, fresh seed and five deliberate corruption checks passed.
- `scoring_smoke.json`: all48 offline scoring cases passed.
- `docker_verification.json`: tested image identity, reproduction and fresh generation/evaluation exit statuses.
- `fresh_build.json` and `fresh_fingerprints.json`: independent fiber seed7001 demonstration, with complete replies in `results/fresh`. Excluded from reported eight-task totals.
- Actual reported evaluation:16 complete replies,4/8 correct per model, in `results/final`; temperature0, high reasoning,64000 maximum tokens.
- PCB supplied artifacts and two new unscored diagnostic replies are supplementary because its generator/validation source is missing.
- `draft_format_report.json` records the latest packaged format check. The final ZIP report is also saved beside the archive as `Team6_Track2.check.json`.
- `history/seven_task_draft/` preserves earlier evidence only; it does not describe this updated package.
