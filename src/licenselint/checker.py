"""SPDX license identification and policy checking."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Sequence

_SIGNATURES = [
    ("Apache-2.0", ("apache license", "version 2.0")),
    ("MIT", ("permission is hereby granted, free of charge", "without restriction")),
    ("GPL-3.0", ("gnu general public license", "version 3")),
    ("BSD-3-Clause", ("redistribution and use in source and binary forms", "neither the name of")),
    ("ISC", ("permission to use, copy, modify, and/or distribute this software",)),
]

_LICENSE_FILENAMES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.txt")


@dataclass
class LicenseFinding:
    rule_id: str
    severity: str
    file: str
    message: str


@dataclass
class LicenseReport:
    target: str
    detected_spdx: Optional[str]
    license_file: Optional[str]
    findings: List[LicenseFinding] = field(default_factory=list)


def identify_license_text(text: str) -> Optional[str]:
    low = " ".join(text.lower().split())
    for spdx, needles in _SIGNATURES:
        if all(n in low for n in needles):
            return spdx
    return None


def _read_manifest_license(root: Path) -> Optional[str]:
    pkg_json = root / "package.json"
    if pkg_json.exists():
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8"))
            if isinstance(data.get("license"), str):
                return data["license"].strip()
        except Exception:
            pass
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        text = pyproject.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'license\s*=\s*\{[^}]*text\s*=\s*["\']([^"\']+)["\']', text)
        if m:
            return m.group(1).strip()
        m2 = re.search(r'^license\s*=\s*["\']([^"\']+)["\']', text, re.MULTILINE)
        if m2:
            return m2.group(1).strip()
    return None


def check_repository_license(
    repo_dir: str | Path,
    allowed_spdx: Sequence[str] | None = None,
) -> LicenseReport:
    root = Path(repo_dir).resolve()
    if not root.exists():
        raise FileNotFoundError(f"Path not found: {root}")

    findings: List[LicenseFinding] = []
    license_path: Optional[Path] = None
    for name in _LICENSE_FILENAMES:
        cand = root / name
        if cand.exists() and cand.is_file():
            license_path = cand
            break

    detected: Optional[str] = None
    if license_path is None:
        findings.append(
            LicenseFinding("LL001", "HIGH", str(root), "Missing LICENSE or COPYING file in repository root.")
        )
    else:
        detected = identify_license_text(license_path.read_text(encoding="utf-8", errors="replace"))
        if detected is None:
            findings.append(
                LicenseFinding("LL002", "MEDIUM", str(license_path), "Could not identify standard SPDX license text.")
            )

    manifest_lic = _read_manifest_license(root)
    if detected and manifest_lic and detected.lower() != manifest_lic.lower():
        findings.append(
            LicenseFinding(
                "LL004",
                "MEDIUM",
                str(root),
                f"Manifest license '{manifest_lic}' differs from LICENSE file '{detected}'.",
            )
        )

    effective = detected or manifest_lic
    if allowed_spdx and effective:
        allowed_norm = {s.strip().lower() for s in allowed_spdx if s.strip()}
        if effective.lower() not in allowed_norm:
            findings.append(
                LicenseFinding(
                    "LL003",
                    "HIGH",
                    str(license_path or root),
                    f"Detected license '{effective}' is not in allowed list ({', '.join(allowed_spdx)}).",
                )
            )

    return LicenseReport(
        target=str(root),
        detected_spdx=effective,
        license_file=str(license_path) if license_path else None,
        findings=findings,
    )
