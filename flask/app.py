import sqlite3
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, send_file, url_for

from foundations import (WD_SOURCE, LN_SOURCE, CS_SOURCE, ORIGINAL, PYTHON_SOURCE, SOURCE, MATH_SOURCE, PHYSICS_SOURCE,
                         read_notes, read_python, read_subject)
from topics import CATEGORY, CATEGORY_NUMBER, Topic, build_topics

app = Flask(__name__)
app.config["DATABASE"] = Path(app.instance_path) / "progress.sqlite3"


@app.template_global()
def node_id(number):
    return f"C{CATEGORY_NUMBER}-{number:02d}"


def update_progress(topics, number, status, checks, completed):
    path = Path(app.config["DATABASE"])
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    try:
        with db:
            # Preserve the draft map's numeric progress table. Its IDs meant different things.
            db.execute("CREATE TABLE IF NOT EXISTS study_progress "
                       "(category INTEGER, title TEXT, status TEXT, PRIMARY KEY(category, title))")
            if status:
                db.execute("INSERT OR REPLACE INTO study_progress VALUES (?, ?, ?)",
                           (topics[number].category, topics[number].title, status))
            saved = {(category, title): state for category, title, state in db.execute(
                "SELECT category, title, status FROM study_progress WHERE category IN (1, 2, 3, 4)")}
            progress = {i: saved.get((topic.category, topic.title), "done" if topic.checked else "new")
                        for i, topic in topics.items()}
            titles = {topic.title for topic in topics.values()}
            previous = {title: state for (category, title), state in saved.items()
                        if category == 1 and state != "new" and title not in titles}
            db.execute("CREATE TABLE IF NOT EXISTS readiness "
                       "(category INTEGER, skill TEXT, checked INTEGER, PRIMARY KEY(category, skill))")
            if completed is not None:
                db.executemany("INSERT OR REPLACE INTO readiness VALUES (?, ?, ?)",
                               [(CATEGORY_NUMBER, skill, skill in completed) for skill in checks])
            stored = dict(db.execute("SELECT skill, checked FROM readiness WHERE category = ?",
                                     (CATEGORY_NUMBER,)))
            readiness = {skill: stored.get(skill, default) for skill, default in checks.items()}
            return progress, previous, readiness
    finally:
        db.close()


@app.get("/python-for-ai.org")
def python_notes():
    return send_file(PYTHON_SOURCE, as_attachment=True)


@app.get("/physics-foundations.org")
def original_notes():
    return send_file(ORIGINAL, as_attachment=True)


@app.get("/physics-expanded.org")
def physics_notes():
    return send_file(SOURCE, as_attachment=True)


@app.get("/math.org")
def math_notes():
    return send_file(MATH_SOURCE, as_attachment=True)


@app.get("/physics.org")
def physics_resources():
    return send_file(PHYSICS_SOURCE, as_attachment=True)


@app.get("/computer-science.org")
def computer_science_notes():
    return send_file(CS_SOURCE, as_attachment=True)


@app.get("/linux-and-networking.org")
def linux_networking_notes():
    return send_file(LN_SOURCE, as_attachment=True)


@app.get("/software-development.org")
def software_development_notes():
    return send_file(WD_SOURCE, as_attachment=True)


def curriculum():
    sections, plan = read_notes()
    topics = build_topics(sections, plan)
    # Match the first 12 by title so the original URLs, notes and marks survive.
    # Retain the original SQLite key for the expanded visual reasoning title.
    aliases = {"Visual and spatial reasoning": "Visual reasoning"}
    existing = {t.title: i for i, t in topics.items()}
    python = read_python()
    math = read_subject(MATH_SOURCE, "M")
    physics = read_subject(PHYSICS_SOURCE, "F")
    # Append releases in order. /topic/<id> and demo progress use these IDs,
    # while the browser sorts each subject by its independent code.
    for entries in (python[:50], math[:65], physics[:60],
                    math[65:75], python[50:52],
                    math[75:], python[52:], physics[60:]):
        for item in entries:
            title = aliases.get(item["title"], item["title"])
            i = existing.get(title, len(topics) + 1)
            base = topics.get(i, Topic(title, None, item["checked"], [], []))
            topics[i] = base._replace(code=item["code"], group=item["group"],
                                     links=tuple(item["links"]), courses=tuple(item["courses"]))
    for category, source, prefix in ((2, CS_SOURCE, "CS"), (3, LN_SOURCE, "LN"),
                                     (4, WD_SOURCE, "WD")):
        for item in read_subject(source, prefix):
            topics[len(topics) + 1] = Topic(
                item["title"], None, item["checked"], [], [], code=item["code"],
                group=item["group"], courses=tuple(item["courses"]), category=category,
                links=tuple(item["links"]), practice=item.get("practice", ""))
    checks = {skill: marked for kind, rows in sections.get("Readiness checklist", [])
              if kind == "checks" for skill, marked in rows}
    return topics, sections, checks


def map_data(topics):
    return [dict(id=i, category=t.category, practice=t.practice, code=t.code or node_id(i), group=t.group or "Study notes",
                 title="Visual and spatial reasoning" if t.code == "F01" else t.title,
                 hours=t.hours, links=t.links, courses=t.courses, notes=t.subtopics,
                 supporting=render_template("blocks.html", blocks=t.supporting) if t.supporting else "")
            for i, t in topics.items()]


def render_map(number=None, demo=False):
    topics, sections, checks = curriculum()
    if number is not None and number not in topics:
        abort(404)
    status = completed = None
    if demo:
        progress, previous, readiness = {}, {}, checks
    else:
        if request.method == "POST":
            if request.form.get("action") == "readiness":
                completed = set(request.form.getlist("skill"))
                if not completed.issubset(checks):
                    abort(400)
            else:
                status = request.form.get("status")
                if status not in ("new", "studying", "done"):
                    abort(400)
        progress, previous, readiness = update_progress(topics, number, status, checks, completed)
        if request.method == "POST":
            if request.headers.get("Accept") == "application/json":
                return dict(progress=progress, readiness=readiness)
            return redirect(url_for("roadmap", number=number,
                                    _anchor="readiness" if completed is not None else "lesson"), code=303)
    return render_template("index.html", category=CATEGORY, category_number=CATEGORY_NUMBER,
                           rows=map_data(topics), selected=number, demo=demo, progress=progress,
                           previous=previous, readiness=readiness, sections=sections)


@app.get("/", defaults={"number": None})
@app.route("/topic/<int:number>", methods=["GET", "POST"])
def roadmap(number):
    return render_map(number)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050)
