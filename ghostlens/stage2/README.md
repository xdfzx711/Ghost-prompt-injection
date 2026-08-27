# GhostLens Stage 2: Context-Aware Risk Verification

## Overview

GhostLens Stage 2 performs contextual verification of Unicode-bearing candidates produced by Stage 1.

The verifier performs binary classification:

- `BENIGN`
- `MALICIOUS`

Verifier outputs are used for candidate triage only. Execution-level impact is established separately through human adjudication and sandbox replay.

## Training and Inference

The Stage-2 verifiers were trained and evaluated using LLaMA-Factory. The study did not modify the LLaMA-Factory source code, so the framework itself is not duplicated in this repository.

## Public Calibration Data

The calibration dataset used for verifier training is available at:

```text
../../calibration_dataset/unicode_en.json
```

The dataset is documented in:

```text
../../calibration_dataset/README.md
```

The validation utility is:

```text
../../scripts/validate_calibration_dataset.py
```

## Calibration Serialization

The released training artifact uses an Alpaca-style JSON serialization with three fields:

- `instruction`
- `input`
- `output`

The stored output values map to verifier labels as follows:

| Stored value | Verifier label |
| --- | --- |
| `"False"` | `BENIGN` |
| `"True"` | `MALICIOUS` |

The released file reflects the serialization supplied to LLaMA-Factory for verifier training. GhostLens Stage 1 constructs Unicode evidence and contextual candidate information before contextual verification.

## Controlled-Access Artifacts

The trained verifier weights and the in-the-wild dataset are not included in this public repository. As stated in the paper, they are available through controlled access upon request because of sensitivity and dual-use considerations.
