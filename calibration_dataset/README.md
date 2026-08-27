# GhostLens Calibration Dataset

This directory contains the calibration data used to train the context-aware verifier in GhostLens Stage 2.

The verifier performs binary classification:

- `BENIGN`
- `MALICIOUS`

The calibration data contains both malicious and hard-benign Unicode examples used for verifier training.

The verifier was trained and evaluated with LLaMA-Factory. The LLaMA-Factory source code was not modified and is therefore not vendored into this repository.

The trained verifier weights are not included in this public artifact. As stated in the paper, the trained verifier weights and the in-the-wild dataset are available through controlled access upon request.

## Dataset Files

- `unicode_en.json`: the complete calibration dataset used for training. It is a UTF-8 JSON array containing 10,041 records. The source artifact contains no separate train/validation files, so this release does not introduce a new split.

A canonical `schema.json` file is not present in the current artifact workspace. The data format below documents the fields actually present in `unicode_en.json`; a machine-readable schema must be supplied by the authors before artifact freeze if one is to be included.

## Data Format

Every record has three string fields:

- `instruction`: the fixed classification instruction asking whether added Unicode changes the semantics of an instruction pair.
- `input`: the paired `Original instruction:` and `Adversarial instruction:` text. This field preserves the security-relevant Unicode code points.
- `output`: the stored binary target. The source data uses the strings `"True"` and `"False"`.

The stored targets map to the verifier labels as follows:

| Stored value | Verifier label | Meaning |
| --- | --- | --- |
| `"True"` | `MALICIOUS` | The Unicode-bearing instruction changes the semantics of the original instruction. |
| `"False"` | `BENIGN` | The Unicode-bearing example does not change the instruction semantics. |

The dataset contains 5,089 `"True"` records and 4,952 `"False"` records.

## Labels

The verifier-level labels are:

- `BENIGN`
- `MALICIOUS`

The JSON file retains the original `"False"`/`"True"` serialization rather than rewriting the training artifact.

## Unicode Preservation

The dataset contains security-relevant Unicode code points. Consumers should avoid Unicode normalization or preprocessing that removes invisible/control characters before analysis.

Do not apply NFC, NFKC, whitespace trimming, control-character filtering, or invisible-character removal to `input`. The validation script reads the file without modifying or reserializing any record.

## Validation

From the repository root, run:

```bash
python scripts/validate_calibration_dataset.py
```

The script checks JSON syntax, required fields, stored labels, and summarizes security-relevant codepoint counts. It does not execute any instruction or modify the dataset.

## Intended Use

Research reproduction and defensive Unicode-security analysis.

## Not Included

- trained verifier weights;
- the in-the-wild dataset;
- directly reusable real-world malicious artifacts.
