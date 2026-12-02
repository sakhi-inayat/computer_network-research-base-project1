# University Research Opportunity Portal

A small, beginner-friendly full-stack portal for posting and managing faculty research openings. It uses **Python/Flask** for the REST API, **SQLite** for persistent storage, and plain **HTML, CSS, and JavaScript** for the frontend. SQLite creates its database file automatically; there is no separate database server to install.

## What is included

- Create, list, view, edit, close/reopen, and delete opportunities.
- REST API input validation and useful HTTP status codes.
- Responsive interface served by the same Flask server.
- `schema.sql` database schema.
- `postman/Research-Opportunity-Portal.postman_collection.json` with the required API test sequence.
- `DEMO_SCRIPT.md` with a timed one-minute recording outline.

## Requirements

- Python 3.10 or newer
- Internet access when first opening the page if you want to load the optional Google Fonts; the app itself does not require internet access.

## Run the project

Open a terminal in this folder and run:

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

### Windows PowerShell

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser. The database is created automatically at `instance/opportunities.db` the first time the app runs. Keep the terminal/server running while using the portal.

To put the database somewhere else, set `DATABASE_PATH` to a file path before starting the server. For example:

```bash
DATABASE_PATH=./my-data/opportunities.db python app.py
```

## REST API

All request and response bodies use JSON. `application_deadline` uses `YYYY-MM-DD`; `status` is `Open` or `Closed`. The status may be omitted on creation and will default to `Open`.

| Method | Endpoint | Purpose | Success |
| --- | --- | --- | --- |
| `GET` | `/api/opportunities` | List all openings | `200 OK` |
| `POST` | `/api/opportunities` | Create an opening | `201 Created` |
| `GET` | `/api/opportunities/<id>` | Get one opening | `200 OK` |
| `PUT` | `/api/opportunities/<id>` | Update one or more fields | `200 OK` |
| `DELETE` | `/api/opportunities/<id>` | Delete an opening | `200 OK` |

Example create request:

```json
{
  "title": "AI for early disease detection",
  "description": "Explore machine-learning approaches for screening medical images.",
  "research_area": "Artificial Intelligence",
  "faculty_name": "Dr. Ayesha Khan",
  "department": "Computer Science",
  "required_skills": "Python, machine learning, data analysis",
  "available_positions": 2,
  "application_deadline": "2026-12-15",
  "status": "Open"
}
```

Missing/invalid fields and invalid JSON return `400 Bad Request`; an unknown opportunity ID returns `404 Not Found`; database errors return `500 Internal Server Error` and are logged by the server. For a quick health check, open `/api/opportunities` in a browser.

## Test with Postman

1. Import `postman/Research-Opportunity-Portal.postman_collection.json` into Postman.
2. Start the Flask server.
3. Run the requests in the provided order from the collection. They create three records and then demonstrate listing, lookup, edit, close, delete, the deleted-record `404`, and invalid-data `400`.
4. Keep the exported collection in your submission. Postman may update the collection when you run or re-export it; export the final copy if you want to include run history/configuration.

The collection targets `http://127.0.0.1:5000` and uses collection variables to pass created record IDs to later requests.

## GitHub and submission

Create a GitHub repository under your own account, add these project files, and include the repository URL here before submitting:

**GitHub repository:** https://github.com/sakhi-inayat/computer_network-research-base-project

Use meaningful commits during your work. Do not commit database files, passwords, API keys, tokens, or other private credentials. This project does not need secret credentials.

Before submission:

1. Replace the repository URL above with your own public/instructor-accessible GitHub URL.
2. Record your own demonstration video using the steps in `DEMO_SCRIPT.md` (keep it within one minute).
3. Put the video file or a shareable video link with the project.
4. Replace `P24_0000_NAME_CLASS` in the ZIP filename with your own details; do not submit using the placeholder name.

Example ZIP filename: `P24_0000_NAME_CLASS.zip`.

## Project files

```text
app.py                 Flask app and REST API
templates/index.html   Portal page
static/style.css       Page styling
static/app.js          Frontend/API interactions
schema.sql             Database table schema
postman/               Postman test collection
DEMO_SCRIPT.md         One-minute demo guide
```
