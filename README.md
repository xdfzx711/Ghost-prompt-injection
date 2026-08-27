# Ghost Prompt Injection

This repository contains the research artifacts for studying Ghost Prompt Injection (GPI), Unicode-induced representation differences in tool-integrated LLM agents, and the GhostLens auditing framework. It accompanies the anonymous paper *What Users Approve Is Not What Agents Execute: Breaking Prompt Specification Integrity in Tool-Integrated LLM Agents*.

Ghost Prompt Injection (GPI) exploits Unicode-induced representation differences between rendered text and the underlying machine-processed character sequence. When such differences affect task-relevant content, they can induce specification divergence between the user-authorized task specification and the agent-executable task specification. When that divergence propagates into tool arguments or external actions, it becomes an execution deviation.

Prompt/Specification Integrity (PSI) requires the user-authorized task specification and the agent-executable task specification to remain aligned on security-critical fields, including the goal, target, constraints, and key arguments.

## Artifact Contents

1. **Unicode Transformation Utilities** for controlled construction of insertion, substitution, and order-control transformations.
2. **Controlled-dataset construction code** under `controlled_dataset/`. Instantiated controlled task data is not publicly released.
3. **GhostLens Stage 1** codepoint-level auditing under `ghostlens/`.
4. **GhostLens Stage 2 calibration data** under `calibration_dataset/`, with documentation and a read-only validation script.
5. **In-the-wild collection, parsing, and privacy-cleaning code** for GitHub, Reddit, Twitter/X, GodOfPrompt, HTML, and structured API sources. The collected in-the-wild dataset is not publicly included.

## Unicode Transformation Utilities

| Transformation class | Mechanism | Utility |
| --- | --- | --- |
| Insertion | Tag Characters | `generate_unicode_tag_characters/` |
| Insertion | Zero-Width Characters (ZWC) | `generate_zwc/` |
| Substitution | Homoglyph | `generate_homoglyph/` |
| Order control | BIDI | `generate_bidi/` |

These utilities construct Unicode text for authorized, isolated research. Exact adversarial payload strings used in the controlled execution evaluation are not released due to dual-use concerns.

## GhostLens

GhostLens is a two-stage auditing framework:

- **Stage 1 — Codepoint-Level Auditing:** implemented in `ghostlens/`. The scanner audits the original string supplied to it, records normalization contrasts, classifies Tag Characters, zero-width characters, confusables/homoglyphs, and BIDI controls, and produces candidate reports. Source-specific parsing behavior is documented in `ghostlens/README.md`.
- **Stage 2 — Context-Aware Risk Verification:** trained and evaluated using LLaMA-Factory without source modifications. The calibration training data is public in `calibration_dataset/`.

The trained GhostLens verifier weights are not included in the public repository. The trained verifier weights and the in-the-wild dataset are available through controlled access upon request because of the sensitivity and dual-use risks of real-world artifacts.

Stage 2 triages candidates as `BENIGN` or `MALICIOUS`. Execution-level impact is established separately through human adjudication or sandbox replay.

## Artifact Availability

The availability summary is maintained here; this repository does not use a separate `ARTIFACT.md` file.

| Paper component | Availability | Location |
| --- | --- | --- |
| GhostLens Stage 1 implementation | Public | `ghostlens/` |
| GhostLens Stage 2 calibration data | Public | `calibration_dataset/` |
| GhostLens Stage 2 documentation | Public | `ghostlens/stage2/` |
| Controlled-dataset construction code | Public | `controlled_dataset/` |
| Unicode transformation utilities | Public | `generate_unicode_tag_characters/`, `generate_zwc/`, `generate_homoglyph/`, `generate_bidi/` |
| Data collection / parsing code | Public | `ghostlens/data_collection/`, `ghostlens/data_parsing/` |
| Privacy-cleaning code | Public | `ghostlens/data_cleaning/` |
| Trained verifier weights | Controlled access upon request | Not included |
| In-the-wild dataset | Controlled access upon request | Not included |
| Controlled attack dataset | Not publicly released | Not included |
| Exact actionable malicious payloads | Not publicly released | Not included |

## Quick Start

Install Stage-1 dependencies and build the Unicode lookup files:

```bash
python -m pip install -r ghostlens/requirements.txt
python ghostlens/unicode_analysis/confusables_parser.py
python ghostlens/unicode_analysis/identifier_status_parser.py
```

Validate the public Stage-2 calibration dataset without modifying it:

```bash
python scripts/validate_calibration_dataset.py
```

For the collect → parse → filter/deduplicate → privacy-clean → scan workflow, follow `ghostlens/README.md`. Collector credentials are never committed; copy the relevant `*_config_example.json` file to its non-example name and provide credentials locally.

To generate controlled benign tasks with an explicitly configured LLM endpoint:

```bash
python -m pip install -r requirements.txt
copy .env.example .env
python controlled_dataset/generate_benign_tasks.py
```

On POSIX systems, replace `copy` with `cp`.

## Responsible Research Use

Use these artifacts only in authorized, isolated research environments. Do not deploy transformed instructions against accounts, endpoints, tools, or users without explicit permission. The public repository excludes trained verifier weights, the in-the-wild dataset, instantiated controlled task data, exact controlled malicious payloads, actionable real-world malicious payloads, credentials, and sensitive endpoints.

## License

The original code in this repository is released under the MIT License. See `LICENSE` for details.

Third-party data, software, and other materials remain subject to their respective licenses and terms. See `THIRD_PARTY_NOTICES.md` for details.
