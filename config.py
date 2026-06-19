import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DATABASE = os.path.join(BASE_DIR, "database", "soc.db")

SECRET_KEY = "soc_dashboard_secret_key"

EXPORT_FOLDER = os.path.join(BASE_DIR, "exports")

ALERT_SEVERITIES = [
    "Critical",
    "High",
    "Medium",
    "Low"
]

INCIDENT_STATUSES = [
    "Open",
    "Investigating",
    "Contained",
    "Eradicated",
    "Recovered",
    "Closed"
]

THREAT_LEVELS = [
    "Critical",
    "High",
    "Medium",
    "Low"
]