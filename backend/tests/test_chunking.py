from app.rag.chunking import MAX_WORDS, chunk_document

DOCUMENT = """---
id: KB-TST-001
title: Test problem
category: network
severity: low
tags: [vpn, error 809]
---

# Test problem

## Symptoms

- It does not work.

## Steps

{steps}

## Escalation rule

- Escalate to the Network team.
"""


def test_chunks_follow_sections_and_keep_metadata():
    chunks = chunk_document(DOCUMENT.format(steps="1. Restart it."))

    assert [chunk.section for chunk in chunks] == ["Symptoms", "Steps", "Escalation rule"]
    assert [chunk.position for chunk in chunks] == [0, 1, 2]
    assert chunks[1].content == "1. Restart it."
    assert chunks[1].document_id == "KB-TST-001"
    assert chunks[1].tags == "vpn, error 809"
    assert chunks[1].embedding_text.startswith("Test problem\nSteps\n")


def test_long_section_is_split_between_steps():
    lines = [f"{number}. " + "word " * 39 + "end" for number in range(1, 7)]

    chunks = chunk_document(DOCUMENT.format(steps="\n".join(lines)))
    steps = [chunk.content for chunk in chunks if chunk.section == "Steps"]

    assert len(steps) == 3
    assert all(len(part.split()) <= MAX_WORDS for part in steps)
    assert "\n".join(steps).splitlines() == lines
