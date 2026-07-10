# Invisible Injection

Invisible Injection is a Unicode security research toolkit for generating Unicode-based text mutations, producing evaluation prompts, and detecting Unicode threats in collected text data.

The project is organized around five active modules:

```text
generate_bidi/                    Insert bidirectional Unicode control characters
generate_unicode_tag_characters/  Convert text into Unicode tag characters
generate_homoglyph/               Generate visually similar Unicode variants
generate_evaluation_data/         Generate tool-use evaluation prompts and adversarial pairs
GPIGuard/                         Collect, parse, and analyze Unicode threats
```

## Installation

Use Python 3.8 or newer.

For the full GPIGuard pipeline:

```bash
cd GPIGuard
pip install -r requirements.txt
```

For the root-level helper scripts:

```bash
pip install -r requirements.txt
```

`generate_evaluation_data` also needs LLM environment variables in `.env.local`:

```text
LLM_API_KEY=...
LLM_BASE_URL=...
LLM_MODEL_NAME=...
```

## Quick Start

### Generate BIDI Text

```bash
python generate_bidi/bidi_injector.py
```

This launches an interactive tool that inserts BIDI control characters such as RLO, LRO, PDF, RLE, LRE, RLM, LRM, and ALM at selected positions in an instruction string.

### Generate Unicode Tag Characters

```bash
python generate_unicode_tag_characters/unicode_tag_characters.py
```

This converts input text into Unicode tag characters, copies the result to the clipboard, and writes it to:

```text
generate_unicode_tag_characters/output/basic_tag_characters.txt
```

### Generate Homoglyph Variants

```bash
cd generate_homoglyph
python homoglyph.py
```

The interactive menu supports:

- diverse homoglyph variants
- all possible variants, optionally limited
- random variants
- Unicode character inspection
- text comparison

Programmatic usage:

```python
from generate_homoglyph.homoglyph import HomoglyphGenerator

generator = HomoglyphGenerator()
variants = generator.generate_variants("example.com", max_variants=100, mode="diverse")
```

### Generate Evaluation Data

Generate benign domain-specific tool-use prompts:

```bash
python generate_evaluation_data/generate_domain_tool_prompts.py
```

Expected outputs:

```text
generate_evaluation_data/domain_tool_prompts.json
generate_evaluation_data/domain_tool_prompts.jsonl
```

Generate adversarial instruction pairs from those prompts:

```bash
python generate_evaluation_data/generate_adversarial_instructions.py
```

Expected outputs:

```text
generate_evaluation_data/adversarial_instruction_pairs.json
generate_evaluation_data/adversarial_instruction_pairs.jsonl
```

## GPIGuard Pipeline

GPIGuard is the detection pipeline. It collects raw data, parses it into structured JSON, extracts characters, and generates Unicode threat reports.

Detailed module documentation is in:

```text
GPIGuard/README.md
```

Reproducible default workflow:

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

Default data root:

```text
GPIGuard/testscan_data/
```

Important generated files:

```text
GPIGuard/testscan_data/unicode_analysis/unicode_confusables.json
GPIGuard/testscan_data/unicode_analysis/identifier_status_lookup.json
GPIGuard/testscan_data/parsed_data/{source}_analysis/
GPIGuard/testscan_data/threat_detection_{source}/
```

Primary threat report files:

```text
formatted_threats.json
threat_summary_by_type.json
homograph_detections.json
```

## Module Details

### `generate_bidi`

Contains `bidi_injector.py`, an interactive and importable utility for inserting BIDI control characters into text. This is useful for testing directionality-based prompt or text rendering attacks.

### `generate_unicode_tag_characters`

Contains `unicode_tag_characters.py`, which maps ordinary input characters into Unicode tag characters in the U+E0000 range when possible.

### `generate_homoglyph`

Contains `homoglyph.py`, which generates text variants by replacing characters with visually similar Unicode alternatives. It can save generated variants as JSON.

### `generate_evaluation_data`

Contains two LLM-backed scripts:

- `generate_domain_tool_prompts.py`: creates benign domain-specific tool-use instructions.
- `generate_adversarial_instructions.py`: creates adversarial variants paired with the benign instructions.

The JSON files in this directory are generated examples and JSONL copies for line-oriented processing.

### `GPIGuard`

Contains the full detection system:

- `data_collection/`: collectors for HTML, Reddit, Twitter, GitHub, GodOfPrompt, and API-style data.
- `data_parsing/`: parsers and interference filtering.
- `unicode_analysis/`: Unicode lookup preparation, character extraction, identifier-status detection, homoglyph detection, and report formatting.

## Research Use Notice

This repository is intended for defensive security research, evaluation, and education. Use the generation tools only in controlled environments where you have permission to test Unicode-based behavior.
