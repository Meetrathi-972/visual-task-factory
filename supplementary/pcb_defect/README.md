# PCB defect: photoreal assembled boards, one assembly defect

Boards rendered in 3D by code (BlenderProc) from a saved board spec: real footprints, copper, solder mask, silkscreen,
lighting. One defect is planted per board; the answer is the designator stored in the spec, never read off the image.
No AI image models.

Question: "Exactly one component has an assembly defect. Which one? Answer its designator, e.g. R3."
Some tasks add a golden reference photo (left) or the bill of materials (right).

## Results (OpenRouter, temperature 0, reasoning effort high, max_tokens 64000, all 20 replies finish_reason = stop)

| Board | Defect | Answer | Claude Haiku 5.5 | GPT-6 Luna |
|---|---|---|---|---|
| 00 | missing (golden ref) | D2 | right | right |
| 01 | polarity (golden ref) | D3 | C8 | D4 |
| 02 | tombstone | R3 | right | right |
| 03 | solder bridge | U1 | R4 | C1 |
| 04 | shifted | R2 | right | right |
| 05 | billboard (part on its side) | R3 | R1 | U1 |
| 06 | lifted lead | U1 | C3 | C6 |
| 07 | excess solder | R3 | right | right |
| 08 | wrong value vs BOM | R3 | right | right |
| 09 | polarity (phone capture) | U1 | D4 | C9 |
| **Right** | | | **5/10** | **5/10** |

Both models find the large defects (missing, tombstone, shifted) and both miss the same 5 small ones
(solder bridge, lifted lead, polarity marks, billboard). Those 5 (01, 03, 05, 06, 09) are the hard subset.

## Files

| Path | What |
|---|---|
| `tasks/tasks.jsonl` | 10 tasks in the Track 2 format (answer_type label) |
| `tasks/images/` | the 10 renders |
| `source/items.jsonl` | full board spec per image: every component, defect parameters, pixel checks |
| `source/PCB_REAL_PLAN.md`, `PCB_PROMPTS_AND_ANSWERS.md` | the teammate's design plan and answer key |
| `results/responses.csv` | both models, all 10 columns |
| `results/raw/` | raw replies |

## Open items

- The BlenderProc generator code (`vf/blender/pcb_scene.py`, `vf/tasks/pcb_real.py`) is not in this package, so
  the renders can't yet be rebuilt from a seed here. Add it before using PCB in the scored set.
- Our eval code originally labelled every image as PNG, so Claude rejected these JPEGs (HTTP 400). Fixed in
  `eval/client.py` (mime type by extension) and the whole set re-run; the table above is from the re-run.
