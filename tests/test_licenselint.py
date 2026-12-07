"""Tests for LicenseLint."""

from __future__ import annotations

import json
from pathlib import Path

from licenselint.cli import main


def test_mit_repo_passes_policy(tmp_path: Path, capsys) -> None:
    (tmp_path / "LICENSE").write_text(
        "MIT License\nPermission is hereby granted, free of charge, to any person obtaining a copy, without restriction.",
        encoding="utf-8",
    )
    (tmp_path / "package.json").write_text('{"name": "demo", "license": "MIT"}', encoding="utf-8")

    rc = main(["check", str(tmp_path), "--allow", "MIT,Apache-2.0", "--fail-on-error", "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["detected_spdx"] == "MIT"
    assert payload["findings"] == []


def test_missing_license_and_disallowed_copyleft(tmp_path: Path, capsys) -> None:
    rc_missing = main(["check", str(tmp_path), "--fail-on-error", "--json"])
    assert rc_missing == 1
    p1 = json.loads(capsys.readouterr().out)
    assert p1["findings"][0]["rule_id"] == "LL001"

    (tmp_path / "LICENSE").write_text(
        "GNU GENERAL PUBLIC LICENSE\nVersion 3, 29 June 2007",
        encoding="utf-8",
    )
    rc_gpl = main(["check", str(tmp_path), "--allow", "MIT,Apache-2.0", "--fail-on-error", "--json"])
    assert rc_gpl == 1
    p2 = json.loads(capsys.readouterr().out)
    assert any(f["rule_id"] == "LL003" for f in p2["findings"])
