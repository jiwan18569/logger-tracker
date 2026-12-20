import streamlit as st
import pandas as pd
import plotly.express as px
import json
import requests
from datetime import datetime, date
from io import BytesIO
import urllib.parse

# --- Page Config ---
st.set_page_config(
    page_title="Instruments Tracker | Hero MotoCorp",
    layout="wide"
)

# --- Clean Corporate CSS: Hide Streamlit branding + Professional Tab Buttons ---
st.markdown("""
<style>
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stHeaderActionElements"],
[data-testid="stStatusWidget"],
footer,
.viewerBadge_container__r5tak,
.viewerBadge_link__qRIco,
div[class*="viewerBadge"],
div[class*="StatusWidget"],
a[href*="streamlit.io/cloud"] {
    display: none !important;
}

.block-container {
    padding-top: 1.2rem !important;
    padding-bottom: 2rem !important;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    background-color: transparent;
    border-bottom: 1px solid rgba(148, 163, 184, 0.25);
    padding-bottom: 10px;
    margin-bottom: 12px;
}

.stTabs [data-baseweb="tab"] {
    height: 44px;
    padding: 0px 18px;
    border-radius: 10px;
    border: 1px solid rgba(148, 163, 184, 0.35);
    background-color: rgba(148, 163, 184, 0.08);
    font-weight: 600;
    font-size: 14px;
    transition: all 0.2s ease;
}

.stTabs [data-baseweb="tab"]:hover {
    border-color: #ef4444;
    background-color: rgba(239, 68, 68, 0.08);
}

.stTabs [aria-selected="true"] {
    background-color: #dc2626 !important;
    color: #ffffff !important;
    border-color: #dc2626 !important;
    box-shadow: 0 2px 8px rgba(220, 38, 38, 0.28);
}

.stTabs [data-baseweb="tab-highlight"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)

REFERENCE_DATE = date(2026, 11, 16)

# --- Default Initial Data ---
DEFAULT_DATA = {
    "projects": ["EBAB", "ACPD", "ACPC FF", "EBAN", "EBAJ", "ACPA"],
    "assets": [
        {"id": "VEC-GL2000-01", "model": "Vector GL2000 CAN Logger", "category": "CAN Data Logger", "serial": "VEC-2024-8801", "purchaseDate": "2024-05-15", "warrantyDate": "2027-05-14", "calibDate": "2027-01-15", "status": "Operational", "repairDays": 0, "issueEta": "Healthy - Ready for deployment"},
        {"id": "VEC-GL2000-02", "model": "Vector GL2000 CAN Logger", "category": "CAN Data Logger", "serial": "VEC-2024-8802", "purchaseDate": "2024-05-15", "warrantyDate": "2027-05-14", "calibDate": "2027-01-15", "status": "Operational", "repairDays": 0, "issueEta": "Healthy - Ready for deployment"},
        {"id": "VEC-GL1010-03", "model": "Vector GL1010 Compact Logger", "category": "CAN Data Logger", "serial": "VEC-2023-5419", "purchaseDate": "2023-11-10", "warrantyDate": "2026-11-09", "calibDate": "2026-12-10", "status": "Under Repair", "repairDays": 35, "issueEta": "CAN Ch-2 intermittent drop | Vendor RMA ETA: 28 Nov 2026"},
        {"id": "IPE-M2-01", "model": "IPEtronik M-SENS 2 (8-Ch Thermal)", "category": "Thermal / DAQ Module", "serial": "IPE-2024-3104", "purchaseDate": "2024-08-20", "warrantyDate": "2027-08-19", "calibDate": "2027-02-20", "status": "Operational", "repairDays": 0, "issueEta": "Healthy - Thermocouple calibrated"},
        {"id": "IPE-M2-02", "model": "IPEtronik M-SENS 2 (8-Ch Thermal)", "category": "Thermal / DAQ Module", "serial": "IPE-2024-3105", "purchaseDate": "2024-08-20", "warrantyDate": "2027-08-19", "calibDate": "2027-02-20", "status": "Operational", "repairDays": 0, "issueEta": "Healthy - Ready for chamber testing"},
        {"id": "IPE-LOG-03", "model": "IPEtronik IPElog2 Multi-Ch", "category": "Thermal / DAQ Module", "serial": "IPE-2023-1908", "purchaseDate": "2023-04-01", "warrantyDate": "2026-03-31", "calibDate": "2026-10-15", "status": "Faulty - Needs Repair", "repairDays": 45, "issueEta": "SD slot & power harness fault | Raise Opex PR"},
        {"id": "VEC-GPS-01", "model": "Vector GPS / Speed Sensor Module", "category": "GPS / Speed Sensor", "serial": "VGPS-2025-1101", "purchaseDate": "2025-01-12", "warrantyDate": "2028-01-11", "calibDate": "2027-01-12", "status": "Operational", "repairDays": 0, "issueEta": "Healthy - 10Hz RTK lock verified"},
        {"id": "VEC-GPS-02", "model": "Vector GPS / Speed Sensor Module", "category": "GPS / Speed Sensor", "serial": "VGPS-2025-1102", "purchaseDate": "2025-01-12", "warrantyDate": "2028-01-11", "calibDate": "2027-01-12", "status": "Operational", "repairDays": 0, "issueEta": "Healthy - Assigned to lab pool"},
        {"id": "CHG-MON-01", "model": "HV Charging & Power Analyzer Setup", "category": "Charging Analyzer", "serial": "CHG-2024-4091", "purchaseDate": "2024-02-18", "warrantyDate": "2027-02-17", "calibDate": "2027-02-18", "status": "Operational", "repairDays": 0, "issueEta": "Healthy - Thermal chamber ready"},
        {"id": "IPE-CBL-SET1", "model": "IPEtronik CAN & Thermal Cable Kit", "category": "Harness / Cable Kit", "serial": "CBL-2024-7712", "purchaseDate": "2024-06-10", "warrantyDate": "2026-06-09", "calibDate": "2027-06-10", "status": "Operational", "repairDays": 0, "issueEta": "Healthy - Paired with VEC-GL2000-01"}
    ],
    "logs": [
        {"logId": "LOG-001", "loggerId": "VEC-GL2000-01", "vehicleId": "EBAB-4023", "project": "EBAB", "testType": "Thermal Range & Dyno", "issueDate": "2026-04-05", "returnDate": "2026-06-20", "engineer": "Jiwan Lal Shah", "remarks": "Completed thermal dyno report"},
        {"logId": "LOG-002", "loggerId": "VEC-GL2000-01", "vehicleId": "ACPD-2003", "project": "ACPD", "testType": "ODT Road & City Range", "issueDate": "2026-07-01", "returnDate": "2026-09-15", "engineer": "Jiwan Lal Shah", "remarks": "City range summary across rider modes"},
        {"logId": "LOG-003", "loggerId": "VEC-GL2000-01", "vehicleId": "EBAB-M1", "project": "EBAB", "testType": "Thermal Charging Chamber", "issueDate": "2026-10-01", "returnDate": "", "engineer": "Jiwan Lal Shah", "remarks": "Currently active on EBAB M1"},
        {"logId": "LOG-004", "loggerId": "VEC-GL2000-02", "vehicleId": "ACPC-2003", "project": "ACPC FF", "testType": "CAN Diagnostics / BMS", "issueDate": "2026-04-15", "returnDate": "2026-08-10", "engineer": "Jiwan Lal Shah", "remarks": "BMS Reserve mode root cause"},
        {"logId": "LOG-005", "loggerId": "VEC-GL2000-02", "vehicleId": "EBAN-01", "project": "EBAN", "testType": "Joint Evaluation & Track", "issueDate": "2026-09-10", "returnDate": "", "engineer": "Jiwan Lal Shah", "remarks": "Active on EBAN evaluation"},
        {"logId": "LOG-006", "loggerId": "VEC-GL1010-03", "vehicleId": "EBAJ-02", "project": "EBAJ", "testType": "Battery Parallel Pairing", "issueDate": "2026-05-01", "returnDate": "2026-08-25", "engineer": "Jiwan Lal Shah", "remarks": "Sent to repair after Ch-2 drop"},
        {"logId": "LOG-007", "loggerId": "IPE-M2-01", "vehicleId": "EBAB-2017", "project": "EBAB", "testType": "Thermal Chamber Validation", "issueDate": "2026-04-10", "returnDate": "2026-07-30", "engineer": "Jiwan Lal Shah", "remarks": "Temp-dependent charging VTM data"},
        {"logId": "LOG-008", "loggerId": "IPE-M2-01", "vehicleId": "EBAB-2023", "project": "EBAB", "testType": "Thermal Range Test", "issueDate": "2026-08-15", "returnDate": "2026-10-30", "engineer": "Jiwan Lal Shah", "remarks": "Returned to lab after completion"},
        {"logId": "LOG-009", "loggerId": "IPE-M2-02", "vehicleId": "ACPD-2003", "project": "ACPD", "testType": "Monsoon & Water Entry Test", "issueDate": "2026-06-01", "returnDate": "2026-09-20", "engineer": "Jiwan Lal Shah", "remarks": "VCU & Harness water ingress check"},
        {"logId": "LOG-010", "loggerId": "IPE-LOG-03", "vehicleId": "ACPA-FF", "project": "ACPA", "testType": "Fast Charging Trials", "issueDate": "2026-04-20", "returnDate": "2026-07-15", "engineer": "Jiwan Lal Shah", "remarks": "Faulty post-test; awaiting repair"},
        {"logId": "LOG-011", "loggerId": "VEC-GPS-01", "vehicleId": "EBAB-M1", "project": "EBAB", "testType": "WMTC / IDC Range Track", "issueDate": "2026-05-12", "returnDate": "2026-09-05", "engineer": "Jiwan Lal Shah", "remarks": "GPS speed trace verified"},
        {"logId": "LOG-012", "loggerId": "VEC-GPS-01", "vehicleId": "EBAN-01", "project": "EBAN", "testType": "ODT Duty Cycle Ride", "issueDate": "2026-10-05", "returnDate": "", "engineer": "Jiwan Lal Shah", "remarks": "Active on EBAN road run"},
        {"logId": "LOG-013", "loggerId": "VEC-GPS-02", "vehicleId": "ACPD-2003", "project": "ACPD", "testType": "Gradient & Performance", "issueDate": "2026-06-10", "returnDate": "2026-10-12", "engineer": "Team Member A", "remarks": "Gen 2 motor gradient test"},
        {"logId": "LOG-014", "loggerId": "CHG-MON-01", "vehicleId": "EBAB-4023", "project": "EBAB", "testType": "SOC Jump & Charger Verification", "issueDate": "2026-05-18", "returnDate": "2026-09-28", "engineer": "Jiwan Lal Shah", "remarks": "Addor charger verification"},
        {"logId": "LOG-015", "loggerId": "IPE-CBL-SET1", "vehicleId": "EBAB-M1", "project": "EBAB", "testType": "Thermal Charging Chamber", "issueDate": "2026-10-01", "returnDate": "", "engineer": "Jiwan Lal Shah", "remarks": "Paired with VEC-GL2000-01"}
    ],
    "recipients": [
        {"id": "REC-1", "name": "Jiwan Lal Shah", "email": "jiwan.shah@heromotocorp.com", "mondayDigest": True, "calibAlert": True, "canEdit": True, "pin": "18569"},
        {"id": "REC-2", "name": "Atul Malik (Manager)", "email": "atul.malik@heromotocorp.com", "mondayDigest": True, "calibAlert": True, "canEdit": True, "pin": "18569"},
        {"id": "REC-3", "name": "Instrumentation Lab", "email": "datalogger.lab@heromotocorp.com", "mondayDigest": True, "calibAlert": True, "canEdit": False, "pin": ""}
    ]
}

# --- Helper Functions ---
def parse_dt(d_str):
    return datetime.strptime(d_str, "%Y-%m-%d").date()

def diff_days_inclusive(start_str, end_str):
    s = parse_dt(start_str)
    e = parse_dt(end_str) if end_str else REFERENCE_DATE
    return max(0, (e - s).days + 1)

def get_active_deployment(data, logger_id):
    for log in data["logs"]:
        if log["loggerId"] == logger_id and not log["returnDate"]:
            return log
    return None

def get_brand(asset):
    text = f"{asset.get('id', '')} {asset.get('model', '')}".lower()
    if "vec" in text or "vector" in text:
        return "Vector"
    elif "ipe" in text or "ipetronik" in text:
        return "IPEtronik"
    return "Other"

def compute_
