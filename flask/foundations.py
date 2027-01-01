"""Read the headings, lists, tables and study plan used in the physics notes."""
import re
from pathlib import Path

DIRECTORY = Path(__file__).parent / "01-foundations-for-physics"
SOURCE = DIRECTORY / "physics-expanded.org"
ORIGINAL = DIRECTORY / "physics_foundations.org"


def read_notes():
    sections = {}
    plan = []
    for line in SOURCE.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#+"):
            continue
        if line.startswith("* "):
            title = re.sub(r" \[\d+/\d+\]$", "", line[2:])
            blocks = sections[title] = []
            continue
        item = re.fullmatch(r"- \[([ Xx])\] (.+) \((\d+) hours?\)", line)
        if item and title == "Study roadmap":
            mark, name, hours = item.groups()
            plan.append((name, int(hours), mark.lower() == "x"))
            continue
        line = line.replace(r"\(", "").replace(r"\)", "").replace(r"\frac{1}{2}", "½").replace("^2", "²")
        if line.startswith("|-"):
            continue
        check = re.fullmatch(r"- \[([ Xx])\] (.+)", line)
        if check and title == "Readiness checklist":
            kind, value = "checks", (check[2], check[1].lower() == "x")
        elif line.startswith("|"):
            kind, value = "table", [cell.strip() for cell in line.strip("|").split("|")]
        elif line.startswith("** "):
            kind, value = "heading", line[3:]
        elif line.startswith("- "):
            kind, value = "ul", line[2:]
        elif re.match(r"^\d+\. ", line):
            kind, value = "ol", line.split(". ", 1)[1]
        else:
            kind, value = "p", line
        if not blocks or blocks[-1][0] != kind:
            blocks.append((kind, []))
        blocks[-1][1].append(value)
    return sections, plan


WD_SOURCE = DIRECTORY.parent / "04-software-development" / "software-development.org"
LN_SOURCE = DIRECTORY.parent / "03-linux-and-networking" / "linux-and-networking.org"
CS_SOURCE = DIRECTORY.parent / "02-computer-science" / "computer-science.org"
PYTHON_SOURCE = DIRECTORY / "python-for-ai.org"
MATH_SOURCE = DIRECTORY / "math.org"
PHYSICS_SOURCE = DIRECTORY / "physics.org"


def read_subject(path, prefix):
    """Each heading scopes its course links. Indented links belong to one node."""
    group = None
    items = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("* "):
            group = line[2:]
            courses = []
        elif match := re.fullmatch(r"- (?:Coursera|Course) \[\[(https://[^\]]+)\]\[([^\]]+)\]\]", line):
            courses.append(match.groups())
        elif line.startswith("- "):
            match = re.fullmatch(r"- \[([ Xx])\] ((?:[PMF]|CS|LN|WD)\d+) (.+)", line)
            if not group or not match or match[2] != f"{prefix}{len(items) + 1:02d}":
                raise ValueError(f"Invalid checklist entry in {path.name}: {line}")
            items.append(dict(group=group, code=match[2], title=match[3],
                              checked=match[1].lower() == "x", courses=courses.copy(), links=[]))
        elif line.startswith("  Practice: "):
            items[-1]["practice"] = line.removeprefix("  Practice: ")
        elif line.startswith("  - "):
            link = re.fullmatch(r"  - (Course )?\[\[(https://[^\]]+)\]\[([^\]]+)\]\]", line)
            if not items or not link or items[-1]["group"] != group:
                raise ValueError(f"Invalid subnode in {path.name}: {line}")
            items[-1]["courses" if link[1] else "links"].append((link[2], link[3]))
    return items


def read_python():
    return read_subject(PYTHON_SOURCE, "P")
