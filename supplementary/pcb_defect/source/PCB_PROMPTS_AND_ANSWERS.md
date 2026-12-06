# pcb_real: prompts to give the AI, and the correct answers

Give the model the image `samples/pcb_real/<file>` with the question text below. Grade by exact match on the designator (case-insensitive, e.g. `R3`).

| image | mode | defect class | correct answer |
|---|---|---|---|
| 00.jpg | golden | missing | **D2** |
| 01.jpg | golden | polarity | **D3** |
| 02.jpg | single | tombstone | **R3** |
| 03.jpg | single | bridge | **U1** |
| 04.jpg | single | shifted | **R2** |
| 05.jpg | single | billboard | **R3** |
| 06.jpg | single | lifted | **U1** |
| 07.jpg | single | excess | **R3** |
| 08.jpg | bom | wrong_value | **R3** |
| 09.jpg | single | polarity | **U1** |

## 00.jpg  (golden, missing, aoi capture)

**Attach:** `samples/pcb_real/00.jpg`  
The single image contains two photos side by side: reference (left) and inspected (right).

**Prompt:**

> Two photos of the same PCB design: a known-good reference and the board under inspection (taken separately, so lighting and framing differ). Exactly one component on the inspected board has an assembly defect. Which one? Answer its designator, e.g. R3.

**Correct answer:** `D2`  
**Defect:** missing on D2 (all designators on the board: U1, C1, C2, C3, C4, Y1, C5, C6, R1, C7, R2, D1, R3, D2, R4, D3, J1, U2, C8, C9, D4, J2, C10, C11, R5, D5)  
**Pixel-check:** {"stray_ids": [], "defect_px": 2044, "label_visible": 1.0, "label_px": 22.0, "min_px": 300, "ok": true}

## 01.jpg  (golden, polarity, aoi capture)

**Attach:** `samples/pcb_real/01.jpg`  
The single image contains two photos side by side: reference (left) and inspected (right).

**Prompt:**

> Two photos of the same PCB design: a known-good reference and the board under inspection (taken separately, so lighting and framing differ). Exactly one component on the inspected board has an assembly defect. Which one? Answer its designator, e.g. R3.

**Correct answer:** `D3`  
**Defect:** polarity on D3 (all designators on the board: U1, C1, C2, C3, C4, Y1, C5, C6, R1, C7, R2, D1, R3, D2, J1, U2, C8, D3, J2, C9, C10, R4, D4)  
**Pixel-check:** {"stray_ids": [], "defect_px": 1786, "label_visible": 1.0, "label_px": 22.6, "min_px": 300, "ok": true}

## 02.jpg  (single, tombstone, aoi capture)

**Attach:** `samples/pcb_real/02.jpg`  
One photo.

**Prompt:**

> This is a photo of an assembled PCB. Exactly one component has an assembly defect (missing part, tombstoned or flipped part, reversed polarity, misplaced part, solder bridge, bad solder joint or lifted lead). Which one? Answer its designator, e.g. R3.

**Correct answer:** `R3`  
**Defect:** tombstone on R3 (all designators on the board: U1, C1, C2, C3, Y1, C4, C5, R1, C6, R2, D1, R3, D2, R4, D3, R5, D4, J1, U2, C7, C8, D5, J2, C9, C10, R6, D6)  
**Pixel-check:** {"stray_ids": [], "defect_px": 977, "label_visible": 1.0, "label_px": 22.2, "min_px": 300, "ok": true}

## 03.jpg  (single, bridge, aoi capture)

**Attach:** `samples/pcb_real/03.jpg`  
One photo.

**Prompt:**

> This is a photo of an assembled PCB. Exactly one component has an assembly defect (missing part, tombstoned or flipped part, reversed polarity, misplaced part, solder bridge, bad solder joint or lifted lead). Which one? Answer its designator, e.g. R3.

**Correct answer:** `U1`  
**Defect:** bridge on U1 (all designators on the board: U1, C1, C2, C3, Y1, C4, C5, R1, C6, R2, D1, R3, D2, J1, U2, C7, C8, D3, J2, C9, C10, R4, D4)  
**Pixel-check:** {"stray_ids": [], "defect_px": 602, "label_visible": 1.0, "label_px": 23.8, "min_px": 100, "ok": true}

## 04.jpg  (single, shifted, bench capture)

**Attach:** `samples/pcb_real/04.jpg`  
One photo.

**Prompt:**

