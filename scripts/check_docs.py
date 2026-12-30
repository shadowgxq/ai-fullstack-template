#!/usr/bin/env python3
"""Check active navigation and traceability, not semantic architecture correctness."""
from collections import Counter
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
CLIENT_DESIGN_DIRS = ("frontend/design", "miniprogram/design")
MARKDOWN_LINK = re.compile(r'(?<!\\)!?\[[^\]\n]*\]\(([^\s)]+)(?:\s+"[^"]*")?\)')


def active_files(root: Path) -> list[Path]:
    files = set(root.glob("*.md"))
    for folder in ("docs", "openspec/changes", "openspec/specs", "repairs", "manager", ".agents/skills", ".claude/skills", ".codex/skills"):
        files.update((root / folder).rglob("*.md"))
    for service in ("frontend", "miniprogram", "backend", "ai-service"):
        files.update((root / service).glob("*.md"))
    for folder in CLIENT_DESIGN_DIRS:
        files.update((root / folder).rglob("*.md"))
    return sorted(p for p in files if "archive" not in p.relative_to(root).parts)


def _markdown_body(path: Path) -> str:
    """Skip fenced examples while retaining line numbers for diagnostics."""
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    fence = None
    for index, line in enumerate(lines):
        marker = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if marker:
            marks, rest = marker.groups()
            if fence is None:
                fence = marks
            elif marks[0] == fence[0] and len(marks) >= len(fence) and not rest.strip():
                fence = None
        if marker or fence:
            lines[index] = "\n"
    return "".join(lines)


def _navigation_text(path: Path) -> str:
    # 行内代码可以用作链接文字，但其中的链接示例和注释标记不参与导航。
    text = re.sub(
        r"(?<!`)(`+)(?!`)[^\n]*?(?<!`)\1(?!`)",
        lambda match: match.group().replace("[", " ").replace("<", " "),
        _markdown_body(path),
    )
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def _issue_anchors(text: str) -> Counter[str]:
    return Counter(re.findall(r"^#{1,6}[ \t]+(ISS-\d+)[ \t]*$", text, re.M))


def _issue_redirect_errors(text: str, archive: Counter[str]) -> list[str]:
    """Only index rows and archive redirects must retain their original ID."""
    errors = []
    indexed = Counter()
    entries = set()
    redirects = set()
    for section in re.split(r"^##[ \t]+", text, flags=re.M)[1:]:
        heading, _, body = section.partition("\n")
        heading = heading.strip()
        if heading == "问题索引":
            for line in body.splitlines():
                cell, separator, _ = line.lstrip().removeprefix("|").partition("|")
                label = re.search(r"\bISS-\d+\b", cell)
                if not separator or not label:
                    continue
                issue = label.group()
                indexed[issue] += 1
                expected = f"#{issue.lower()}"
                link = MARKDOWN_LINK.fullmatch(cell.strip())
                target = link.group(1) if link and not link.group().startswith("!") else None
                if target not in {expected, "issues.md" + expected, "./issues.md" + expected}:
                    errors.append(f"repairs/issues.md: {issue} index must link to {expected}")
        elif heading in {"当前问题", "已归档问题"}:
            for entry in re.split(r"^###[ \t]+", body, flags=re.M)[1:]:
                title, _, content = entry.partition("\n")
                issue = title.strip()
                if not re.fullmatch(r"ISS-\d+", issue):
                    continue
                entries.add(issue)
                if heading == "当前问题":
                    continue
                redirects.add(issue)
                expected = f"issues.archive.md#{issue.lower()}"
                targets = {
                    link.group(1).removeprefix("./") for link in MARKDOWN_LINK.finditer(content)
                    if not link.group().startswith("!")
                }
                if expected not in targets:
                    errors.append(f"repairs/issues.md: {issue} must link to {expected}")
    for issue in sorted(entries):
        if indexed[issue] != 1:
            errors.append(f"repairs/issues.md: expected one index row for {issue}")
    for issue in sorted(archive.keys() - redirects):
        errors.append(f"repairs/issues.md: missing redirect for archived {issue}")
    return errors


def link_errors(root: Path, path: Path) -> list[str]:
    errors = []
    text = _navigation_text(path)
    repository = root.resolve()
    current = path.resolve()
    issue_anchors: dict[Path, Counter[str]] = {}
    if current == repository / "repairs" / "issues.md":
        archive = current.with_name("issues.archive.md")
        if archive.is_file() and archive.resolve().is_relative_to(repository):
            issue_anchors[archive] = _issue_anchors(_navigation_text(archive))
        errors.extend(_issue_redirect_errors(text, issue_anchors.get(archive, Counter())))
    for target in MARKDOWN_LINK.findall(text):
        parsed = urlsplit(target.strip("<>"))
        if parsed.scheme or parsed.netloc:
            continue
        destination = (path.parent / unquote(parsed.path)).resolve() if parsed.path else current
        if not destination.is_relative_to(repository):
            errors.append(f"{path.relative_to(root)}: link escapes repository: {target}")
        elif not destination.exists():
            errors.append(f"{path.relative_to(root)}: broken link: {target}")
        elif (
            destination.parent == repository / "repairs"
            and destination.name in {"issues.md", "issues.archive.md"}
            and re.fullmatch(r"iss-\d+", parsed.fragment)
        ):
            # 原 ID 和归档链接都必须指向唯一的问题标题。正文示例不生成锚点。
            if destination not in issue_anchors:
                body = text if destination == current else _navigation_text(destination)
                issue_anchors[destination] = _issue_anchors(body)
            if issue_anchors[destination][parsed.fragment.upper()] != 1:
                errors.append(
                    f"{path.relative_to(root)}: missing or duplicate issue anchor: {target}"
                )
    return errors


