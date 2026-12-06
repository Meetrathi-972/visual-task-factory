# pcb_defect v2: photoreal PCBs with one real assembly defect

## What exists now

`vf/tasks/realworld2d.py::pcb_defect` draws a flat cartoon board in Pillow: green rectangle, 6-24 coloured
boxes (R/C/U/D), two grey pads each, text labels. The two boards (Reference / Inspected) sit side by side and
differ in one component: `missing`, `rotated`, `shifted` (6 px) or `bridge` (a grey bar under a U). The answer
is the designator (`atype="choice"`). Knob `d` = component count (6 -> 24) + defect type.

Problems with it as a benchmark:
- It is not a PCB. No copper, vias, solder mask, silkscreen, solder fillets, real packages, or lighting.
- The two boards are pixel-identical apart from the defect, so `abs(ref - insp)` gives the answer. That breaks
  the "no surface shortcuts" rule. A model that can't recognise a solder bridge can still score full marks.
- The defect classes aren't the ones real AOI looks for (tombstoning, polarity, wrong value, bridges,
  insufficient solder, lifted leads).

## Goal

A task where every image looks like a real photo of a real assembled board (AOI camera or bench macro shot),
with exactly one defect taken from IPC-A-610, and an answer that is still **computed from the scene spec** and
**checked from the pixels**. Same pattern as `cable_match` / tennis: Python builds a JSON spec, then
`blenderproc run vf/blender/pcb_scene.py spec.json` renders RGB plus segmentation, and the task composes and
verifies.

No diffusion or img2img "realism pass". It would change pixels the answer depends on, and the answer could no
longer be guaranteed.

---

## Architecture

```
vf/pcbgen/                    pure Python, no Blender, unit-testable
  footprints.py               package library in mm (0402/0603/0805/1206 chip, SOD-123, SOT-23, SOT-223,
                              SOIC-8/14, TSSOP-16/20, QFP-32/44/64, QFN-16/32, electrolytic SMD cap,
                              tantalum, HC-49 crystal, 2.54 mm pin header (THT), USB-C/micro-USB, LED 0805,
                              tactile switch). Pads, courtyard, body box, height, pin-1 / polarity feature.
  layout.py                   board outline + placement + netlist + routing + pours + silkscreen
  defects.py                  defect catalogue: each defect edits the spec and returns its region (mm)
  spec.py                     board spec -> render spec (camera, lights, materials, randomisation)
vf/blender/pcb_scene.py       BlenderProc renderer (same I/O style as cables_scene.py / tennis_scene.py)
vf/tasks/pcb_real.py          @task("pcb_real", ...) + checks; registered in vf/tasks/__init__.py
vf/pcb_set.py                 builds a packaged set -> tasks_pcb/ (tasks.jsonl, metadata.jsonl, images/)
```

Keep the old `pcb_defect` as the "abstract twin" and set `twin="pcb_defect (2D schematic)"` on the new task.
That lets you compare realism failures against perception failures, as the README describes.

### 1. Layout generator (`layout.py`): what makes the board look real rather than random

All units are mm. A real board is mostly structure, so the layout is generated as a small circuit, not as boxes
scattered at random.

1. **Board**: 40x30 to 100x70 mm, rounded corners (r = 0-3 mm), 2-4 mounting holes (M3, 3.2 mm, plated or
   not), 2-3 fiducials (1 mm copper dot with a 2 mm mask opening), optional edge connector or USB at one edge.
2. **Functional blocks**, each placed as a cluster:
   - MCU block: QFP/QFN with 1 decoupling cap (0402/0603) per power-pin pair placed within 2 mm of the pins,
     a crystal plus 2 load caps, a reset resistor/cap, a header.
   - Power block: SOT-223 LDO + input/output electrolytic or tantalum + 0805 caps, a diode, an LED +
     resistor.
   - Analog/IO block: SOIC op-amp/driver + resistor network + caps.
   - Choose 1-4 blocks from `d` and pack them on a 0.5 mm grid with courtyard clearance >= 0.25 mm.
   - Most passives sit in a row with the same orientation, as pick-and-place output does. That regularity is
     what makes a single rotated part detectable.
3. **Netlist**: built from the blocks (VCC/GND/signal nets). The netlist only drives routing, but it makes the
   traces go somewhere plausible.
4. **Routing**: A* on a 0.1 mm grid, with 0/45/90 degree segments only, 0.2-0.3 mm signal traces and
   0.5-1.0 mm power traces. Use 2 layers: top is visible, bottom shows only as vias. Add vias (0.3 mm drill,
   0.6 mm ring) where a route changes layer. If a net fails to route, drop it. Never let traces overlap.
