# PCB defect handoff is awaiting source code

Reviewed 2026-11-14. The supplied `PCB-DEFECT.zip` contains ten rendered examples, descriptive board specifications, and prior evaluation results. It is not registered as a runnable pipeline or counted among this draft's reported tasks.

The handoff README explicitly says `vf/blender/pcb_scene.py` and `vf/tasks/pcb_real.py` are missing. No executable generator, validator, or evaluator source is included. Specifications alone do not recreate the renderer, footprint library, routing, scene setup, or validation process. The task records also lack original seeds and a generator revision.

## Request from the contributor

Send the complete runnable source project, including:

- `vf/blender/pcb_scene.py`, `vf/tasks/pcb_real.py`, and all imported local modules.
- The referenced `vf/pcbgen/` footprint, layout, defect, and specification code; `vf/pcb_set.py`; registry/core helpers; and any other actual dependencies.
- Required models, textures, fonts, materials, footprint libraries, licenses, and other rendering assets.
- Python, Blender, BlenderProc and package versions; system packages; and exact setup, generation, and validation commands.
- Original seeds, generator revision, and complete scene/configuration inputs to rebuild the supplied images and answers.
- Independent answer and image/data validation code, including segmentation/projection artifacts where used.
- Evaluation/scoring code and request/input provenance for the existing pilot results, if available. Do not send API keys or `.env` files.

The previous results are internally consistent: 20 records (two models by ten tasks), each complete, and 5/10 correct for each model. Their config states temperature 0, high reasoning, and a 64,000-token cap. This is historical evidence; raw responses do not independently establish the actual request settings or images. These results are not substituted for the merged final evaluation.

The original ZIP remains unchanged. Its supplied files are included under `supplementary/pcb_defect/`; `current_diagnostic/` adds new complete replies on sample pcb_03 under the merged 64,000-token settings, explicitly unscored. Once the source arrives, validate and integrate one selected PCB task before adding it to `selection.json`.
