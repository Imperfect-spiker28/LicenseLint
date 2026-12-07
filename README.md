# LicenseLint

Zero-dependency SPDX license identifier, missing-`LICENSE` file, and copyleft-compatibility checker for repositories and CI/CD.

## Features

- **Automatic license detection (`identify`)** — Classifies `MIT`, `Apache-2.0`, `GPL-3.0`, `BSD-3-Clause`, and `ISC` from `LICENSE` / `COPYING` files and `pyproject.toml` / `package.json` metadata.
- **Policy enforcement (`check`)** — Flags missing `LICENSE` files (`LL001`), unrecognized license text (`LL002`), and disallowed/copyleft licenses (`LL003`) against `--allow`.
- **CI-ready** — Emits `--json`, `--markdown`, and `--fail-on-error` exit gates.

## Installation

```bash
pip install -e .
```

## Usage

```bash
licenselint check . --allow MIT,Apache-2.0,BSD-3-Clause --fail-on-error --json
```