5. **Ground pour** on the top layer: polygon fill with 0.3 mm clearance, thermal-relief spokes on GND pads,
   stitching vias. This single feature does most to make the board read as real.
6. **Silkscreen**: designator text (0.8-1.0 mm tall, sans-serif "KiCad-like" stroke font) next to each part,
   component outlines, pin-1 dot / polarity "+" / diode bar, board name and revision, a date code, a small
   logo made of shapes (no real brand logos).
7. **Part markings**: chip resistors get a 3- or 4-digit EIA code (e.g. "103", "4701", "01C" EIA-96)
   matching their value. Ceramic caps are unmarked tan/brown. ICs get a laser-etched part number made up as
   letters+digits, never a real manufacturer's logo. Electrolytics get a black stripe on the minus side.

Output: a `board` dict (outline, components with ref/package/value/pos/rot/side, pads, traces, vias, pour
polygons, silk strokes) that is fully JSON-serialisable.

### 2. Renderer (`vf/blender/pcb_scene.py`): photoreal materials and capture

Use procedural geometry plus image textures that the script rasterises from the board dict (Pillow at
40-60 px/mm). The same pattern KiCad -> Blender exporters use: textures for mask/silk/copper, meshes for parts.

- **Substrate**: FR4 slab 1.6 mm. Visible edge shows fibreglass (pale yellow-green, a noise texture).
- **Layer stack as textures on the top face** (one Principled BSDF with mixed layers):
  - copper mask: traces, pour, pads (rasterised)
  - solder mask: semi-translucent coloured coat (green 70% / blue / black / red / white, weighted). Copper
    under the mask must show through slightly lighter and **raised**, so drive a height/bump map from the
    copper mask (~35 um). This is the key realism cue.
  - mask openings: pads and fiducials are exposed. Finish is HASL (silver, slightly lumpy), ENIG (gold,
    smooth) or OSP, chosen at random.
  - silkscreen: white/yellow ink with a slight bump and a small print offset (0-0.1 mm) relative to copper.
- **Vias**: dark hole with a ring (tented or untented at random).
- **Component meshes** (built in-script from the footprint dims):
  - chip R/C: box with metallised end caps; resistor black top with the code texture; cap tan/brown.
  - SOT/SOIC/QFP: black epoxy box with draft angle, gull-wing leads (bent sweeps), pin-1 dimple, etched text
    as a roughness/colour map.
  - QFN: flat body, no leads, side fillets.
  - electrolytic: aluminium can with a vent cross-score and a plastic base; through-hole header: black
    plastic + gold pins.
- **Solder fillets**: a meniscus mesh per joint (bezier profile from the pad edge up to the termination,
    concave), metallic 1.0, roughness 0.15-0.35, with a fine noise normal. Fillets need high specular
    contrast; that is what makes AOI images look like AOI images.
- **Flux residue** (optional, at random): faint amber translucent halo around joints.
- **Wear**: dust specks, a fingerprint smudge (roughness map) on 30% of boards, light scratches on the mask.
- **Capture modes** (pick per sample):
  - `aoi`: orthographic or long-focal top-down camera, ring light or coaxial light, high detail, flat
    background. Real AOI look.
  - `bench`: 50-100 mm macro lens, 20-45 degree tilt, shallow depth of field (f/5.6-f/11 so the defect
    stays sharp: assert it lies within the DOF), softbox + desk-lamp area lights, board on an ESD mat or
    desk texture, sometimes partly held in a PCB vice.
  - `phone`: wide lens, overhead fluorescent/HDRI, slight motion blur, JPEG 75-90, sensor noise.
- **Outputs** (same convention as the existing scripts):
  - `<out>_rgb.npy`
  - `<out>_seg.npy`: pixel value = component index + 1, plus reserved ids for the defect geometry (bridge
    blob, solder ball, lifted lead)
  - `<out>_proj.json`: projected pixel positions of every component centre, every designator text box, and
    the defect anchor points
- Samples: 128-256 + OIDN denoise. Resolution 2048x1536 (AOI) / 2400x1600 (bench).
- Cache key = SHA1(spec + script hash), as in `tennis.py::_render`.

### 3. Defect catalogue (`defects.py`)

Each defect is a pure function `apply(board, rng) -> (board', target_ref, region_mm, meta)`. It only edits
the spec, so the answer stays computed.

