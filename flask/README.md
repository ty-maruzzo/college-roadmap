# Atlas · Physics Foundations, Computer Science, Linux and Networking, Software Development

Open atlas-demo.html in a browser for an independent demo. It starts with
empty progress and saves in that browser where storage is available.
Course and reading links need an internet connection. Some course providers
may require sign-in or payment.

## Flask

From the folder containing app.py, with Python 3.10+ and venv installed, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python test_app.py
.venv/bin/python app.py
```

Open http://127.0.0.1:5050/ on the host. Select a subject, choose a section,
then select a node to see concepts and courses. Search spans all subjects.
Select New, Studying or Complete to update the main node. Use a URL fragment
such as #P31, #M61 or #F12 to open a specific topic.

All Flask clients share instance/progress.sqlite3. Reload to see changes
from another device. The development server listens on loopback. Use a private
deployment with access controls before enabling remote use. Anyone with access
can change the shared record.

## Content

The app reads all four category folders on each request. C2 contains 90 Computer Science topics in ten sections, with exercises and section readings. Open #CS01 through #CS90 or /topic/188 through /topic/277.

C3 adds 55 Linux and Networking topics in ten sections with reading links.
Open #LN01 through #LN55 or /topic/278 through /topic/332. Download the
checklist at /linux-and-networking.org.

C4 adds 45 Software Development topics in 12 sections with practice and readings.
Open #WD01 through #WD45 or /topic/333 through /topic/377. Download the
checklist at /software-development.org. Atlas now contains 377 topics.
Use a practice copy and synthetic data for the API exercises in WD12 and WD18–23.

C1 has 187 main topics across three subject views. Python has 52 nodes,
mathematics 75 and physics 60. Each subject has its own short codes.
Section headings group related courses. In C3, an indented `- Course` supplies a source for one topic. Other indented links are resource
subnodes. Clicking a resource does not mark the parent node complete.

The 12 entries in physics-expanded.org match eight mathematics and four physics
nodes by title. They keep the original notes and first 12 URLs. The 31 hours
and seven readiness checks cover only this original material. Python retains
URLs 13–62. The 57 additional mathematics topics and 56 additional physics
topics follow these. The next 12 routes extend the curriculum without
changing the first 175 URLs or the browser demo’s saved progress.
M66–M75 use /topic/176 through /topic/185. P51 and P52 use /topic/186
and /topic/187. Review M66–M74 alongside the earlier algebra and geometry
units, M75 before P51, and P52 when starting a Python project.

Flask progress is stored by category and title. The earlier
12-node preview is kept as nodes.svg for the historical logs.

The workspace links to the two original physics files. The ZIP contains copies.
To regenerate the browser demo after editing the sources, run

```sh
.venv/bin/python export_demo.py atlas-demo.html
```
