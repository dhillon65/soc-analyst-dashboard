# SOC Analyst Dashboard

Enterprise-style SOC Analyst Dashboard built using Flask, SQLite, Bootstrap, JavaScript, and Chart.js.

---

## Features

### Security Monitoring

- Alert Queue
- Live Alert Simulation
- Threat Severity Dashboard
- Security Event Tracking

### Incident Management

- Open Incidents
- Incident Status Updates
- Investigation Workflow

### Threat Intelligence

- IOC Database
- Malicious IP Tracking
- Domain Intelligence
- Hash Intelligence

### MITRE ATT&CK Integration

- ATT&CK Techniques
- ATT&CK Tactics
- Threat Mapping

### Analyst Tools

- Investigation Notes
- Alert Details
- Security Reports

### Reporting

- CSV Export
- Alerts Report
- Incident Report
- IOC Report

---

## Technology Stack

| Component | Technology |
|------------|------------|
| Backend | Flask |
| Database | SQLite |
| Frontend | Bootstrap 5 |
| Charts | Chart.js |
| Export | Pandas |
| Icons | Font Awesome |

---

## Project Structure

```text
soc-analyst-dashboard/
│
├── app.py
├── config.py
├── requirements.txt
│
├── database/
│   └── soc.db
│
├── exports/
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── templates/
│
└── data/
```

---

## Installation

### Clone Repository

```bash
git clone https://github.com/dhillon65/soc-analyst-dashboard
```

### Enter Project

```bash
cd soc-analyst-dashboard
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

Windows:

```bash
venv\Scripts\activate
```

Linux:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Run

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

---

## Demo Credentials

```text
Username: soc_admin
Password: admin123
```

---

## Future Enhancements

- PDF Reports
- SIEM Log Ingestion
- Splunk Integration
- Wazuh Integration
- Real Threat Intelligence APIs
- User Role Management
- Multi-Analyst Collaboration

---

## Resume Description

Developed an enterprise-style SOC Analyst Dashboard using Flask, SQLite, Bootstrap, JavaScript, and Chart.js. Implemented live alert monitoring, incident response workflows, IOC intelligence management, MITRE ATT&CK mapping, analyst note tracking, and reporting capabilities to simulate Security Operations Center (SOC) functionality.