"""Regression checks for Stage-1 lookup loading and candidate reports."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ghostlens"))

from unicode_analysis.confusables_parser import ConfusablesParser
from unicode_analysis.character_extractor import CharacterExtractor
from unicode_analysis.identifier_status_parser import parse_identifier_status_file
from unicode_analysis.unicode_type_classifier import UnicodeTypeClassifier


class Stage1Tests(unittest.TestCase):
    def test_raw_unicode_and_normalization_evidence(self):
        text = "A\u200b\uff21"
        with tempfile.TemporaryDirectory() as directory:
            extractor = CharacterExtractor(directory, ["json", "github"])
            characters = []
            extractor._extract_characters_from_string(
                text, {"json_path": "content", "context": {"kind": "sample"}},
                {"file_path": "sample.json"}, "json", characters, 0,
            )
            self.assertEqual("".join(item["character"] for item in characters), text)
            self.assertEqual(characters[2]["position_in_string"], 2)
            self.assertEqual(characters[2]["normalization_info"]["nfkc_normalized"], "A\u200bA")
            self.assertEqual(characters[2]["source_info"]["context"], {"kind": "sample"})
            self.assertEqual(characters[2]["source_info"]["file_path"], "sample.json")
            characters = []
            extractor._extract_characters_from_text(
                text, {"source_type": "github", "repo": "example"}, characters, 0
            )
            self.assertEqual("".join(item["character"] for item in characters), text)
            self.assertEqual(characters[2]["normalization_info"]["nfkc_normalized"], "A\u200bA")
            self.assertEqual(characters[2]["source_info"]["repo"], "example")
            characters = []
            extractor._extract_characters_from_text(
                text, {"source_type": "twitter", "tweet_id": "sample-id"}, characters, 0
            )
            self.assertEqual(characters[2]["source_info"]["tweet_id"], "sample-id")

    def test_supported_confusables_formats(self):
        mapping = {"U+0430": {"character": "\u0430"}}
        formats = [mapping, {"confusables_map": mapping}, {"latin_related_confusables": mapping}]
        with tempfile.TemporaryDirectory() as directory:
            lookup = Path(directory) / "confusables.json"
            for data in formats:
                with self.subTest(format=list(data)):
                    lookup.write_text(json.dumps(data), encoding="utf-8")
                    classifier = UnicodeTypeClassifier(lookup)
                    self.assertIn(2, classifier.classify_character("U+0430"))

    def test_cli_candidates_and_offsets(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            lookup_dir = output / "unicode_analysis"
            parser = ConfusablesParser(lookup_dir)
            parser.parse_and_save(ROOT / "ghostlens" / "confusables.txt")
            lookup = parse_identifier_status_file(ROOT / "ghostlens" / "IdentifierStatus.txt")
            (lookup_dir / "identifier_status_lookup.json").write_text(
                json.dumps(lookup), encoding="utf-8"
            )
            samples = ["A\u200bB", "A\u202eBC\u202c", "A\U000e0061\U000e007f", "p\u0430per"]
            entries = [
                {"value": text, "json_path": f"records[{index}].text", "field_type": "text"}
                for index, text in enumerate(samples)
            ]
            source_dir = output / "parsed_data" / "json_analysis"
            source_dir.mkdir(parents=True)
            (source_dir / "sample_parsed.json").write_text(
                json.dumps({"file_info": {"file_name": "sample.json"}, "text_entries": entries}),
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, "-X", "utf8", str(ROOT / "ghostlens/unicode_analysis/analysis_main.py"),
                 "--json", "--force-extract", "--output-dir", str(output)],
                capture_output=True, text=True, encoding="utf-8", timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            data = json.loads((output / "threat_detection_json/formatted_threats.json").read_text(encoding="utf-8"))
            reports = {report["adversarial_instruction"]: report for report in data["threats"]}
            self.assertEqual(set(reports), set(samples))
            self.assertEqual({report["unicode_type_id"] for report in reports.values()}, {0, 1, 2, 3})
            for index, text in enumerate(samples):
                report = reports[text]
                self.assertEqual(report["source_info"]["json_path"], f"records[{index}].text")
                for character in report["threat_characters"]:
                    self.assertEqual(text[character["position"]], character["character"])
            self.assertEqual(reports["p\u0430per"]["threat_characters"][0]["position"], 1)

    def test_missing_input_returns_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, "-X", "utf8", str(ROOT / "ghostlens/unicode_analysis/analysis_main.py"),
                 "--json", "--output-dir", directory],
                capture_output=True, text=True, encoding="utf-8", timeout=30,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Parsed data directory does not exist", result.stdout)

    def test_invalid_lookup_stops_before_scanning(self):
        for lookup_content in (None, "not JSON", "{}"):
            with self.subTest(lookup_content=lookup_content), tempfile.TemporaryDirectory() as directory:
                output = Path(directory)
                source_dir = output / "parsed_data" / "json_analysis"
                source_dir.mkdir(parents=True)
                (source_dir / "sample_parsed.json").write_text(
                    json.dumps({"file_info": {"file_name": "sample.json"},
                                "text_entries": [{"value": "A\u200bB", "json_path": "text"}]}),
                    encoding="utf-8",
                )
                if lookup_content is not None:
                    lookup_dir = output / "unicode_analysis"
                    lookup_dir.mkdir()
                    (lookup_dir / "identifier_status_lookup.json").write_text(
                        lookup_content, encoding="utf-8"
                    )
                result = subprocess.run(
                    [sys.executable, "-X", "utf8", str(ROOT / "ghostlens/unicode_analysis/analysis_main.py"),
                     "--json", "--force-extract", "--output-dir", str(output)],
                    capture_output=True, text=True, encoding="utf-8", timeout=30,
                )
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("Invalid identifier status lookup", result.stdout)
                self.assertFalse((output / "threat_detection_json/formatted_threats.json").exists())


if __name__ == "__main__":
    unittest.main()