| Defect | Spec edit | Eligible parts | Visual cue |
|---|---|---|---|
| missing | drop the body; keep bare solder-coated pads | any | bare pads |
| polarity / rotated 180 | rot += 180 | diode, LED, electrolytic, tantalum, SOT-23, SOIC/QFP (pin-1) | marking vs silkscreen |
| tombstone | rotate the body about one end by 60-90 degrees; one fillet only | 0402-0805 chips | part standing up |
| billboard | rotate about the long axis by 90 degrees | chip R/C | part on its side |
| shifted / skewed | offset 30-60% of pad width, or yaw 8-20 degrees | chips, SOT, SOIC | termination off the pad |
| solder bridge | blob mesh joining 2 adjacent leads | SOIC, TSSOP, QFP (pitch <= 1.27 mm) | silver web between pins |
| insufficient / open | fillet height 0-10%; dark gap under the termination | any SMD | missing meniscus |
| excess solder | ball-shaped convex fillet | any | bulging joint |
| lifted lead | one gull-wing lead raised 0.2-0.4 mm, no fillet | SOIC/QFP | one pin out of line |
| solder ball | 0.2-0.4 mm sphere near a part | near chips | stray ball |
| wrong value | marking text changed ("103" -> "102" / "473") | marked resistors | fine-grained text |
| wrong part | different package with the same footprint (e.g. SOT-23 3-pin vs a different etched code) | SOT/SOIC | part code |

Bare-board defects (open trace, short, mouse bite, spur, spurious copper, missing hole, as in DeepPCB /
the PKU PCB dataset) can be a separate `pcb_bare` task later, because they need an unassembled board.

### 4. The task (`vf/tasks/pcb_real.py`)

```python
@task("pcb_real", application="Electronics manufacturing: AOI of assembled PCBs (IPC-A-610 defects)",
      capability="fine-grained comparison + domain knowledge", knob="see below",
      twin="pcb_defect (2D schematic)", group="real3d")
def pcb_real(rng, d, mode=None, defect=None, n_parts=None, capture=None): ...
```

Three question modes, picked by `d` or forced by an argument:

1. **golden** (easiest): a reference photo and an inspected photo. **Different lighting/exposure/small pose
   jitter and noise between them** so pixel differencing doesn't solve it. Q: "Exactly one component on the
   inspected board is defective. Which one? Answer its designator."
2. **single** (harder, closest to real AOI): one photo only. The defect must be detectable from the board
   itself: polarity vs silkscreen marking, tombstone, bridge, missing (bare pads with a silkscreen outline),
   lifted lead, solder ball. `wrong value` is excluded because it needs a BOM. Q: "This board has exactly
   one assembly defect. Which designator?"
3. **bom** (fine-grained): a single photo plus a short BOM table rendered beside it (ref, value, package).
   Allows `wrong value` / `wrong part`. Q: "Which component does not match the BOM?"

Optional second answer field (keep the main answer a designator): the defect class, as a
`multiple_choice` question in a sibling task variant.

**Difficulty knob `d`**: n_parts 10 -> 80; capture `aoi` -> `bench` -> `phone`; defect from the
coarse set (missing, tombstone, polarity on a large part) to the fine set (bridge on 0.5 mm pitch,
insufficient solder, lifted lead, wrong value code); defect area in pixels from large to small (but above the
human floor below). Store every sub-knob in the spec (as `cable_match` does) so each is overridable.

### 5. Human-solvability rules (Reject in code)

- Target defect region: >= 400 visible pixels (bridge >= 120 px, and >= 6 px wide at its narrowest).
  Measured from `_seg.npy`, not estimated.
- Target designator text: visible (projected box not occluded per seg), cap height >= 10 px.
- No part taller than the target occludes > 20% of the target's body from the camera.
- Defect lies inside the depth of field (circle of confusion at its depth < 1.5 px).
- No specular blow-out on the target: the 99th percentile of luminance in the region is < 250.
- Exactly one defect: run every defect detector rule over the non-target parts in the spec and assert none
  fires (e.g. no accidental shifted part from placement noise).
- Polarity defects only on parts whose marking is visible and whose silkscreen polarity mark is visible.
- In `single` mode, reject any defect class that needs outside info.

### 6. Independent checks (`check()`, in the same spirit as `vf/verify.py`)

Things that must be true from the **pixels/renders**, without reading the generator's answer:

1. **Seg check**: the defect pixels (reserved seg ids, or for missing parts: pad pixels with no body id over
   them) lie inside the target's projected footprint. Count >= the floor above.
2. **Diff check (golden mode)**: render the inspected scene **under the reference lighting** as a hidden
   check image (not shown to the model). `|ref - that|` thresholded gives connected components, and the
   largest one must overlap only the target's footprint. This proves the scene edit touched one part only.
