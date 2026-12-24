# BotBrain - Campus Navigator

BotBrain finds walking routes on the Chanakya University campus. It runs BFS, DFS, UCS and A*, all written by hand,
and shows step by step how each one searches. You can use the form, click the map, or ask the chatbot in English,
Hindi or Kannada.

![A route from the Library to the Canteen](docs/screenshots/route.png)

## Setup

Needs Python 3.10 or newer.

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000`. Do not open `index.html` directly: the page needs the server.

Two settings are optional. Copy `.env.example` to `.env` to use them. Never share or upload `.env`.

| Setting | What it does |
|---|---|
| `GEMINI_API_KEY` | Helps work out what a message means when the offline rules cannot. It never writes replies, routes or distances |
| `PUBLIC_URL` | The app's address once it is online. QR codes made on `localhost` only work on that computer |

## Features

- Total distance, walking time and building details for every route
- Step-by-step view of each search, and all four algorithms compared side by side
- Trips with up to four stops on the way, and other ways to walk with their extra distance
- Closed paths, chosen from a list or on the map, with the route updated straight away
- Shortest or fastest route. Step-free is built but switched off until we know which paths have steps
- Click a building to see if it is open, its timings, what is there and nearby paths
- If the destination is closed, the nearest open building of the same kind
- The nearest food, medical help and other needs, by walking distance
- Share links, and a QR code for each building that opens the app with that building as the start
- Typing or voice, light and dark mode, keyboard and phone support

## Screenshots

| Building details | Watching A* search |
|---|---|
| ![Canteen details on the map](docs/screenshots/building.png) | ![The A* search, step 5 of 8](docs/screenshots/visualiser.png) |

| Comparing algorithms | A closed path, in dark mode |
|---|---|
| ![Table and bars for four algorithms](docs/screenshots/compare.png) | ![The route goes around a closed path](docs/screenshots/closed-path.png) |

| Chat with a typing mistake and a stop | Chat in Hindi |
|---|---|
| <img src="docs/screenshots/chat-phone.png" alt="Chat on a phone" width="300"> | <img src="docs/screenshots/hindi-phone.png" alt="Hindi chat on a phone" width="300"> |

## Architecture

Each part only uses the parts below it. A test checks that this stays true.

```
 Browser     index.html + js/        draws the page, never works out a route
    |
    |  JSON over HTTP
    v
 API         app.py                  checks every request
    |
    +------> chatbot.py              message -> meaning -> check -> reply
    |          |-- understand.py       intent and places, offline
    |          |-- languages.py        Hindi and Kannada words -> English keywords
    |          |-- llm.py              optional, only helps with meaning
    v          v
 Planner     planner.py              stops, closed paths, route type, nearest place
    v
 Search      algorithms.py           BFS, DFS, UCS, A*, other routes
    v
 Data        campus_data.py          buildings, paths, hours: the only source of facts
