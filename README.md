# EchoGrader: Wuthering Waves Build Card Parser

An automated OCR and analysis engine designed to extract Echo stats, character data, and build metrics directly from official Wuthering Waves Discord bot build cards.

---

## 📌 Overview

`EchoGraderGem` processes build card screenshots, isolates relevant UI bounding boxes, and parses numerical stat distributions into clean, structured JSON-like Python dictionaries for downstream grading algorithms.

---

## 🛠 Project Architecture

The project follows a modular design pattern where each stage of processing is isolated into dedicated modules:

| Module | Description |
| :--- | :--- |
| `pre_process_card.py` | Handles image loading, slicing card columns into individual Echo crops, upscaling, and contrast adjustment. |
| `echo_ocr.py` | Core statistical extraction pipeline. Lazy-loads PaddleOCR, sanitizes OCR token streams, handles multi-line stat labels, and applies game-rule fallbacks. |
| `character_id.py` | Header parsing module. Extracts character names using relative coordinate cropping and dynamically strips level metadata (`LV.90`). |
| `mapper.py` | clean and process the ocr pipeline's output for scoring/data analysis |
| `main.py` | testing playground/debugging center |
| `scorer.py` | math scripts to score the echoes  |
| `echo_grader.py` | takes in a wuwa build card and return a formatted report. In cli phase currently |

---

## ✨ Key Features & OCR Guardrails

* **Lazy-Loaded Engine:** Initializes the PaddleOCR model once in RAM across repeated modular calls to minimize overhead.
* **Stream Sanitization:** Uses regex cleanup to remove OCR artifacts (`+`, `X`, leading punctuation).
* **Game-Rule Fallbacks:** Automatically corrects secondary main stat labels based on hardcoded game mechanics:
  * **4-Cost / 3-Cost Echoes:** Maps secondary value `150` or `100` to flat `ATK`.
  * **1-Cost Echoes:** Maps secondary value `2280` to flat `HP`.
* **Multi-line Label Reconstruction:** Re-stithes split label tokens (e.g., `Resonance Liberation` + `DMG Bonus`) before stream-zipping with numerical values.

---

## 🚀 Quickstart

### WIP