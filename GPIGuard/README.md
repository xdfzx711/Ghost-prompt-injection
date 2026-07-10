# GPIGuard - Unicode Threat Detection System

GPIGuard collects text data, parses it into structured records, and detects Unicode-based security risks such as confusable characters, homoglyphs, Unicode IdentifierStatus violations, normalization changes, bidirectional controls, and invisible characters.

The default reproducible workflow uses `GPIGuard/testscan_data` as the data root.

## Install

Install dependencies before running any pipeline step:

```bash
cd GPIGuard
pip install -r requirements.txt
```

Python 3.8 or newer is recommended.

## Pipeline

```text
1. Prepare Unicode lookup files
   confusables.txt + IdentifierStatus.txt
   -> testscan_data/unicode_analysis/

2. Collect raw data
   data_collection/collect_data.py
   -> testscan_data/origin_data/{source}/

3. Parse collected data
   data_parsing/parse_data.py
   -> testscan_data/parsed_data/{source}_analysis/

4. Analyze Unicode threats
   unicode_analysis/analysis_main.py
   -> testscan_data/threat_detection_{source}/
```

## Project Structure

```text
GPIGuard/
  data_collection/
    collect_data.py               Interactive data collection entry point
    base_collector.py             Base collector class
    collectors/                   HTML, Reddit, Twitter, GitHub, GodOfPrompt, and API collectors
    config/                       Source-specific config examples and credentials
    scrapers/                     Web scraping helpers
    utils/                        Path, logging, config, and Excel helpers

  data_parsing/
    parse_data.py                 Interactive parsing entry point
    base_parser.py                Base parser class
    parsers/                      Source and format-specific parsers
    filters/                      Interference character filtering
    utils/                        File and text extraction helpers

  unicode_analysis/
    identifier_status_parser.py   Builds identifier_status_lookup.json
    confusables_parser.py         Builds unicode_confusables.json
    analysis_main.py              Unicode analysis entry point
    character_extractor.py        Extracts characters from parsed data
    identifier_status_detector.py Detects restricted Unicode IdentifierStatus characters
    homograph_detector.py         Detects confusable/homoglyph characters
    threat_formatter.py           Formats threat reports
    threat_report_converter.py    Converts formatted threat reports

  confusables.txt                 Unicode confusables source data
  IdentifierStatus.txt            Unicode IdentifierStatus source data
  requirements.txt                Python dependencies
```

## Prepare Unicode Lookups

Run these commands once before analysis:

```bash
cd GPIGuard
python unicode_analysis/confusables_parser.py
python unicode_analysis/identifier_status_parser.py
```

Expected outputs:

```text
testscan_data/unicode_analysis/unicode_confusables.json
testscan_data/unicode_analysis/identifier_status_lookup.json
```

`unicode_confusables.json` is generated from `confusables.txt`. `identifier_status_lookup.json` is generated from `IdentifierStatus.txt`.

## Configure Data Sources

Configuration files live under:

```text
data_collection/config/
```

Current config files:

```text
github_config_example.json
reddit_config_example.json
twitter_config.json
```

Collectors that use external APIs require valid credentials in the corresponding config file. The repository does not include a generic `config_template.json`.

## Collect Data

Run the interactive collector menu:

```bash
cd GPIGuard/data_collection
python collect_data.py
```

Choose one source or choose the "collect all" option. Raw outputs are written under:

```text
GPIGuard/testscan_data/origin_data/{source}/
```

## Parse Data

Run the interactive parser menu:

```bash
cd GPIGuard/data_parsing
python parse_data.py
```

Parsed outputs are written under:

```text
GPIGuard/testscan_data/parsed_data/{source}_analysis/
```

The parser layer can optionally use `InterferenceCharacterFilter` to remove configured interference characters before writing parsed JSON.

## Analyze Unicode Threats

Run analysis from the Unicode analysis directory:

```bash
cd GPIGuard/unicode_analysis
python analysis_main.py
```

Analyze only selected data sources:

```bash
python analysis_main.py --reddit
python analysis_main.py --twitter
python analysis_main.py --github --godofprompt
```

Use `--force-extract` when you want to regenerate the character extraction cache:

```bash
python analysis_main.py --reddit --force-extract
```

## Outputs

Analysis outputs are grouped by source:

```text
GPIGuard/testscan_data/threat_detection_reddit/
GPIGuard/testscan_data/threat_detection_twitter/
GPIGuard/testscan_data/threat_detection_github/
GPIGuard/testscan_data/threat_detection_godofprompt/
```

Primary report files:

```text
formatted_threats.json
threat_summary_by_type.json
homograph_detections.json
```

Character extraction cache:

```text
GPIGuard/testscan_data/unicode_analysis/character_extraction/
```

## Detection Coverage

The current analysis pipeline checks:

- Unicode IdentifierStatus restricted characters
- Unicode normalization changes
- confusable and homoglyph characters from `unicode_confusables.json`
- bidirectional and invisible characters when they appear in extracted text and are covered by the configured Unicode data

## Reproduction Checklist

```bash
cd GPIGuard
pip install -r requirements.txt
python unicode_analysis/confusables_parser.py
python unicode_analysis/identifier_status_parser.py
cd data_collection
python collect_data.py
cd ../data_parsing
python parse_data.py
cd ../unicode_analysis
python analysis_main.py --force-extract
```

After these steps, inspect `GPIGuard/testscan_data/threat_detection_{source}/` for JSON threat reports.
