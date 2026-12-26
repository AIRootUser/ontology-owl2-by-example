"""Check bilingual navigation, topic targets and shared exercises without network access."""
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return path.read_text(encoding="utf-8")


def anchors(text):
    # The course uses explicit anchors for topics and plain headings for setup links.
    ids = set(re.findall(r'<a name="([^"]+)"', text))
    for title in re.findall(r'^#+ (.+)$', text, re.M):
        ids.add(re.sub(r'[^\w -]', '', title.lower()).replace(' ', '-'))
    return ids


def check_links():
    count = 0
    for path in [*ROOT.glob("*.md"), *ROOT.glob("docs/**/*.md"), *ROOT.glob("examples/**/*.md")]:
        for href in re.findall(r'\]\(([^ )]+)\)', read(path)):
            url = urlsplit(href)
            if url.scheme:
                continue
            target = path.parent / unquote(url.path) if url.path else path
            if not target.exists() or (url.fragment and unquote(url.fragment) not in anchors(read(target))):
                raise ValueError(f"{path.relative_to(ROOT)} has a broken link: {href}")
            count += 1
    return count


def check_protege_files():
    lab = ROOT / "examples" / "tool-library"
    desktop = ROOT / "examples" / "protege"
    combined = read(lab / "ontology.ttl") + "\n" + read(lab / "data.ttl")
    if read(desktop / "tool-library.ttl") != combined:
        raise ValueError("Rebuild the Protégé exercise from ontology.ttl and data.ttl")
    if read(desktop / "conflict.ttl") != combined + "\nlib:ladder lib:keptAt lib:drill .\n":
        raise ValueError("The Protégé conflict exercise should add only ladder keptAt drill")


def shared_examples(path, lang):
    text = read(path)
    # Localize the display only. Compare the rest of every command byte for byte.
    flag = " --lang " + ("zh" if lang == "zh-CN" else "en")

    def canonical(match):
        command = match.group()
        if not command.endswith(flag) or command.count(" --lang ") != 1:
            raise ValueError(f"Expected {flag.strip()} at the end of {command} in {path}")
        return command.removesuffix(flag)

    text = re.sub(r"^python examples/fulfillment/run\.py .+$", canonical, text, flags=re.M)
    return (re.findall(r'<a name="([^"]+)"', text),
            re.findall(r'!\[[^\]]*\]\(([^)]+)\)', text),
            re.findall(r'~~~(?:sparql|turtle|sh|sql|json|text|python)\n(.*?)\n~~~', text, re.S))


def check_edition(lang, other, home):
    folder = ROOT / "docs" / lang / "book"
    lessons = sorted(folder.glob("[0-9]*.md"))
    route = read(ROOT / home)
    toc = re.findall(r'^\| \[[^\]]+\]\(docs/[^/]+/book/([0-9][^#)]+\.md)\)', route, re.M)
    if not lessons or [p.name for p in lessons] != toc:
        raise ValueError(f"{home} should list each lesson in reading order")
    stages = re.split(r"^## (?:Stage [1-4]|第[一二三四]阶段) · ", route, flags=re.M)[1:]
    boundaries = [(1, 5), (6, 11), (12, 15), (16, 22)]
    if len(stages) != len(boundaries):
        raise ValueError(f"Expected four learning stages in {home}")
    for section, (first, last) in zip(stages, boundaries):
        expected = [name for name in toc if first <= int(name[:2]) <= last]
        if any(f"/book/{name})" not in section for name in expected):
            raise ValueError(f"Check the grouping of chapters {first}–{last} in {home}")
    for i, path in enumerate(lessons):
        text = read(path)
        if "```mermaid" not in text or "<details>" not in text or text.count("<details>") != text.count("</details>"):
            raise ValueError(f"Check diagram or folded answers in {path}")
        if f"../../{other}/book/{path.name}" not in text:
            raise ValueError(f"Missing language switch in {path}")
        footer = text.strip().splitlines()[-1]
        for j in (i - 1, i + 1):
            if 0 <= j < len(lessons) and f"({lessons[j].name})" not in footer:
                raise ValueError(f"Missing navigation from {path} to {lessons[j].name}")
    topic_map = read(folder / "coverage.md")
    rows = [line for line in topic_map.splitlines() if line.startswith("| [§")]
    if not rows or any("owl2-primer/#" not in row or ".md#p-" not in row for row in rows):
        raise ValueError(f"Each topic in {lang} needs both a Primer and a lesson anchor")
    guide = read(folder / "field-guide.md")
    sources = re.findall(r'\]\((https://github\.com/[^)]+)\)', guide)
    if not sources or any(not re.search(r'/blob/[0-9a-f]{40}/', url) for url in sources):
        raise ValueError(f"Pin the {lang} source readings to specific GitHub revisions")
    if f"../../{other}/book/field-guide.md" not in guide:
        raise ValueError(f"Missing language switch in the {lang} source guide")
    examples = {path.name: shared_examples(path, lang) for path in sorted(folder.glob("*.md"))}
    return examples, re.findall(r'\]\(([^)]+)\)', "\n".join(rows)), sources


if __name__ == "__main__":
    links = check_links()
    check_protege_files()
    en, en_map, en_sources = check_edition("en", "zh-CN", "README.md")
    zh, zh_map, zh_sources = check_edition("zh-CN", "en", "README.zh-CN.md")
    for name in en.keys() | zh.keys():
        if en.get(name) != zh.get(name):
            raise ValueError(f"Compare language editions of {name}: anchors, images or shared code differ")
    if en_map != zh_map:
        raise ValueError("Primer links or topic anchors differ across languages")
    if en_sources != zh_sources:
        raise ValueError("Source readings differ across languages")
    print(f"PASS {links} local links, bilingual navigation, examples, topic maps and {len(en_sources)} source readings")