3. **Geometry check**: re-derive the defect from the rendered/projected data, e.g. tombstone = the
   projected height of the target body is > 2x its spec height; polarity = the projected pin-1 point is on
   the opposite side from the silkscreen dot; bridge = seg blob connects two lead ids.
4. **OCR sanity (optional)**: crop each designator by `_proj.json`, run Tesseract, and require that >= 90%
   of designators read correctly on AOI captures. That confirms the text is legible to a person.

Store `checks = {ok, answer_match, defect_px, designator_px, ...}` in each `metadata.jsonl` row, as for
tennis.

### 7. Validation of realism (do this, it's the point)

- Build a 30-image contact sheet (`_sheet.png`) mixing AOI/bench/phone captures. Review by eye: does it pass
  for a photo at thumbnail size and at 100% crop?
- Side-by-side with real reference images: download 10 real board photos from open sources (DeepPCB /
  PKU PCB dataset / HRIPCB for bare boards; open-hardware product shots on Wikimedia Commons with a CC
  licence for assembled boards) into `refs/` (never committed if the licence disallows it). Compare colour
  histograms and edge density of mask/copper regions, and tune.
- Optional quantitative check: FID / KID between 500 renders and a real set (torch-fidelity). Report it,
  but don't block on it.

---

## Phased prompts for the coding model

### Prompt 1: generator and renderer, no defects

> In `visionforge/`, create `vf/pcbgen/` (footprints.py, layout.py, spec.py) and `vf/blender/pcb_scene.py`
> following `PCB_REAL_PLAN.md` sections 1-2. Match the I/O conventions of `vf/blender/cables_scene.py` and
> the cache in `vf/tasks/tennis.py::_render` (SHA1 of spec + script). Render 6 defect-free boards (2 per
> capture mode) to `preview/pcb_*.png`, plus a 100% crop around the MCU. Iterate on materials until the
> ground pour with raised traces under the mask, the HASL/ENIG pads, the solder fillets and the silkscreen
> look photographic. Add pytest unit tests for layout: no overlapping courtyards, no trace-trace or
> trace-pad shorts across nets, every designator unique, every placed part inside the board. Don't call any
> model API.

### Prompt 2: defects and the task

> Add `vf/pcbgen/defects.py` (section 3) and `vf/tasks/pcb_real.py` (sections 4-6). Register it in
> `vf/tasks/__init__.py`. Implement the Reject rules and `check()` exactly as specified. For each defect
> class, render one AOI and one bench example to `preview/pcb_defect_<class>.png` with a red box drawn on a
> *separate* debug copy. Run `python -m vf.samples --n 12 --tasks pcb_real` and make sure every item passes
> `checks.ok` and `checks.answer_match`. Fix the generator, not the check.

### Prompt 3: packaged set

> Add `vf/pcb_set.py` that builds `tasks_pcb/` with `tasks.jsonl` in the hackathon schema used by the tennis
> sets (task_id, image or list of images, question, answer, answer_type="label", options), `metadata.jsonl`
> (seed, generator_version, full spec, knobs, checks), and `images/`. Default 10 tasks: 3 golden, 4 single,
> 3 bom; spread over capture modes and at least 7 distinct defect classes; d spread 0.3 -> 1.0. Add the set
> to `vf/verify.py` so it re-runs `check()`.

### Prompt 4: realism review

> Make the contact sheet and the real-vs-synthetic comparison from section 7. List the top 5 visual
> differences you can see, fix the ones that are renderer-side, and re-render. Report before/after crops.

---

## Requirements and notes

- Python 3.11, numpy, Pillow, scipy, BlenderProc 2.8 (Blender 4.2: already used by cable_match and tennis).
  Optional: pytesseract (OCR check), torch-fidelity (FID).
- GPU strongly recommended: budget ~30-60 s per 2048 px frame at 128 samples; the golden mode needs 3
  renders (ref, inspected, hidden check).
- Optional later route for real board layouts: open-hardware KiCad projects -> pcb2blender `.pcb3d`
  export -> import into the same scene, then apply defects to the imported objects. It needs KiCad installed
  plus the pcb2blender importer, and a Blender-version check. Keep it as Phase 5 only; the procedural
  generator is what gives unlimited, controllable, checkable boards.
- Licensing: the generator builds every mesh itself. If any KiCad 3D models are ever used, they are
  CC-BY-SA 4.0 with the KiCad libraries exception; keep their LICENSE file with any redistributed models.
  No real brand logos or manufacturer markings on parts.
