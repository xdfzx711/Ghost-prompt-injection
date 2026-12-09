# 👻 Ghost Prompt Injection

English | [简体中文](README.zh-CN.md)

Research artifacts for **What Users Approve Is Not What Agents Execute: Breaking Prompt Specification Integrity in Tool-Integrated LLM Agents**, USENIX Security '27, paper #896.

GPI studies how Unicode-induced differences between visible text and machine-processed input can change an agent's task interpretation and tool actions. **GhostLens** extracts Unicode candidates in Stage 1 and classifies them as `BENIGN` or `MALICIOUS` using context in Stage 2. Human review and sandbox replay establish execution-level impact.

## 📦 Included Materials

Section references correspond to the submitted paper.

| Material | Contents and documentation | Paper |
| --- | --- | --- |
| GhostLens Stage 1 | Unicode extraction, identifier-status and confusable detection, candidate reports, and Unicode 16.0.0 lookup data. [Pipeline guide](ghostlens/README.md) | §6, §7.4, Appendix C |
| Stage 2 calibration data | **10,041 final records** derived from **9,900 base tasks** through Unicode insertion/transformation. [Data and labels](calibration_dataset/) · [Validation script](scripts/validate_calibration_dataset.py) · [Stage 2 guide](ghostlens/stage2/README.md) | §6.2.2, §7.2.2, §7.4, Appendix C.5–C.6 |
| Data processing | [Collection](ghostlens/data_collection/), [parsing](ghostlens/data_parsing/), and [metadata privacy cleaning](ghostlens/data_cleaning/) | §7.2, Ethical Considerations |
| Task construction | Task-generation code and configuration. [Guide](controlled_dataset/README.md) | §5, §7.2, Appendix B |
| Unicode transformations | [Tag](generate_unicode_tag_characters/) · [ZWC](generate_zwc/) · [Homoglyph](generate_homoglyph/) · [BIDI](generate_bidi/) | §4–5, Appendix A |
| Experiment guidance | [Manual observation protocol and configuration template](experiments/); the CSV is a header-only template | §7.2–7.3 |

Stage 1 extracts codepoints from the supplied string. Source-specific parser filters can remove characters; retain raw records and disable interference filtering when unfiltered input is required. Stage 2 uses unmodified LLaMA-Factory; its weights are distributed separately.

## 🚀 Quick Start

Run from the repository root using **Python 3.10+**.

```bash
python -m pip install -r ghostlens/requirements.txt
python -X utf8 ghostlens/unicode_analysis/confusables_parser.py
python -X utf8 ghostlens/unicode_analysis/identifier_status_parser.py
python -X utf8 scripts/validate_calibration_dataset.py
```

The lookup scripts create files under `ghostlens/testscan_data/unicode_analysis/`. Generate both lookup files before scanning. Calibration-data validation requires no model API or restricted dataset.

Follow the [pipeline guide](ghostlens/README.md) to configure collectors and parse data, then scan:

```bash
python -X utf8 ghostlens/unicode_analysis/analysis_main.py --force-extract
```

For task generation, install `requirements.txt`, copy `.env.example` to `.env`, and set `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL_NAME`. See the [generation guide](controlled_dataset/README.md). Generating new tasks does not recreate the original instantiated dataset.

## 🔐 Additional Materials and Access

| Material | Contents and access |
| --- | --- |
| Verifier weights | Trained adapters and configurations; controlled access upon request, as stated in the paper |
| In-the-wild data | Raw and processed records, candidate labels, and confirmed-sample mappings; controlled access upon request, as stated in the paper |
| Supplementary records | Baseline examples/settings, per-task results, user-study records, detector comparisons, and audit documentation; distributed separately |
| Instantiated attack data and actionable payloads | Excluded from the public package under the release scope described in the paper's Ethical Considerations |

**Contact and approver:** Zhexuan Feng — `zhexfeng@stu.xidian.edu.cn`. Specify the materials and intended research use when requesting access. Weights and in-the-wild data were excluded from the original public snapshot. Public materials exclude credentials, identifying metadata, sensitive endpoints, and actionable targets.

## 🔗 Repository and Version

[Maintained GitHub repository](https://github.com/xdfzx711/Ghost-prompt-injection) · [Original anonymous snapshot](https://anonymous.4open.science/r/Ghost-prompt-injection-3636/)

Original submission commit: `dd406a9dc0999e61959d9eb72a53950357fd2052`. The Stage 1 implementation retains the original submission behavior. Changes are limited to documentation and selected English message translations. Public calibration data are unchanged from that snapshot.

## 📄 License and Research Use

Original code: [MIT](LICENSE). Third-party materials retain their own terms; see [third-party notices](THIRD_PARTY_NOTICES.md). Bundled Unicode 16.0.0 data retain their [Unicode notices and terms](https://www.unicode.org/terms_of_use.html).

The calibration corpus is based on Ruan et al.'s [ToolEmu](https://github.com/ryoungj/ToolEmu), whose repository uses [Apache-2.0](https://github.com/ryoungj/ToolEmu/blob/main/LICENSE). Artifact metadata do not identify the exact upstream revision.

Use authorized, isolated research environments, keep credentials in local configuration, and respect the release scope when sharing generated data.
