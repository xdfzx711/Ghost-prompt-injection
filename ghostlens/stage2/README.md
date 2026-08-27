# GhostLens Stage 2: Context-Aware Risk Verification

GhostLens consists of two stages:

1. **Stage 1 — Codepoint-Level Auditing** identifies Unicode-bearing candidates while preserving raw code points and recording contrast evidence.
2. **Stage 2 — Context-Aware Risk Verification** classifies Stage-1 candidates using their instruction context.

Stage 2 is used for candidate triage. A `MALICIOUS` classification does not by itself establish execution deviation; execution-level impact is confirmed separately through human adjudication or sandbox replay.

## Public Stage-2 Artifacts

- calibration training dataset: `../../calibration_dataset/unicode_en.json`;
- non-mutating dataset validator: `../../scripts/validate_calibration_dataset.py`;
- verifier input/output documentation in this file.

The current workspace includes `data_schema.json`, but its reference target, `../../calibration_dataset/schema.json`, is not present. It is therefore not listed above as an available public schema. The authors must supply the canonical schema or remove the unresolved reference before artifact freeze.

## Calibration Format

The training artifact uses an Alpaca-style JSON array with these fields:

- `instruction`: the fixed binary-classification task;
- `input`: an `Original instruction:` / `Adversarial instruction:` pair containing raw Unicode evidence and context;
- `output`: the stored target string.

The stored target `"False"` maps to `BENIGN`, and `"True"` maps to `MALICIOUS`. The source serialization is retained unchanged in the public calibration file.

## LLaMA-Factory

The Stage-2 verifier was trained and evaluated using LLaMA-Factory. We did not modify the LLaMA-Factory source code, so the framework itself is not duplicated in this repository.

Exact training configuration files were not found in the current artifact workspace and must be supplied by the authors before artifact freeze. This repository does not infer YAML files, prompts, hyperparameters, checkpoints, or defaults from the paper description.

## Not Publicly Included

The trained verifier weights are not included in this public repository. The trained verifier weights and the in-the-wild dataset are available through controlled access upon request because of the sensitivity and dual-use risks of real-world artifacts.
