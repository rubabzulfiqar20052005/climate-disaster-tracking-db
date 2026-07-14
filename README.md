# Climate Disaster DB — Analytics Dashboard

A Flask + MySQL web dashboard for exploring **Climate_Disaster_DB**, a relational database of global climate disasters (1950–2024) covering floods, cyclones, droughts, heat waves, glaciers, CO2 emissions, damage reports, relief operations, and research studies.

Built as part of the Advanced DBMS (ADBMS) course project — 22 tables, 80+ real climate events across 45+ countries, with advanced SQL features (joins, window functions, subqueries, views, indexes, stored procedures, and transactions) powering a live 9-page dashboard.

---

## Features

- **Home** — key stats (total events, deaths, countries, relief operations, researchers, glaciers) + charts (events by type, deaths by continent)
- **Events** — full climate event log with type, severity, fatality count, and international aid status
- **Pakistan** — dedicated view of Pakistan-specific disasters with economic loss figures
- **CO2** — CO2 emission trends over time for major emitting countries (Pakistan, India, China, USA, Germany)
- **Glaciers** — glacier area, melt rate, retreat rate, and GLOF (Glacial Lake Outburst Flood) risk levels
- **Damage** — top 20 deadliest events ranked by casualties and economic loss
- **Relief** — relief operations, budgets, and status linked to specific disasters
- **Researchers** — researcher profiles and how many events each has studied
- **SQL Runner** — a safe, read-only SQL console (SELECT-only) to run custom queries directly against the database from the browser

---

## Tech Stack

| Layer     | Technology                          |
|-----------|--------------------------------------|
| Backend   | Python 3, Flask, Flask-CORS          |
| Database  | MySQL 8.0 (via PyMySQL)              |
| Frontend  | Bootstrap 5, Font Awesome, Chart.js  |
| Templating| Jinja2 (Flask templates)             |

---

## Project Structure

```
Dashboard/
├── app.py                  # Flask app: routes + REST API endpoints
├── config.py                # Database connection settings
├── requirement.txt           # Python dependencies
└── templates/
    ├── base.html             # Shared layout, navbar, styling
    ├── index.html            # Home / overview page
    ├── events.html           # All climate events
    ├── pakistan.html         # Pakistan-specific disasters
    ├── co2.html              # CO2 emission trends
    ├── glaciers.html         # Glacier melt & GLOF risk data
    ├── damage.html           # Top damage/casualty report
    ├── relief.html           # Relief operations
    ├── researchers.html      # Researcher contributions
    └── sql_runner.html       # Interactive SQL query console
```

---

## Database Schema (Highlights)

The dashboard sits on top of **Climate_Disaster_DB**, which includes:

- **Core entities:** `Country`, `Location`, `Climate_Event`, `Weather_Station`
- **Climate data:** `Temperature_Record`, `CO2_Emission`, `Glacier`, `Satellite_Observation`, `Air_Quality_Record`
- **Impact data:** `Damage_Report`, `Victim`, `Flood_Record`, `Drought_Record`, `Early_Warning_Alert`
- **Response entities:** `Relief_Operation`, `NGO`, `Rescue_Team`, `Conducts` (junction table)
- **Research entities:** `Researcher`, `Researcher_Studies_Event`, `Policy`, `Historical_Record`

Advanced SQL implemented alongside the schema:
- Sort-merge joins across `Climate_Event` ↔ `Damage_Report` and multi-table chains
- Window functions (`RANK`, `DENSE_RANK`, `ROW_NUMBER`, `LAG`, `LEAD`, moving averages)
- Correlated & non-correlated subqueries, `EXISTS` / `NOT EXISTS`
- 3 views: `Pakistan_Disasters`, `CO2_Trend_By_Country`, `High_Risk_Event_Zones`
- 11 indexes on high-traffic columns (event type, date, severity, location, CO2 year/country, damage, air quality)
- Stored procedures: `GetDisastersByYear`, `GetCountryStats`, `GetEventsBySeverity`
- Transactions demonstrating atomicity (multi-insert commits) and rollback
- Row-level locking demos (`LOCK IN SHARE MODE`, `FOR UPDATE`)
- Role-based access control (`viewer_user` with `SELECT`-only `GRANT`)

---

## Setup & Installation

### 1. Prerequisites
- Python 3.9+
- MySQL Server 8.0+

### 2. Clone / Extract the Project
```bash
cd Dashboard
```

### 3. Install Dependencies
```bash
pip install -r requirement.txt
```

### 4. Set Up the Database
Run your `Climate_Disaster_DB` SQL script (schema + data) in MySQL:
```bash
mysql -u root -p < Climate_Disaster_DB.sql
```

### 5. Configure Database Connection
Edit `config.py` with your local MySQL credentials:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password_here',
    'database': 'Climate_Disaster_DB',
    'charset': 'utf8mb4'
}
```
> ⚠️ **Security note:** Avoid committing real passwords to version control. For submission/sharing, consider moving credentials to an environment variable (e.g. via `python-dotenv`) instead of hardcoding them in `config.py`.

### 6. Run the App
```bash
python app.py
```
The dashboard will be available at **http://localhost:5000**

---

## API Endpoints

| Endpoint                    | Method | Description                                   |
|------------------------------|--------|------------------------------------------------|
| `/api/stats`                 | GET    | Overall summary stats                          |
| `/api/events-by-type`        | GET    | Event counts grouped by type (pie chart)        |
| `/api/deaths-by-continent`   | GET    | Total deaths grouped by continent (bar chart)   |
| `/api/events`                | GET    | Full list of climate events                     |
| `/api/pakistan`               | GET    | Pakistan-specific disaster records              |
| `/api/co2`                    | GET    | CO2 emission trends for major countries         |
| `/api/glaciers`               | GET    | Glacier stats sorted by melt rate               |
| `/api/damage`                 | GET    | Top 20 deadliest events                         |
| `/api/relief`                 | GET    | Relief operations and budgets                   |
| `/api/researchers`            | GET    | Researchers and events studied                  |
| `/api/sql`                    | POST   | Run a custom **SELECT-only** query (`{ "query": "..." }`) |

---

## Notes

- The `/api/sql` endpoint enforces a `SELECT`-only restriction as a basic safety guard for the in-browser SQL runner — it is not a substitute for full input sanitization in a production environment.
- All dates and decimal fields are converted to JSON-safe strings/floats before being returned by the API.

---

## Author

Built by **Rubab** — BSCS, University of Narowal — as part of the Advanced Database Management Systems (ADBMS) course project.