def prose_errors(root: Path, path: Path) -> list[str]:
    """Detect obvious chat residue in long-lived docs, not legitimate prompts."""
    rel = path.relative_to(root)
    if path.name in {"AGENTS.md", "CLAUDE.md", "SKILL.md"}:
        return []
    if "templates" in rel.parts or "archive" in rel.parts:
        return []
    is_client_design = any(rel.is_relative_to(folder) for folder in CLIENT_DESIGN_DIRS)
    if rel.parts[0] != "docs" and not is_client_design and not (
        path.name == "README.md" and len(rel.parts) <= 2
    ):
        return []
    residue = re.compile(
        r"(?:我(?:会|将|已经|建议|帮你)|你(?:刚才|之前|提供的|指出的)"
        r"|按(?:照)?[你您]的(?:要求|反馈)|本轮(?:仅参考|修改|清理|补充)"
        r"|本次维护(?:范围|记录)|上一(?:版|轮)\s*PR"
        r"|(?:cite|filecite|memcite)|^\s*(?:User|Assistant|用户|助手)\s*[:：])"
    )
    errors = []
    for number, line in enumerate(_markdown_body(path).splitlines(), 1):
        if residue.search(line):
            errors.append(f"{rel}:{number}: conversation residue in long-lived documentation")
    return errors


def hygiene_errors(root: Path) -> list[str]:
    errors = []
    legacy = (
        "frontend-agent-template", "backend-agent-template", "company-lens", "ai-server",
        "examples/personal-bookkeeping", "scripts/ralph",
        ".codex/skills", "frontend/.codex", "frontend/.claude",
        "frontend/docs", "backend/docs", "ai-service/docs",
        "miniprogram/docs", "miniprogram/manager", "miniprogram/openspec",
        "miniprogram/.agents", "miniprogram/.codex", "miniprogram/.claude",
        "frontend/manager", "frontend/openspec", "backend/openspec", "ai-service/openspec",
        "docs/design/mobile", "docs/design/design-system", "docs/design/ui-spec.md",
    )
    for name in legacy:
        if (root / name).exists():
            errors.append(f"legacy or duplicate root reintroduced: {name}")
    changes = root / "openspec/changes"
    for archived in (changes / "archive").glob("*"):
        if archived.is_dir():
            change_id = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", archived.name)
            if (changes / change_id).exists():
                errors.append(f"archived change still present in active directory: {change_id}")
    skills = {}
    for folder in (".agents/skills", ".codex/skills", ".claude/skills"):
        for skill in (root / folder).glob("*/SKILL.md"):
            name = skill.parent.name
            if name in skills:
                errors.append(f"duplicate skill: {name}")
            skills[name] = skill
    stale = re.compile(
        r"(?<![\w/-])(?:docs/prd/|docs/frontend/|docs/backend/|app/core/deps\.py"
        r"|docs/design/(?:mobile/|design-system/|ui-spec\.md))"
    )
    for path in active_files(root):
        rel = path.relative_to(root)
        # Review records may intentionally name removed paths; execution guidance may not.
        is_client_design = any(rel.is_relative_to(folder) for folder in CLIENT_DESIGN_DIRS)
        if path.name in {"AGENTS.md", "CLAUDE.md", "SKILL.md"} or rel.is_relative_to("docs/engineering") or is_client_design:
            if stale.search(path.read_text()):
                errors.append(f"{rel}: stale execution-guidance path")
    return errors


def validate(root):
    errors = []
    for path in active_files(root):
        errors.extend(link_errors(root, path))
        errors.extend(prose_errors(root, path))
    entries = ["AGENTS.md", "frontend/AGENTS.md", "backend/AGENTS.md", "ai-service/AGENTS.md"]
    if (root / "miniprogram").exists():
        entries.append("miniprogram/AGENTS.md")
    for name in entries:
        path = root / name
        if not path.exists():
            errors.append(f"missing {name}")
        elif len(path.read_text().splitlines()) > 60:
            errors.append(f"{name}: routing entry exceeds 60 lines; move details into docs")
    errors.extend(hygiene_errors(root))
    return errors


def main():
    errors = validate(ROOT)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Documentation navigation, prose and traceability OK ({len(active_files(ROOT))} active Markdown files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