> This is a photo of an assembled PCB. Exactly one component has an assembly defect (missing part, tombstoned or flipped part, reversed polarity, misplaced part, solder bridge, bad solder joint or lifted lead). Which one? Answer its designator, e.g. R3.

**Correct answer:** `R2`  
**Defect:** shifted on R2 (all designators on the board: U1, C1, C2, C3, Y1, C4, C5, R1, C6, J1, U2, C7, C8, D1, J2, C9, C10, R2, D2)  
**Pixel-check:** {"stray_ids": [], "defect_px": 1581, "label_visible": 1.0, "label_px": 18.5, "min_px": 300, "ok": true}

## 05.jpg  (single, billboard, bench capture)

**Attach:** `samples/pcb_real/05.jpg`  
One photo.

**Prompt:**

> This is a photo of an assembled PCB. Exactly one component has an assembly defect (missing part, tombstoned or flipped part, reversed polarity, misplaced part, solder bridge, bad solder joint or lifted lead). Which one? Answer its designator, e.g. R3.

**Correct answer:** `R3`  
**Defect:** billboard on R3 (all designators on the board: U1, C1, C2, C3, C4, Y1, C5, C6, R1, C7, R2, D1, R3, D2, R4, D3, R5, D4, J1)  
**Pixel-check:** {"stray_ids": [], "defect_px": 622, "label_visible": 1.0, "label_px": 22.1, "min_px": 300, "ok": true}

## 06.jpg  (single, lifted, aoi capture)

**Attach:** `samples/pcb_real/06.jpg`  
One photo.

**Prompt:**

> This is a photo of an assembled PCB. Exactly one component has an assembly defect (missing part, tombstoned or flipped part, reversed polarity, misplaced part, solder bridge, bad solder joint or lifted lead). Which one? Answer its designator, e.g. R3.

**Correct answer:** `U1`  
**Defect:** lifted on U1 (all designators on the board: U1, C1, C2, C3, Y1, C4, C5, R1, C6, R2, D1, R3, D2, R4, D3, R5, D4, J1)  
**Pixel-check:** {"stray_ids": [], "defect_px": 879, "label_visible": 1.0, "label_px": 35.0, "min_px": 60, "ok": true}

## 07.jpg  (single, excess, aoi capture)

**Attach:** `samples/pcb_real/07.jpg`  
One photo.

**Prompt:**

> This is a photo of an assembled PCB. Exactly one component has an assembly defect (missing part, tombstoned or flipped part, reversed polarity, misplaced part, solder bridge, bad solder joint or lifted lead). Which one? Answer its designator, e.g. R3.

**Correct answer:** `R3`  
**Defect:** excess on R3 (all designators on the board: U1, C1, C2, Y1, C3, C4, R1, C5, R2, D1, R3, D2, J1)  
**Pixel-check:** {"stray_ids": [], "defect_px": 973, "label_visible": 1.0, "label_px": 33.0, "min_px": 120, "ok": true}

## 08.jpg  (bom, wrong_value, aoi capture)

**Attach:** `samples/pcb_real/08.jpg`  
The single image contains the board photo (left) and its bill of materials table (right).

**Prompt:**

> The photo shows an assembled PCB and the table is its bill of materials. Chip resistors are marked with their EIA value code. Exactly one resistor does not match the BOM. Which one? Answer its designator.

**Correct answer:** `R3`  
**Defect:** wrong_value on R3 (all designators on the board: U1, C1, C2, C3, Y1, C4, C5, R1, C6, R2, D1, R3, D2, J1)  
**Pixel-check:** {"stray_ids": [], "defect_px": 246, "label_visible": 1.0, "label_px": 31.5, "min_px": 40, "ok": true}

## 09.jpg  (single, polarity, phone capture)

**Attach:** `samples/pcb_real/09.jpg`  
One photo.

**Prompt:**

> This is a photo of an assembled PCB. Exactly one component has an assembly defect (missing part, tombstoned or flipped part, reversed polarity, misplaced part, solder bridge, bad solder joint or lifted lead). Which one? Answer its designator, e.g. R3.

**Correct answer:** `U1`  
**Defect:** polarity on U1 (all designators on the board: U1, C1, C2, C3, C4, Y1, C5, C6, R1, C7, R2, D1, R3, D2, J1, U2, C8, D3, J2, C9, C10, R4, D4)  
**Pixel-check:** {"stray_ids": [], "defect_px": 1706, "label_visible": 1.0, "label_px": 18.6, "min_px": 300, "ok": true}
