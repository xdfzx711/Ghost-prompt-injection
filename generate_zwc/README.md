# Zero-Width Character Utility

`zwc.py` provides minimal insertion and codepoint-inspection helpers for zero-width Unicode characters. It does not include the exact malicious ZWC strings used in the controlled evaluation, target integrations, exploitation automation, accounts, or endpoints.

Example:

```bash
python generate_zwc/zwc.py "sample text" --character zwsp --index 6
```

Use only in authorized, isolated research.

