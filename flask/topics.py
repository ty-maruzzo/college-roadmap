"""Associate review items with supporting passages in the physics notes."""
from typing import NamedTuple

CATEGORY_NUMBER = 1
CATEGORY = "Physics Foundations"


class Topic(NamedTuple):
    title: str
    hours: int | None
    checked: bool
    subtopics: list[str]
    supporting: list
    code: str = ""
    group: str = ""
    links: tuple = ()
    courses: tuple = ()
    category: int = 1
    practice: str = ""


# The checklist supplies the order, names and hours. Match detailed notes by
# heading, narrowing by bullet prefix only where several nodes share a section.
ALGEBRA = "Algebraic reasoning"
GEOMETRY = "Analytic geometry (coordinate geometry)"
MODELING = "Mathematical modeling and Fermi estimation"

REFERENCES = {
    "Algebraic manipulation": [(ALGEBRA, ("Rearranging",))],
    "Simultaneous equations": [(ALGEBRA, ("Simultaneous",))],
    "Quadratic equations": [(ALGEBRA, ("Factoring",))],
    "Coordinate geometry": [(GEOMETRY, ("",))],
    "Graph interpretation": [(GEOMETRY, ("Slope", "Straight lines", "Relationship")),
                             ("Rates of change", ("",))],
    "Functions and proportionality": [("Precalculus and functions", ("",))],
    "Visual reasoning": [("Visual and spatial reasoning", ("",))],
    "Mathematical modeling": [(ALGEBRA, ("Recognizing",)), (MODELING, ("Mathematical modeling",))],
    "Problem-solving strategies": [("Mathematical problem-solving strategies", ("",)),
                                   ("Logical reasoning", ("",))],
    "Dimensional reasoning": [("Dimensional reasoning", ("",))],
    "Fermi estimation": [(MODELING, ("Fermi estimation",))],
    "Geometry and trigonometry": [("Geometry and trigonometry", ("",))],
}


def build_topics(sections, plan):
    topics = {}
    for number, (name, hours, checked) in enumerate(plan, 1):
        subtopics, supporting = [], []
        for heading, prefixes in REFERENCES.get(name, [(name, ("",))]):
            subsection = None
            for index, (kind, rows) in enumerate(sections.get(heading, [])):
                if kind == "heading":
                    subsection = rows[0]
                if heading == MODELING:
                    if subsection is None:
                        subtopics.extend(row for row in rows if row.startswith(prefixes))
                        continue
                    if name == "Mathematical modeling" and subsection != "Everyday examples":
                        continue
                if kind == "ul" and index == 0:
                    subtopics.extend(row for row in rows if row.startswith(prefixes))
                else:
                    if kind == "heading":
                        subtopics.extend(rows)
                    supporting.append((kind, rows))
        topics[number] = Topic(name, hours, checked, subtopics, supporting)
    return topics