```

| File | Job |
|---|---|
| `backend/campus_data.py` | Buildings, paths, hours and nicknames. Missing data is marked TODO |
| `backend/algorithms.py` | BFS, DFS, UCS and A*, plus other routes (Yen's method) |
| `backend/planner.py` | Trips with stops, closed paths, route types, nearest place, closed buildings |
| `backend/understand.py` | Turns a message into an intent and places (typos, nicknames) |
| `backend/languages.py` | Turns Hindi and Kannada words into English keywords |
| `backend/chatbot.py` | Asks for what is missing, runs the planner, builds the reply |
| `backend/messages.py` | Every sentence the server can say, in three languages |
| `backend/llm.py` | Optional Gemini help with understanding only |
| `backend/qr.py` | QR code maker, written by hand |
| `backend/app.py` | Web API |
| `frontend/index.html`, `style.css` | Page layout, colours, light and dark themes |
| `frontend/js/app.js` | Connects everything: tabs, mobile sheet, current route |
| `frontend/js/trip.js` | Trip form, closed paths, share links |
| `frontend/js/map.js` | Map, buildings, paths, one-way arrows, highlighted route |
| `frontend/js/cards.js` | Building details, route result, QR window |
| `frontend/js/visualiser.js`, `compare.js` | Step-by-step view; comparison table and bars |
| `frontend/js/chat.js`, `voice.js` | Chat messages and buttons; voice input |
| `frontend/js/i18n.js`, `ui.js` | Page text in three languages; shared helpers |
| `tests/` | See [Tests](#tests) |

### Why these data structures

| Structure | Used for | Why |
|---|---|---|
| Dictionary of dictionaries | The campus graph | Finds a place's neighbours or a path's length at once. A one-way path is stored in one direction only |
| Queue (`deque`) | BFS | First in, first out visits places level by level |
| Stack (list) | DFS | Last in, first out follows one branch to its end |
| Priority queue (`heapq`) | UCS and A* | Always gives the cheapest place next, in O(log n) |
| Set | Visited places | "Seen already?" takes the same time however many places there are |
| Dictionary of parents | Rebuilding the path | Each place remembers only the one before it |

### The A* heuristic

A* adds the straight-line (Euclidean) distance to the goal. It is only sure to find the best route if that estimate is
never too long. Six path lengths in our data are shorter than the straight line, so the estimate is shrunk by the worst
ratio. Once those paths are measured again it returns to the plain straight line by itself.

## Examples

The three standard trips (metres, and places explored in brackets):

| Trip | BFS | DFS | UCS | A* |
|---|---|---|---|---|
| Main Hostel to Library | 580 (8) | 670 (6) | 580 (7) | 580 (6) |
| Main Gate to Sports Ground | 1320 (11) | 1320 (10) | 1320 (11) | 1320 (11) |
| Medical Center to Main Hostel | 180 (4) | 330 (10) | 180 (4) | 180 (3) |

UCS and A* always find the shortest route. DFS sometimes takes a longer one.

Things to ask the chatbot:

- `hostel to libary` (typing mistakes are fine), then `show it with BFS`, `another route`, `and the way back?`
- `hostel to library then canteen`
- `I'm hungry`, or `is the canteen open at 10pm`
- `compare all the algorithms`
- `हॉस्टल से लाइब्रेरी का रास्ता` or `ಹಾಸ್ಟೆಲ್‌ನಿಂದ ಲೈಬ್ರರಿಗೆ ದಾರಿ`

The API uses the same names as the share links:

```
/find_path?start=Main Hostel&via=Library&goal=Canteen&algo=BFS
/find_path?start=Library&goal=Canteen&blocked=Academic Block C|Canteen
/compare?start=Main Hostel&goal=Library
/nearest?start=Library&need=food
```

`algo` is `BFS`, `DFS`, `UCS` or `A*`, `prefer` is `shortest` or `fastest`, and `lang` is `en`, `hi` or `kn`.

### Changing the campus

Edit only `backend/campus_data.py`. A path can be one-way, have its own walking speed, or be marked step-free:

```python
("Main Gate", "Admin Block", 320, {"one_way": True, "speed": 1.2, "step_free": True}),
```

These values are only an example. Enter real measurements, then run the tests.

## Tests

```bash
pip install pytest
python -m pytest tests
```

| File | What it checks |
|---|---|
| `test_algorithms.py` | Every pair of places against an independent method, one-way paths, unreachable places, same start and end, UCS = A*, visiting order worked out by hand |
| `test_planner.py` | Stops, closed paths, step-free, nearest place, closed buildings |
| `test_chatbot.py`, `test_languages.py` | 50 sample questions, bad input, Hindi and Kannada |
| `test_api.py` | Every pair with every algorithm through the web API, and strange requests |
| `test_campus_data.py` | The campus facts fit together, and opening hours |
| `test_project_rules.py` | Hand-written search, separate modules, no key on the page, share links, no missing page text |

One share-link test needs Node.js and is skipped without it. The app itself does not use Node.js.

## Known limitations

**Campus data**

- 11 locations. Academic Block A and Student Center have no data yet.
- Six path lengths are shorter than the straight line between their ends, so they need measuring again.
- No one-way paths, walking speeds or steps are in the data yet. The code supports all three, but until then fastest
  matches shortest and step-free is switched off.
- Opening hours need checking, because older documents disagree.
- The map has one loop, so there is at most one other way for any trip.

**App**

- The map needs the internet: Leaflet (the only frontend library) and the map pictures from OpenStreetMap and Esri.
  Routes, the step-by-step view, comparison and chat work without it.
- Paths are drawn as straight lines between buildings, so they do not follow the real footpaths.
- Stops are visited in the order you give. The app does not look for a better order.
- The chatbot cannot avoid a named place. Close a path on the map instead.
- Voice input depends on the browser, which may send the sound to its own speech service.
- Building names, services and hours stay in English. The Hindi and Kannada text needs a native speaker's check.

Assignment documents are in `docs/`.
