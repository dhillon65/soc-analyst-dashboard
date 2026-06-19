from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    jsonify,
    send_file,
    session,
    flash
)

import sqlite3
import os
import json
import random
import pandas as pd

from datetime import datetime

from config import *

app = Flask(__name__)
app.secret_key = SECRET_KEY


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# =====================================================
# DATABASE INITIALIZATION
# =====================================================

def initialize_database():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        alert_id TEXT,
        source_ip TEXT,
        event_type TEXT,
        severity TEXT,
        status TEXT,
        timestamp TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS incidents(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        incident_name TEXT,
        assigned_to TEXT,
        status TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS iocs(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ioc_type TEXT,
        value TEXT,
        threat_level TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS mitre_attack(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        technique_id TEXT,
        technique_name TEXT,
        tactic TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS analyst_notes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        alert_id TEXT,
        note TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()


# =====================================================
# LOAD SAMPLE DATA
# =====================================================

def seed_data():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM alerts")

    if cursor.fetchone()[0] > 0:
        conn.close()
        return

    # Alerts

    with open("data/alerts.json", "r") as f:
        alerts = json.load(f)

    for alert in alerts:

        cursor.execute("""
        INSERT INTO alerts(
            alert_id,
            source_ip,
            event_type,
            severity,
            status,
            timestamp
        )
        VALUES(?,?,?,?,?,?)
        """,
        (
            alert["alert_id"],
            alert["source_ip"],
            alert["event_type"],
            alert["severity"],
            alert["status"],
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

    # IOCs

    with open("data/iocs.json", "r") as f:
        iocs = json.load(f)

    for ioc in iocs:

        cursor.execute("""
        INSERT INTO iocs(
            ioc_type,
            value,
            threat_level
        )
        VALUES(?,?,?)
        """,
        (
            ioc["ioc_type"],
            ioc["value"],
            ioc["threat_level"]
        ))

    # MITRE ATT&CK

    with open("data/mitre_attack.json", "r") as f:
        mitre = json.load(f)

    for item in mitre:

        cursor.execute("""
        INSERT INTO mitre_attack(
            technique_id,
            technique_name,
            tactic
        )
        VALUES(?,?,?)
        """,
        (
            item["technique_id"],
            item["technique_name"],
            item["tactic"]
        ))

    # Sample Incidents

    cursor.execute("""
    INSERT INTO incidents(
        incident_name,
        assigned_to,
        status
    )
    VALUES(
        'Credential Theft',
        'SOC Analyst',
        'Open'
    )
    """)

    cursor.execute("""
    INSERT INTO incidents(
        incident_name,
        assigned_to,
        status
    )
    VALUES(
        'Ransomware Investigation',
        'Blue Team',
        'Investigating'
    )
    """)

    conn.commit()
    conn.close()


# =====================================================
# LOGIN
# =====================================================

USERS = {
    "soc_admin": "admin123",
    "analyst1": "analyst123",
    "analyst2": "analyst123"
}


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username in USERS and USERS[username] == password:

            session["user"] = username

            return redirect(url_for("dashboard"))

        flash("Invalid Credentials")

    return render_template("login.html")


@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# =====================================================
# DASHBOARD
# =====================================================

@app.route("/")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    alerts = conn.execute(
        "SELECT * FROM alerts ORDER BY id DESC"
    ).fetchall()

    incidents = conn.execute(
        "SELECT * FROM incidents"
    ).fetchall()

    iocs = conn.execute(
        "SELECT * FROM iocs"
    ).fetchall()

    critical = conn.execute(
        "SELECT COUNT(*) FROM alerts WHERE severity='Critical'"
    ).fetchone()[0]

    high = conn.execute(
        "SELECT COUNT(*) FROM alerts WHERE severity='High'"
    ).fetchone()[0]

    medium = conn.execute(
        "SELECT COUNT(*) FROM alerts WHERE severity='Medium'"
    ).fetchone()[0]

    low = conn.execute(
        "SELECT COUNT(*) FROM alerts WHERE severity='Low'"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        alerts=alerts,
        incidents=incidents,
        iocs=iocs,
        critical=critical,
        high=high,
        medium=medium,
        low=low
    )


# =====================================================
# INCIDENT MANAGEMENT
# =====================================================

@app.route("/incidents")
def incidents():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    incidents = conn.execute("""
        SELECT * FROM incidents
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "incidents.html",
        incidents=incidents
    )


@app.route("/update_incident/<int:incident_id>",
           methods=["POST"])
def update_incident(incident_id):

    status = request.form["status"]

    conn = get_db_connection()

    conn.execute("""
        UPDATE incidents
        SET status=?
        WHERE id=?
    """, (status, incident_id))

    conn.commit()
    conn.close()

    return redirect(url_for("incidents"))


# =====================================================
# IOC DATABASE
# =====================================================

@app.route("/iocs")
def iocs():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    iocs = conn.execute("""
        SELECT *
        FROM iocs
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "iocs.html",
        iocs=iocs
    )


@app.route("/add_ioc", methods=["POST"])
def add_ioc():

    ioc_type = request.form["ioc_type"]
    value = request.form["value"]
    threat_level = request.form["threat_level"]

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO iocs(
            ioc_type,
            value,
            threat_level
        )
        VALUES(?,?,?)
    """, (
        ioc_type,
        value,
        threat_level
    ))

    conn.commit()
    conn.close()

    flash("IOC Added Successfully")

    return redirect(url_for("iocs"))


@app.route("/delete_ioc/<int:ioc_id>")
def delete_ioc(ioc_id):

    conn = get_db_connection()

    conn.execute("""
        DELETE FROM iocs
        WHERE id=?
    """, (ioc_id,))

    conn.commit()
    conn.close()

    flash("IOC Deleted")

    return redirect(url_for("iocs"))


# =====================================================
# THREAT INTELLIGENCE PAGE
# =====================================================

@app.route("/threat_intelligence")
def threat_intelligence():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    iocs = conn.execute("""
        SELECT *
        FROM iocs
        ORDER BY threat_level DESC
    """).fetchall()

    conn.close()

    return render_template(
        "threat_intelligence.html",
        iocs=iocs
    )


# =====================================================
# MITRE ATT&CK PAGE
# =====================================================

@app.route("/mitre_attack")
def mitre_attack():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    techniques = conn.execute("""
        SELECT *
        FROM mitre_attack
        ORDER BY technique_id
    """).fetchall()

    conn.close()

    return render_template(
        "mitre_attack.html",
        techniques=techniques
    )


# =====================================================
# ANALYST NOTES
# =====================================================

@app.route("/analyst_notes")
def analyst_notes():

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    notes = conn.execute("""
        SELECT *
        FROM analyst_notes
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "analyst_notes.html",
        notes=notes
    )


@app.route("/add_note", methods=["POST"])
def add_note():

    alert_id = request.form["alert_id"]
    note = request.form["note"]

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO analyst_notes(
            alert_id,
            note,
            created_at
        )
        VALUES(?,?,?)
    """, (
        alert_id,
        note,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()

    flash("Note Added")

    return redirect(url_for("analyst_notes"))


# =====================================================
# ALERT DETAILS
# =====================================================

@app.route("/alert/<int:alert_id>")
def alert_details(alert_id):

    if "user" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    alert = conn.execute("""
        SELECT *
        FROM alerts
        WHERE id=?
    """, (alert_id,)).fetchone()

    conn.close()

    return render_template(
        "alert_details.html",
        alert=alert
    )


# =====================================================
# REPORTS PAGE
# =====================================================

@app.route("/reports")
def reports():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("reports.html")


# =====================================================
# EXPORT ALERTS
# =====================================================

@app.route("/export_alerts")
def export_alerts():

    conn = get_db_connection()

    df = pd.read_sql_query(
        "SELECT * FROM alerts",
        conn
    )

    file_path = os.path.join(
        EXPORT_FOLDER,
        "alerts_report.csv"
    )

    df.to_csv(file_path, index=False)

    conn.close()

    return send_file(
        file_path,
        as_attachment=True
    )


# =====================================================
# EXPORT INCIDENTS
# =====================================================

@app.route("/export_incidents")
def export_incidents():

    conn = get_db_connection()

    df = pd.read_sql_query(
        "SELECT * FROM incidents",
        conn
    )

    file_path = os.path.join(
        EXPORT_FOLDER,
        "incidents_report.csv"
    )

    df.to_csv(file_path, index=False)

    conn.close()

    return send_file(
        file_path,
        as_attachment=True
    )


# =====================================================
# EXPORT IOCS
# =====================================================

@app.route("/export_iocs")
def export_iocs():

    conn = get_db_connection()

    df = pd.read_sql_query(
        "SELECT * FROM iocs",
        conn
    )

    file_path = os.path.join(
        EXPORT_FOLDER,
        "ioc_report.csv"
    )

    df.to_csv(file_path, index=False)

    conn.close()

    return send_file(
        file_path,
        as_attachment=True
    )


# =====================================================
# LIVE ALERT GENERATOR API
# =====================================================

@app.route("/api/live_alert")
def live_alert():

    alert_types = [
        "Brute Force Attack",
        "Port Scan",
        "Malware Detection",
        "Suspicious Login",
        "PowerShell Abuse",
        "Credential Dumping",
        "RDP Attack"
    ]

    severities = [
        "Critical",
        "High",
        "Medium",
        "Low"
    ]

    generated_alert = {

        "alert_id":
            f"ALT-{random.randint(1000,9999)}",

        "source_ip":
            f"192.168.{random.randint(1,255)}.{random.randint(1,255)}",

        "event_type":
            random.choice(alert_types),

        "severity":
            random.choice(severities),

        "status":
            "Open",

        "timestamp":
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
    }

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO alerts(
            alert_id,
            source_ip,
            event_type,
            severity,
            status,
            timestamp
        )
        VALUES(?,?,?,?,?,?)
    """, (
        generated_alert["alert_id"],
        generated_alert["source_ip"],
        generated_alert["event_type"],
        generated_alert["severity"],
        generated_alert["status"],
        generated_alert["timestamp"]
    ))

    conn.commit()
    conn.close()

    return jsonify(generated_alert)


# =====================================================
# HEALTH CHECK
# =====================================================

@app.route("/health")
def health():

    return jsonify({
        "status": "running",
        "service": "SOC Analyst Dashboard"
    })


# =====================================================
# APPLICATION STARTUP
# =====================================================

if __name__ == "__main__":

    if not os.path.exists("database"):
        os.makedirs("database")

    if not os.path.exists("exports"):
        os.makedirs("exports")

    initialize_database()
    seed_data()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )