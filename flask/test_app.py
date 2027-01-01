import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlparse

from app import app, curriculum, render_map
from foundations import MATH_SOURCE, PHYSICS_SOURCE, PYTHON_SOURCE, ORIGINAL, SOURCE, read_notes


def payload(html):
    return json.loads(html.split('<script id="atlas-data" type="application/json">')[1].split('</script>')[0])


class RoadmapTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(app.config.update, app.config.copy())
        self.base = Path(temp.name)
        app.config.update(TESTING=True, DATABASE=self.base / "test.sqlite3")
        self.client = app.test_client()

    def test_count_and_codes(self):
        data = payload(self.client.get("/").text)
        rows = data["rows"]
        self.assertEqual(len(rows), 377)
        self.assertEqual(len({r["title"] for r in rows[:187]}), 187)
        self.assertEqual([r["id"] for r in rows], list(range(1, 378)))
        for letter, total in [('M',75), ('F',60), ('P',52)]:
            self.assertEqual(sorted(r["code"] for r in rows if r["code"][0] == letter),
                             [f"{letter}{n:02d}" for n in range(1, total+1)])
        self.assertEqual(rows[12]["code"], 'P01')
        self.assertEqual(rows[61]["code"], 'P50')
        # Freeze both the original 175 numeric routes and the appended release.
        expected = ['M01', 'M02', 'M03', 'M04', 'M05', 'M06',
                    'F01', 'F02', 'M07', 'F03', 'F04', 'M08']
        for prefix, first, last in [('P', 1, 50), ('M', 9, 65), ('F', 5, 60),
                                    ('M', 66, 75), ('P', 51, 52)]:
            expected.extend(f"{prefix}{i:02d}" for i in range(first, last + 1))
        self.assertEqual([row["code"] for row in rows[:187]], expected)
        self.assertEqual(rows[174]["title"], 'Special relativity')
        self.assertEqual(rows[186]["title"], 'Git and version control')

        cs = rows[187:277]
        self.assertEqual([r["code"] for r in cs], [f"CS{i:02d}" for i in range(1, 91)])
        self.assertEqual(len({r["group"] for r in cs}), 10)
        self.assertTrue(all(r["category"] == 2 and r["practice"] for r in cs))

    def test_linux_networking(self):
        rows = payload(self.client.get("/").text)["rows"][277:332]
        self.assertEqual([r["code"] for r in rows], [f"LN{i:02d}" for i in range(1, 56)])
        self.assertEqual(len({r["title"] for r in rows}), 55)
        self.assertEqual(len({r["group"] for r in rows}), 10)
        self.assertTrue(all(r["category"] == 3 and not r["practice"] for r in rows))
        providers = {urlparse(url).hostname for row in rows for url, _ in row["courses"]}
        self.assertEqual(providers, {"www.coursera.org", "pwn.college", "www.cisco.com"})
        self.assertEqual([row["code"] for row in rows if row["links"]],
                         ["LN16", "LN20", "LN24", "LN28", "LN50", "LN51", "LN52", "LN53", "LN54"])
        self.assertEqual(len(rows[0]["courses"]), 2)
        self.assertEqual(len(rows[2]["courses"]), 1)
        with self.client.get("/linux-and-networking.org") as response:
            self.assertIn("LN55", response.text)
            self.assertNotIn("Practice:", response.text)

    def test_software_development(self):
        rows = payload(self.client.get("/").text)["rows"][332:]
        self.assertEqual([r["code"] for r in rows], [f"WD{i:02d}" for i in range(1, 46)])
        self.assertEqual(len({r["title"] for r in rows}), 45)
        self.assertEqual(len({r["group"] for r in rows}), 12)
        self.assertTrue(all(r["category"] == 4 and r["practice"] for r in rows))
        self.assertTrue(all("API" in r["group"] for r in rows[17:23]))
        with self.client.get("/software-development.org") as response:
            self.assertIn("WD45", response.text)

    def test_resources(self):
        rows = payload(self.client.get("/").text)["rows"]
        for topic in rows:
            self.assertTrue(topic["courses"])
            if topic["category"] != 3:
                self.assertTrue(topic["links"] or topic["practice"])
            for url, title in topic["links"] + topic["courses"]:
                self.assertTrue(title.strip())
                self.assertEqual(urlparse(url).scheme, "https")
                self.assertTrue(urlparse(url).netloc)
            self.assertNotIn("task", topic)
        python = [r for r in rows if r["code"].startswith("P")]
        self.assertEqual(sum(len(r["links"]) for r in python), 104)
        self.assertEqual(len({url for r in python for url, _ in r["courses"]}), 12)

    def test_original_notes(self):
        topics, _, _ = curriculum()
        for i, (title, hours, _) in enumerate(read_notes()[1], 1):
            self.assertEqual(topics[i].title, title)
            self.assertEqual(topics[i].hours, hours)
            self.assertTrue(topics[i].subtopics)
        self.assertEqual(len(topics[4].subtopics), 5)
        page = payload(self.client.get("/topic/11").text)
        self.assertEqual(page["selected"], 11)
        self.assertIn("Gumballs in a jar", page["rows"][10]["supporting"])

    def test_sources(self):
        for name, src in [('physics-foundations',ORIGINAL),('physics-expanded',SOURCE),
                          ('python-for-ai',PYTHON_SOURCE),('math',MATH_SOURCE),('physics',PHYSICS_SOURCE)]:
            with self.client.get('/'+name+'.org') as response:
                self.assertEqual(response.data, src.read_bytes())

    def test_all_routes(self):
        for i in range(1,378):
            r = self.client.get(f"/topic/{i}")
            self.assertEqual(r.status_code, 200)
            self.assertEqual(payload(r.text)["selected"], i)

    def test_cross_session_progress(self):
        other = app.test_client()
        for n in [1,7,13,62,63,120,175,176,187,188,277,278,332,333,377]:
            response = self.client.post(f"/topic/{n}",data={"status":"done"},headers={"Accept":"application/json"})
            self.assertEqual(response.json["progress"][str(n)], "done")
        self.assertEqual(list(payload(other.get("/").text)["progress"].values()).count('done'),15)
        for mark in ("studying","new"):
            self.assertEqual(other.post("/topic/13",data={"status":mark}).status_code,303)
            self.assertEqual(payload(self.client.get("/").text)["progress"]["13"],mark)

    def test_live_org(self):
        source = self.base / "notes.org"
        with patch("foundations.SOURCE", source):
            source.write_text(SOURCE.read_text())
            self.client.post("/topic/1", data={"status":"done"})
            source.write_text(source.read_text().replace(
                "* Study roadmap [0/12]", "* Study roadmap [1/13]\n- [X] Extra item (1 hour)"))
            data = payload(self.client.get("/").text)
            self.assertEqual(data["rows"][0]["title"],"Extra item")
            self.assertEqual(data["progress"]["2"],"done")

    def test_preserve_draft(self):
        db = sqlite3.connect(app.config["DATABASE"])
        self.addCleanup(db.close)
        with db:
            db.execute("CREATE TABLE progress (id INTEGER PRIMARY KEY, status TEXT)")
            db.execute("INSERT INTO progress VALUES (1, 'done')")
        self.assertEqual(payload(self.client.get("/").text)["progress"]["1"],"new")
        self.client.post("/topic/1", data={"status":"studying"})
        self.assertEqual(db.execute("SELECT * FROM progress").fetchall(),[(1,"done")])

    def test_readiness(self):
        skill = "Rearrange equations without numerical values."
        self.assertEqual(self.client.get("/").text.count('name="skill"'),7)
        response = self.client.post("/topic/4", data={"action":"readiness","skill":skill})
        self.assertEqual(response.status_code,303)
        page = self.client.get("/").text
        self.assertIn("Readiness checklist · 1/7",page)
        self.assertIn(f'value="{skill}" checked',page)
        self.assertEqual(set(payload(page)["progress"].values()),{"new"})

    def test_demo_has_no_user_state(self):
        self.client.post("/topic/1", data={"status":"done"})
        with app.test_request_context("/"), patch("app.update_progress",side_effect=AssertionError):
            data = payload(render_map(demo=True))
        self.assertTrue(data["demo"])
        self.assertEqual(data["progress"],{})
        self.assertEqual(len(data["rows"]),377)
        demo = Path(__file__).with_name("atlas-demo.html").read_text(encoding="utf-8")
        self.assertEqual(payload(demo)["rows"], data["rows"])

    def test_invalid(self):
        for i in (0,378):
            self.assertEqual(self.client.post(f"/topic/{i}",data={"status":"done"}).status_code,404)
        self.assertEqual(self.client.post("/topic/1",data={"status":"bad"}).status_code,400)


if __name__ == "__main__":
    unittest.main()
