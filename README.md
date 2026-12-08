# Ghost Prompt Injection

English | [简体中文](README.zh-CN.md)

This repository contains the research artifacts accompanying *What Users Approve Is Not What Agents Execute: Breaking Prompt Specification Integrity in Tool-Integrated LLM Agents*, USENIX Security '27 paper #896.

Ghost Prompt Injection (GPI) exploits Unicode-induced differences between rendered text and the underlying machine-processed character sequence. These differences can alter the task specification interpreted by an agent and propagate into tool arguments or external actions. Prompt/Specification Integrity (PSI) requires alignment between the user-authorized and agent-executable specifications on security-critical fields, including goals, targets, constraints, and key arguments.

GhostLens audits these differences in two stages. Stage 1 extracts Unicode evidence and produces candidates. Stage 2 uses surrounding context to classify candidates as `BENIGN` or `MALICIOUS`. Execution-level impact is established through human adjudication and sandbox replay.

## Repository and Version

This artifact package contains the code, public calibration data, and documentation listed below. GitHub serves as the maintained code repository. The original anonymous link identifies the submission snapshot for comparison.

| Resource | Reference |
| --- | --- |
| Maintained repository | [GitHub](https://github.com/xdfzx711/Ghost-prompt-injection) |
| Original anonymous artifact | [Anonymous repository](https://anonymous.4open.science/r/Ghost-prompt-injection-3636/) |
| Original submission version | `dd406a9dc0999e61959d9eb72a53950357fd2052` |

This release is based on the original submission version and includes Stage 1 fixes, English message translations, updated documentation, and regression tests. The public calibration data are unchanged from the submission snapshot.

## Materials Included in This Repository

The following materials are included in this package. Section references refer to the submitted paper. Access arrangements for materials distributed separately are described below.

| Material | Contents and location | Paper reference |
| --- | --- | --- |
| GhostLens Stage 1 | Codepoint extraction, identifier-status and confusable detection, Unicode-type classification, candidate-report generation, bundled Unicode 16.0.0 data, lookup-generation scripts, and documentation in [ghostlens/](ghostlens/) | §6, §7.4, Appendix C |
| Stage 2 calibration data and documentation | 10,041 final calibration records produced by Unicode insertion and transformation of the 9,900 base tasks described in the paper. Includes format and label documentation in [calibration_dataset/](calibration_dataset/), a [validation script](scripts/validate_calibration_dataset.py), and [Stage 2 documentation](ghostlens/stage2/README.md) | §6.2.2, §7.2.2, §7.4, Appendix C.5–C.6 |
| Collection and parsing code | Source-specific collection and parsing for GitHub, Reddit, Twitter/X, GodOfPrompt, HTML, and structured API sources in [data_collection/](ghostlens/data_collection/) and [data_parsing/](ghostlens/data_parsing/) | §7.2 |
| Privacy-cleaning code | Metadata cleaning with preservation of security-relevant content strings in [data_cleaning/](ghostlens/data_cleaning/) | §7.2, Ethical Considerations |
| Controlled-dataset construction code | Task-generation code and configuration instructions in [controlled_dataset/](controlled_dataset/) | §5, §7.2, Appendix B |
| Unicode transformation utilities | Tag insertion in [generate_unicode_tag_characters/](generate_unicode_tag_characters/), zero-width insertion in [generate_zwc/](generate_zwc/), homoglyph substitution in [generate_homoglyph/](generate_homoglyph/), and BIDI order control in [generate_bidi/](generate_bidi/) | §4–5, Appendix A |
| Usage and reproduction instructions | Installation and pipeline documentation, a manual observation protocol, and a configuration-record template in [experiments/](experiments/). The configuration CSV is a header-only template for recording experiment settings | §7.2–7.3 |

Stage 1 audits the original string supplied to it and records NFC/NFKC contrasts. Its candidates retain evidence for subsequent verification. Source-specific parser filtering settings affect which characters reach the scanner. The pipeline documentation explains how to retain raw collected records and configure parsing for Unicode-preserving analysis. [GhostLens documentation](ghostlens/README.md)

Stage 2 was trained and evaluated with LLaMA-Factory without modifying its source code. The repository includes the calibration data and Stage 2 documentation. The weights are covered by the access arrangements below.

## Additional Materials and Access

| Material | Description and original submission scope | Access |
| --- | --- | --- |
| Trained verifier weights | Trained verifier adapters and associated configurations. The paper specified controlled access upon request; weights were excluded from the public snapshot | Distributed separately under controlled access. Contact Zhexuan Feng to request access |
| In-the-wild dataset | Collected and processed records, candidate labels, and confirmed-sample mappings. The paper specified controlled access upon request; these data were excluded from the public snapshot | Distributed separately under controlled access. Contact Zhexuan Feng to request access |
| Supplementary examples and experiment records | Supporting materials for the rebuttal, including baseline input examples and settings, per-task results, user-study records, detector comparisons, and audit documentation | Distributed separately from this code package. Contact Zhexuan Feng for the relevant files and their access arrangements |
| Instantiated controlled attack dataset and exact actionable malicious payloads | Omitted from the public snapshot under the stated release scope | Omitted from the public package due to dual-use concerns, as described in the paper's Ethical Considerations |

The controlled-access contact and approver is **Zhexuan Feng**, `zhexfeng@stu.xidian.edu.cn`.

Requests should identify the required materials and describe the intended research use. Zhexuan Feng reviews requests and provides the applicable access arrangements. Controlled access to verifier weights and in-the-wild data follows the paper's statement concerning sensitivity and dual-use risks. Identifying information, credentials, sensitive endpoints, and actionable targets are excluded from the public package.

## Quick Start

Run the following commands from the repository root. Install Stage-1 dependencies and build the Unicode lookup files.

```bash
python -m pip install -r ghostlens/requirements.txt
python ghostlens/unicode_analysis/confusables_parser.py
python ghostlens/unicode_analysis/identifier_status_parser.py
```

Validate the public Stage-2 calibration dataset using the read-only validation utility.

```bash
python scripts/validate_calibration_dataset.py
```

For collection, parsing, filtering and deduplication, privacy cleaning, and scanning, follow the pipeline documentation. Copy the relevant `*_config_example.json` file to its non-example name and configure credentials locally. [GhostLens pipeline instructions](ghostlens/README.md)

To generate controlled benign tasks, install the dependencies and copy the environment template. On POSIX systems, use `cp` in place of `copy`.

```bash
python -m pip install -r requirements.txt
copy .env.example .env
```

Set `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL_NAME` in the local `.env` file for the intended LLM endpoint, then run the generator.

```bash
python controlled_dataset/generate_benign_tasks.py
```

Generation creates new task outputs. Reproducing the original instantiated task dataset requires the original generation environment and inputs. [Controlled-dataset documentation](controlled_dataset/README.md)

## Research Use and Licenses

Use these artifacts in authorized, isolated research environments. Experiments involving external accounts, endpoints, tools, or users require their explicit authorization. Keep credentials in local configuration files and follow the release scope described above when sharing generated data.

Original code is released under the MIT License. Third-party data, software, and other materials retain their applicable licenses and terms. [Repository license](LICENSE) · [Third-party notices](THIRD_PARTY_NOTICES.md)

The bundled `confusables.txt` and `IdentifierStatus.txt` files are Unicode Security Mechanisms data, version 16.0.0. Preserve their copyright and source notices when redistributing them. [Unicode terms](https://www.unicode.org/terms_of_use.html)

The paper describes constructing the calibration corpus from the ToolEmu tool-use benchmark by Ruan et al. The upstream repository uses the Apache-2.0 license. The artifact metadata do not identify the exact upstream revision used in the study. Reused third-party material remains subject to its applicable license and attribution requirements. [ToolEmu repository](https://github.com/ryoungj/ToolEmu) · [Upstream license](https://github.com/ryoungj/ToolEmu/blob/main/LICENSE)
