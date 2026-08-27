# Privacy Cleaning

This module implements metadata-level privacy cleaning for the in-the-wild artifact pipeline while preserving the security-relevant raw Unicode content required by GhostLens.

```text
collection
  -> parsing
  -> filtering / deduplication
  -> privacy cleaning
  -> Unicode auditing
```

The cleaner:

- removes credential-bearing metadata;
- pseudonymizes user, account, and source identifiers with keyed HMAC-SHA256;
- redacts identity-bearing metadata;
- preserves raw task and artifact text unchanged.

It does not apply:

- NFC normalization;
- NFKC normalization;
- control-character stripping;
- invisible-character removal;
- whitespace normalization on raw content.

This separation is necessary because Tag Characters, BIDI controls, homoglyphs, and zero-width characters are part of the security evidence analyzed by GhostLens.

## Pseudonymization Key

Set `PRIVACY_HMAC_KEY` to a private, deployment-specific value when processing sensitive data. If it is unset, the module uses a deterministic fallback key explicitly intended only for artifact validation and testing. The fallback must not be used to privacy-clean a real sensitive corpus.

## Command-Line Use

The command accepts a UTF-8 JSON array and writes a privacy-cleaned UTF-8 JSON array:

```bash
python ghostlens/data_cleaning/clean_corpus.py input.json cleaned.json
```

Output serialization uses `ensure_ascii=False`. After cleaning, the module compares every protected content string for exact Python-string equality and raises `ValueError` if any protected content changed.

The in-the-wild dataset is not included in this public repository and is not produced by this module.
