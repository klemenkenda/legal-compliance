"""Index and search over the toolkit's agent skills (skills/<name>/SKILL.md + references)."""

from __future__ import annotations

import math
import os
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

_PACKAGE_SKILLS = Path(__file__).parent / "_skills"
_REPO_SKILLS = Path(__file__).resolve().parents[2] / "skills"


def skills_root() -> Path:
    env = os.environ.get("LEGAL_SKILLS_DIR")
    for candidate in (Path(env) if env else None, _PACKAGE_SKILLS, _REPO_SKILLS):
        if candidate and candidate.is_dir():
            return candidate
    raise FileNotFoundError("skills directory not found; set LEGAL_SKILLS_DIR")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Minimal YAML frontmatter parser: top-level `key: value` and one nested mapping level."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    block, body = text[3:end].strip("\n"), text[end + 4:].lstrip("\n")
    meta: dict = {}
    current: str | None = None
    for raw in block.split("\n"):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indented = raw.startswith((" ", "\t"))
        key, _, value = raw.strip().partition(":")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if indented and current is not None:
            meta[current][key.strip()] = value
        elif value == "":
            current = key.strip()
            meta[current] = {}
        else:
            current = None
            meta[key.strip()] = value
    return meta, body


def _tokens(text: str) -> list[str]:
    folded = unicodedata.normalize("NFKD", text.lower())
    folded = "".join(ch for ch in folded if not unicodedata.combining(ch))
    return re.findall(r"[a-z0-9]+(?:[-./][a-z0-9]+)*", folded)


@dataclass
class Skill:
    name: str
    description: str
    path: Path
    metadata: dict
    body: str
    references: list[str] = field(default_factory=list)

    def reference_text(self, rel: str) -> str:
        target = (self.path / rel).resolve()
        if self.path.resolve() not in target.parents or not target.is_file():
            raise FileNotFoundError(f"{rel} is not a file of skill {self.name}")
        return target.read_text(encoding="utf-8")


def load_skills(root: Path | None = None) -> dict[str, Skill]:
    root = root or skills_root()
    skills: dict[str, Skill] = {}
    for skill_md in sorted(root.glob("*/SKILL.md")):
        meta, body = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        folder = skill_md.parent
        refs = sorted(
            p.relative_to(folder).as_posix()
            for p in folder.rglob("*") if p.is_file() and p.name != "SKILL.md"
        )
        name = meta.get("name") or folder.name
        skills[name] = Skill(name, meta.get("description", ""), folder,
                             meta.get("metadata", {}) if isinstance(meta.get("metadata"), dict) else {},
                             body, refs)
    return skills


class SkillIndex:
    """BM25 over skill documents. Name/description are weighted 3x."""

    def __init__(self, skills: dict[str, Skill]) -> None:
        self.skills = skills
        self.docs: list[tuple[str, str, list[str]]] = []  # (skill, file, tokens)
        for s in skills.values():
            head = f"{s.name} {s.name.replace('-', ' ')} {s.description} "
            self.docs.append((s.name, "SKILL.md", _tokens(head * 3 + s.body)))
            for ref in s.references:
                if ref.endswith((".md", ".txt")):
                    self.docs.append((s.name, ref, _tokens(s.reference_text(ref))))
        self.avg = sum(len(d[2]) for d in self.docs) / max(1, len(self.docs))
        self.df: dict[str, int] = {}
        for _, _, toks in self.docs:
            for t in set(toks):
                self.df[t] = self.df.get(t, 0) + 1

    def search(self, query: str, limit: int = 5) -> list[dict]:
        q = _tokens(query)
        n = len(self.docs)
        best: dict[str, dict] = {}
        for skill, file, toks in self.docs:
            score = 0.0
            for term in set(q):
                tf = toks.count(term)
                if not tf:
                    continue
                idf = math.log(1 + (n - self.df[term] + 0.5) / (self.df[term] + 0.5))
                score += idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * len(toks) / self.avg))
            if score <= 0:
                continue
            entry = best.setdefault(skill, {"skill": skill, "score": 0.0, "matching_files": []})
            entry["score"] += score if file == "SKILL.md" else score * 0.5
            entry["matching_files"].append(file)
        ranked = sorted(best.values(), key=lambda e: -e["score"])[:limit]
        for e in ranked:
            e["score"] = round(e["score"], 2)
            e["description"] = self.skills[e["skill"]].description
        return ranked
