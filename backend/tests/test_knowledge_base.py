"""Checks that every knowledge base document has the structure Day 2 ingestion relies on."""

from pathlib import Path

import pytest
import yaml

KB_DIR = Path(__file__).resolve().parents[2] / "knowledge_base"
DOCS = sorted(KB_DIR.glob("*/*.md"))
CATEGORIES = {"network", "email", "security", "account", "hardware", "software"}
SECTIONS = ["## Symptoms", "## Steps", "## Escalation rule"]


def load(path: Path) -> tuple[dict, str]:
    _, front_matter, body = path.read_text(encoding="utf-8").split("---\n", 2)
    return yaml.safe_load(front_matter), body


def test_every_category_has_documents():
    assert {path.parent.name for path in DOCS} == CATEGORIES


def test_ids_are_unique():
    ids = [load(path)[0]["id"] for path in DOCS]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("path", DOCS, ids=lambda path: path.stem)
def test_document_structure(path):
    metadata, body = load(path)

    assert metadata["title"]
    assert metadata["category"] == path.parent.name
    assert metadata["severity"] in {"low", "medium", "high", "critical"}
    headings = [line for line in body.splitlines() if line.startswith("## ")]
    assert headings == SECTIONS
