from pathlib import Path

import pytest

from legal_compliance_mcp.skills import SkillIndex, load_skills, parse_frontmatter

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def skills():
    return load_skills(ROOT / "skills")


@pytest.fixture(scope="module")
def index(skills):
    return SkillIndex(skills)


def test_parse_frontmatter_nested():
    meta, body = parse_frontmatter('---\nname: x\ndescription: "d: e"\nmetadata:\n  version: "1"\n---\nBody')
    assert meta == {"name": "x", "description": "d: e", "metadata": {"version": "1"}}
    assert body == "Body"


def test_all_readme_skills_exist(skills):
    expected = {
        "legal-research-method", "eu-ai-act", "gdpr-research-data", "copyright-text-and-data-mining",
        "research-and-innovation-law", "employee-inventions-tech-transfer", "eu-data-law",
        "cybersecurity-nis2-cra", "compliance-review",
    }
    assert expected <= set(skills)


@pytest.mark.parametrize("query, skill", [
    ("is our chatbot high-risk under the AI Act Annex III", "eu-ai-act"),
    ("ZVOP-2 obdelava osebnih podatkov za raziskovanje", "gdpr-research-data"),
    ("can we scrape websites for training data, TDM opt-out robots.txt", "copyright-text-and-data-mining"),
    ("who owns the invention of an employee researcher and remuneration", "employee-inventions-tech-transfer"),
    ("found a spin-off company from a public research organisation ZZrID", "research-and-innovation-law"),
    ("Data Act connected product data sharing", "eu-data-law"),
    ("CRA vulnerability reporting for our software product", "cybersecurity-nis2-cra"),
    ("run a compliance review of this repository before launch", "compliance-review"),
])
def test_search_ranks_expected_skill_first(index, query, skill):
    results = index.search(query, limit=3)
    assert results and results[0]["skill"] == skill, results


def test_reference_text_blocks_path_traversal(skills):
    with pytest.raises(FileNotFoundError):
        skills["eu-ai-act"].reference_text("../gdpr-research-data/SKILL.md")


def test_reference_text_reads_file(skills):
    assert "2 Dec 2027" in skills["eu-ai-act"].reference_text("references/timeline.md")


def test_validator_passes():
    import subprocess
    import sys
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "validate.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
