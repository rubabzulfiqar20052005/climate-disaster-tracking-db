# app.py
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import pymysql
from config import DB_CONFIG

app = Flask(__name__)
CORS(app)

# ─── DB Connection ────────────────────────────────────────────
def get_db():
    return pymysql.connect(
        host=DB_CONFIG['host'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password'],
        database=DB_CONFIG['database'],
        charset=DB_CONFIG['charset'],
        cursorclass=pymysql.cursors.DictCursor
    )

# ─── PAGES ────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/events')
def events():
    return render_template('events.html')

@app.route('/pakistan')
def pakistan():
    return render_template('pakistan.html')

@app.route('/co2')
def co2():
    return render_template('co2.html')

@app.route('/glaciers')
def glaciers():
    return render_template('glaciers.html')

@app.route('/damage')
def damage():
    return render_template('damage.html')

@app.route('/relief')
def relief():
    return render_template('relief.html')

@app.route('/researchers')
def researchers():
    return render_template('researchers.html')

@app.route('/sql-runner')
def sql_runner():
    return render_template('sql_runner.html')

# ─── API: Dashboard Stats ──────────────────────────────────────
@app.route('/api/stats')
def api_stats():
    db = get_db()
    cur = db.cursor()
    stats = {}

    cur.execute("SELECT COUNT(*) AS total FROM Climate_Event")
    stats['total_events'] = cur.fetchone()['total']

    cur.execute("SELECT SUM(Fatality_Count) AS total FROM Climate_Event")
    stats['total_deaths'] = cur.fetchone()['total']

    cur.execute("SELECT COUNT(DISTINCT CountryID) AS total FROM Location")
    stats['total_countries'] = cur.fetchone()['total']

    cur.execute("SELECT COUNT(*) AS total FROM Relief_Operation")
    stats['total_operations'] = cur.fetchone()['total']

    cur.execute("SELECT COUNT(*) AS total FROM Researcher")
    stats['total_researchers'] = cur.fetchone()['total']

    cur.execute("SELECT COUNT(*) AS total FROM Glacier")
    stats['total_glaciers'] = cur.fetchone()['total']

    db.close()
    return jsonify(stats)

# ─── API: Events by Type (for pie chart) ──────────────────────
@app.route('/api/events-by-type')
def api_events_by_type():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT Event_Type, COUNT(*) AS count
        FROM Climate_Event
        GROUP BY Event_Type
        ORDER BY count DESC
    """)
    data = cur.fetchall()
    db.close()
    return jsonify(data)

# ─── API: Deaths by Continent (for bar chart) ─────────────────
@app.route('/api/deaths-by-continent')
def api_deaths_by_continent():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT co.Continent,
               SUM(ce.Fatality_Count) AS total_deaths
        FROM Climate_Event ce
        JOIN Location l  ON ce.LocationID = l.LocationID
        JOIN Country co  ON l.CountryID   = co.CountryID
        GROUP BY co.Continent
        ORDER BY total_deaths DESC
    """)
    data = cur.fetchall()
    db.close()
    return jsonify(data)

# ─── API: All Events ──────────────────────────────────────────
@app.route('/api/events')
def api_events():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT ce.EventID, ce.Event_Name, ce.Event_Type,
               ce.Start_Date, ce.Severity_Level,
               ce.Fatality_Count, ce.International_Aid,
               l.City, l.Country
        FROM Climate_Event ce
        JOIN Location l ON ce.LocationID = l.LocationID
        ORDER BY ce.Start_Date DESC
    """)
    data = cur.fetchall()
    # Convert date to string
    for row in data:
        if row['Start_Date']:
            row['Start_Date'] = str(row['Start_Date'])
    db.close()
    return jsonify(data)

# ─── API: Pakistan Events ─────────────────────────────────────
@app.route('/api/pakistan')
def api_pakistan():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT ce.Event_Name, ce.Event_Type, ce.Start_Date,
               ce.Severity_Level, ce.Fatality_Count,
               dr.Deaths, dr.Economic_Loss_PKR, l.City
        FROM Climate_Event ce
        JOIN Location l      ON ce.LocationID = l.LocationID
        JOIN Damage_Report dr ON ce.EventID   = dr.EventID
        WHERE l.Country = 'Pakistan'
        ORDER BY ce.Fatality_Count DESC
    """)
    data = cur.fetchall()
    for row in data:
        if row['Start_Date']:
            row['Start_Date'] = str(row['Start_Date'])
        if row['Economic_Loss_PKR']:
            row['Economic_Loss_PKR'] = float(row['Economic_Loss_PKR'])
    db.close()
    return jsonify(data)

