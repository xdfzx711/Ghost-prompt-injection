# GhostLens

GhostLens audits Unicode-induced representation differences and identifies candidates that may lead to specification divergence between the user-authorized task specification and the agent-executable task specification. The implementation in this directory is Stage 1: Codepoint-Level Auditing. Stage 2 is documented in `stage2/README.md`.

## Stage-1 Coverage

The current code provides:

- Unicode IdentifierStatus restricted-character detection;
- raw-string codepoint extraction;
- Unicode confusable and homoglyph detection using the bundled Unicode data;
- classification of Tag Characters, zero-width characters, BIDI controls, and zero-width/confusable combinations;
- candidate formatting, summaries, and comparison-report conversion.

Stage 1 produces candidates. A Stage-1 finding alone does not establish malicious intent or execution deviation.

## Unicode-Preserving Data Flow

```text
collect
  -> parse
  -> filtering / deduplication
  -> privacy cleaning
  -> Unicode-preserving Stage-1 scanning
  -> candidate reports
```

Deduplication is performed by source-specific collection or preprocessing logic where applicable. The metadata-level privacy-cleaning stage is implemented in `data_cleaning/`.

Raw Unicode must not be normalized away before scanning. Character extraction audits the original string supplied to Stage 1 without replacing it with a normalized form. The submission implementation does not consistently attach NFC/NFKC contrast metadata to extracted characters.

Filtering behavior is configured separately from normalization. Although `BaseParser` defaults to disabling the interference filter, the GitHub, Reddit, Twitter/X, GodOfPrompt, and HTML source-specific parsers enable it by default, and the interactive parsing pipeline instantiates those source-specific defaults. Because filtering may remove security-relevant characters before Stage 1 receives the parsed text, Unicode-preserving analysis should retain the raw collected record and explicitly disable the interference filter when an unfiltered parsed representation is required.

## Install and Prepare Lookups

From the repository root:

```bash
python -m pip install -r ghostlens/requirements.txt
python ghostlens/unicode_analysis/confusables_parser.py
python ghostlens/unicode_analysis/identifier_status_parser.py
```

These commands create:

```text
ghostlens/testscan_data/unicode_analysis/unicode_confusables.json
ghostlens/testscan_data/unicode_analysis/identifier_status_lookup.json
```

## Collector Configuration

Configuration examples are under `data_collection/config/`:

- `github_config_example.json` — copy to `github_config.json`; a token is optional but may affect rate limits.
- `reddit_config_example.json` — copy to `reddit_config.json`; supply your own API application credentials.
- `twitter_config_example.json` — copy to `twitter_config.json`; supply your own Twitter/X API credentials.
- GodOfPrompt collection uses the public-site collector and has no credential file in this repository.

Non-example configuration files are ignored by Git. Do not commit tokens, secrets, personal credentials, account identifiers, or sensitive endpoints.

## Run the Pipeline

Collection is interactive and may require network access and source-specific authorization:

```bash
python ghostlens/data_collection/collect_data.py
```

Parse collected records using the documented source-specific settings. Retain the raw collected copy because source-specific interference filtering may be enabled:

```bash
python ghostlens/data_parsing/parse_data.py
```

Privacy-clean a UTF-8 JSON-array corpus without changing protected content fields:

```bash
python ghostlens/data_cleaning/clean_corpus.py input.json cleaned.json
```

The input and output paths may point outside the repository; the withheld in-the-wild dataset is not required or included here. Set `PRIVACY_HMAC_KEY` for real sensitive data. The deterministic fallback is for artifact validation and testing only.

Run Stage 1:

```bash
python ghostlens/unicode_analysis/analysis_main.py --force-extract
```

Source selectors include `--reddit`, `--twitter`, `--github`, and `--godofprompt`. Generated data and logs are written under `ghostlens/testscan_data/` and `ghostlens/log/`; both paths are excluded from version control.

Primary candidate outputs include `formatted_threats.json`, `threat_summary_by_type.json`, and `homograph_detections.json` under source-specific `threat_detection_*` directories.

## Module Dependencies

- `data_collection/` acquires source records and owns common path, configuration, and logging utilities.
- `data_parsing/` imports those common utilities and converts collected records into source-specific structured JSON.
- `data_cleaning/` removes or de-identifies identity and credential metadata while asserting exact preservation of security-relevant content strings.
- `unicode_analysis/` consumes parsed records, the Unicode lookup files, and the shared logger to extract raw codepoints and generate candidate reports.

This dependency direction is collect → parse → filter/deduplicate → privacy-clean → audit. The analysis layer does not require LLaMA-Factory.
