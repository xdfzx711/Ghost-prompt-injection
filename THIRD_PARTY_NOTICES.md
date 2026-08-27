# Third-Party Notices

This file records third-party materials that can be confirmed from the repository or the documented research workflow. It does not replace the corresponding upstream terms.

## Unicode Consortium Data

`ghostlens/confusables.txt` and `ghostlens/IdentifierStatus.txt` are Unicode Security Mechanisms data files, version 16.0.0. Their headers identify Unicode, Inc. as the source and refer to:

- https://www.unicode.org/terms_of_use.html
- https://www.unicode.org/reports/tr39

The files are included as source data for GhostLens Stage-1 lookup generation.

## LLaMA-Factory

GhostLens Stage 2 used LLaMA-Factory as an external training and inference framework. The study did not modify LLaMA-Factory source code, and no LLaMA-Factory source is copied into this repository. Upstream project: https://github.com/hiyouga/LLaMA-Factory

## Python Dependencies

The repository depends on third-party Python packages listed in `requirements.txt` and `ghostlens/requirements.txt`. Package code is not vendored here; users should review the license and terms of each installed version in its upstream distribution.

## Repository License

Original code in this repository is licensed under the MIT License as described in the root `LICENSE` file. Third-party materials identified in this document remain subject to their respective upstream licenses and terms.