# ─── API: CO2 Trends ──────────────────────────────────────────
@app.route('/api/co2')
def api_co2():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT co.Country_Name, em.Year, em.Emission_MT
        FROM CO2_Emission em
        JOIN Country co ON em.CountryID = co.CountryID
        WHERE co.Country_Name IN
              ('Pakistan','India','China','United States','Germany')
        ORDER BY em.Year, co.Country_Name
    """)
    data = cur.fetchall()
    for row in data:
        row['Year'] = int(row['Year'])
        row['Emission_MT'] = float(row['Emission_MT'])
    db.close()
    return jsonify(data)

# ─── API: Glaciers ────────────────────────────────────────────
@app.route('/api/glaciers')
def api_glaciers():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT Glacier_Name, Area_km2, Melt_Rate,
               Retreat_Rate_m_per_yr, GLOF_Risk, Last_Survey_Date
        FROM Glacier
        ORDER BY Melt_Rate DESC
    """)
    data = cur.fetchall()
    for row in data:
        for k in ['Area_km2','Melt_Rate','Retreat_Rate_m_per_yr']:
            if row[k]: row[k] = float(row[k])
        if row['Last_Survey_Date']:
            row['Last_Survey_Date'] = str(row['Last_Survey_Date'])
    db.close()
    return jsonify(data)

# ─── API: Top Damage ──────────────────────────────────────────
@app.route('/api/damage')
def api_damage():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT ce.Event_Name, ce.Event_Type,
               dr.Deaths, dr.Injuries, dr.Economic_Loss_PKR,
               l.Country
        FROM Damage_Report dr
        JOIN Climate_Event ce ON dr.EventID   = ce.EventID
        JOIN Location l       ON ce.LocationID = l.LocationID
        ORDER BY dr.Deaths DESC
        LIMIT 20
    """)
    data = cur.fetchall()
    for row in data:
        if row['Economic_Loss_PKR']:
            row['Economic_Loss_PKR'] = float(row['Economic_Loss_PKR'])
    db.close()
    return jsonify(data)

# ─── API: Relief Operations ───────────────────────────────────
@app.route('/api/relief')
def api_relief():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT ro.Op_Name, ro.Start_Date, ro.Status,
               ro.Budget_PKR, ce.Event_Name
        FROM Relief_Operation ro
        JOIN Climate_Event ce ON ro.EventID = ce.EventID
        ORDER BY ro.Start_Date DESC
    """)
    data = cur.fetchall()
    for row in data:
        if row['Start_Date']: row['Start_Date'] = str(row['Start_Date'])
        if row['Budget_PKR']: row['Budget_PKR'] = float(row['Budget_PKR'])
    db.close()
    return jsonify(data)

# ─── API: Researchers ─────────────────────────────────────────
@app.route('/api/researchers')
def api_researchers():
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT r.Name, r.Institution, r.Specialization,
               COUNT(rse.EventID) AS Events_Studied
        FROM Researcher r
        LEFT JOIN Researcher_Studies_Event rse
               ON r.ResearcherID = rse.ResearcherID
        GROUP BY r.ResearcherID
        ORDER BY Events_Studied DESC
    """)
    data = cur.fetchall()
    db.close()
    return jsonify(data)

# ─── API: SQL Runner ──────────────────────────────────────────
@app.route('/api/sql', methods=['POST'])
def api_sql():
    query = request.json.get('query', '').strip()

    # Safety: only SELECT allowed
    if not query.upper().startswith('SELECT'):
        return jsonify({
            'error': 'Only SELECT queries allowed in SQL Runner'
        }), 400

    try:
        db = get_db()
        cur = db.cursor()
        cur.execute(query)
        data = cur.fetchall()
        columns = [desc[0] for desc in cur.description]
        # Convert all values to string for safety
        rows = []
        for row in data:
            rows.append({k: str(v) if v is not None else 'NULL'
                         for k, v in row.items()})
        db.close()
        return jsonify({'columns': columns, 'rows': rows})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# ─── RUN ──────────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True, port=5000)