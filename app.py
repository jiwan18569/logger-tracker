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
/* Hide Streamlit Top Bar, Fork/GitHub Icons, Link Icons & Bottom Badges */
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

/* Professional Button-Style Tabs */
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

def compute_metrics_for(data):
    rows = []
    for a in data["assets"]:
        total_age = max(1, diff_days_inclusive(a["purchaseDate"], str(REFERENCE_DATE)))
        matching = [l for l in data["logs"] if l["loggerId"] == a["id"]]
        used_days = sum(diff_days_inclusive(l["issueDate"], l["returnDate"]) for l in matching)
        vehicles = sorted(list({l["vehicleId"] for l in matching if l["vehicleId"]}))
        repair_days = int(a.get("repairDays", 0))
        idle_days = max(0, total_age - used_days - repair_days)
        avail_days = max(1, total_age - repair_days)
        util_pct = min(100.0, (used_days / avail_days) * 100)

        if a["status"] in ["Under Repair", "Faulty - Needs Repair"]:
            rec = "Urgent Repair / Opex PR"
        elif a["status"] == "Scrapped":
            rec = "Decommissioned / Replace"
        elif util_pct >= 75:
            rec = "High Demand - Plan Capex"
        elif util_pct < 25:
            rec = "Low Usage - Reallocate"
        else:
            rec = "Optimal Utilization"

        rows.append({
            "Logger ID": a["id"],
            "Brand": get_brand(a),
            "Make & Model": a["model"],
            "Purchase Date": a["purchaseDate"],
            "Status": a["status"],
            "Total Days": total_age,
            "Used Days": used_days,
            "Repair Days": repair_days,
            "Free / Idle Days": idle_days,
            "Vehicles Count": len(vehicles),
            "Utilization %": round(util_pct, 1),
            "Vehicles History": ", ".join(vehicles) if vehicles else "None",
            "AI / Capex Recommendation": rec
        })
    return pd.DataFrame(rows)

def get_gsheet_url():
    try:
        return st.secrets.get("GSHEET_WEBAPP_URL", "").strip()
    except Exception:
        return ""

def load_from_gsheet():
    url = get_gsheet_url()
    if url:
        try:
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                parsed = resp.json()
                if isinstance(parsed, dict) and "assets" in parsed and "logs" in parsed:
                    return parsed
        except Exception as e:
            st.warning(f"Google Sheet load warning: {e}")
    return json.loads(json.dumps(DEFAULT_DATA))

def save_to_gsheet(data):
    url = get_gsheet_url()
    if not url:
        st.warning("Google Sheet URL configured nahi hai. Streamlit Secrets mein GSHEET_WEBAPP_URL dalein.")
        return

    t1 = []
    for a in data["assets"]:
        act = get_active_deployment(data, a["id"])
        loc = f"{act['vehicleId']} ({act['project']})" if act else ("Free - Lab" if a["status"] == "Operational" else a["status"])
        t1.append({
            "Logger ID": a["id"], "Brand": get_brand(a), "Make & Model": a["model"], "Category": a["category"],
            "Serial Number": a["serial"], "Purchase Date": a["purchaseDate"], "Warranty Expiry": a["warrantyDate"],
            "Calibration Due": a["calibDate"], "Health Status": a["status"], "Current Location": loc,
            "Issue / Repair ETA": a.get("issueEta", "")
        })

    t2 = [
        {
            "Log ID": l["logId"], "Logger ID": l["loggerId"], "Vehicle ID": l["vehicleId"],
            "Project": l["project"], "Test Type": l["testType"], "Issue Date": l["issueDate"],
            "Return Date": l["returnDate"] or "Active (Ongoing)",
            "Status": "Returned" if l["returnDate"] else "Active on Vehicle",
            "Active Days": diff_days_inclusive(l["issueDate"], l["returnDate"]),
            "Engineer": l["engineer"], "Remarks": l.get("remarks", "")
        }
        for l in data["logs"]
    ]

    t3 = compute_metrics_for(data).to_dict(orient="records")
    t4 = [
        {
            "Name": r["name"], "Email": r["email"],
            "Monday Mail": "Yes" if r["mondayDigest"] else "No",
            "15-Day Calib Alert": "Yes" if r["calibAlert"] else "No",
            "Tab 4 Admin Access": "Yes" if r["canEdit"] else "No"
        }
        for r in data["recipients"]
    ]

    payload = {
        "rawState": data,
        "sheets": {"tab1": t1, "tab2": t2, "tab3": t3, "tab4": t4}
    }

    try:
        requests.post(url, json=payload, timeout=12)
    except Exception as e:
        st.error(f"Google Sheet Sync Error: {e}")

# --- Initialize State ---
if "data" not in st.session_state:
    st.session_state.data = load_from_gsheet()
if "tab4_unlocked" not in st.session_state:
    st.session_state.tab4_unlocked = False
if "unlocked_by" not in st.session_state:
    st.session_state.unlocked_by = ""

data = st.session_state.data

def generate_excel_bytes():
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        t1 = []
        for a in data["assets"]:
            act = get_active_deployment(data, a["id"])
            loc = f"{act['vehicleId']} ({act['project']})" if act else ("Free - Lab" if a["status"] == "Operational" else a["status"])
            t1.append({**a, "Brand": get_brand(a), "Current Location": loc})
        pd.DataFrame(t1).to_excel(writer, sheet_name="1_Master_Asset_Inventory", index=False)

        t2 = [
            {**l, "Status": "Returned" if l["returnDate"] else "Active on Vehicle", "Active Days": diff_days_inclusive(l["issueDate"], l["returnDate"])}
            for l in data["logs"]
        ]
        pd.DataFrame(t2).to_excel(writer, sheet_name="2_Vehicle_Usage_Log", index=False)
        compute_metrics_for(data).to_excel(writer, sheet_name="3_Utilization_Dashboard", index=False)
        pd.DataFrame(data["recipients"]).drop(columns=["pin"], errors="ignore").to_excel(writer, sheet_name="4_Recipients_And_Access", index=False)
    return output.getvalue()

# --- Header with Hero MotoCorp Logo & "Instruments Tracker" Title ---
col_head1, col_head2, col_head3 = st.columns([3.5, 1, 1])
with col_head1:
    sync_dot = "🟢" if get_gsheet_url() else "🟡"
    sync_text = "Google Sheet Auto-Sync: ON" if get_gsheet_url() else "Local Session Mode"
    st.markdown(f"""
    <div style="display:flex; align-items:center; gap:16px; margin-bottom:6px;">
        <div style="background:#ffffff; padding:8px 14px; border-radius:10px; border:1px solid #e2e8f0; display:flex; align-items:center; gap:10px; box-shadow:0 1px 3px rgba(0,0,0,0.08);">
            <svg width="28" height="32" viewBox="0 0 100 115" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M5 10 L35 0 L35 45 L65 30 L65 110 L35 95 L35 65 L5 80 Z" fill="#111827"/>
                <path d="M65 0 L95 10 L95 105 L65 115 Z" fill="#dc2626"/>
            </svg>
            <div style="line-height:1.05;">
                <span style="font-size:20px; font-weight:800; color:#dc2626; letter-spacing:0.5px;">Hero</span><br/>
                <span style="font-size:9px; font-weight:700; color:#334155; letter-spacing:1.2px; text-transform:uppercase;">MotoCorp</span>
            </div>
        </div>
        <div>
            <div style="font-size:32px; font-weight:800; line-height:1.15; letter-spacing:-0.5px;">Instruments Tracker</div>
            <div style="font-size:13px; color:#94a3b8; margin-top:4px;">Ref Date: {REFERENCE_DATE} &nbsp;•&nbsp; {sync_dot} {sync_text}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with col_head2:
    st.write("")
    if st.button("🔄 Sync Google Sheet", use_container_width=True):
        save_to_gsheet(data)
        st.success("Synced to Google Sheet!")
with col_head3:
    st.write("")
    st.download_button(
        label="📥 Export Excel (.xlsx)",
        data=generate_excel_bytes(),
        file_name=f"Hero_Instruments_Tracker_{REFERENCE_DATE}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

# --- 4 Professional Button-Style Tabs ---
tab1, tab2, tab3, tab4 = st.tabs([
    f"🗄️  Master Asset Inventory ({len(data['assets'])})",
    f"🚗  Vehicle Usage Log ({len(data['logs'])})",
    "📊  Utilization & Procurement",
    "📧  Reminders & Access Control"
])

# ==============================================================================
# TAB 1: MASTER ASSET INVENTORY
# ==============================================================================
with tab1:
    c1, c2 = st.columns([2, 1])
    search_asset = c1.text_input("Search Logger ID, Model, Serial No., or Vehicle", placeholder="Type to search...")
    filter_status = c2.selectbox("Health Status Filter", ["All", "Operational", "Under Repair", "Faulty - Needs Repair", "Scrapped"])

    asset_rows = []
    for a in data["assets"]:
        act = get_active_deployment(data, a["id"])
        loc = f"{act['vehicleId']} ({act['project']})" if act else ("Free - Lab" if a["status"] == "Operational" else a["status"])
        if filter_status != "All" and a["status"] != filter_status:
            continue
        if search_asset and search_asset.lower() not in f"{a['id']} {a['model']} {a['serial']} {loc}".lower():
            continue
        asset_rows.append({
            "Logger ID": a["id"], "Brand": get_brand(a), "Make & Model": a["model"], "Category": a["category"],
            "Serial No.": a["serial"], "Purchase Date": a["purchaseDate"], "Warranty Expiry": a["warrantyDate"],
            "Calib. Due": a["calibDate"], "Health Status": a["status"], "Current Location": loc,
            "Issue / Repair ETA": a.get("issueEta", "")
        })

    st.dataframe(pd.DataFrame(asset_rows), use_container_width=True, hide_index=True)

    with st.expander("➕ Add / Edit Instrument"):
        mode = st.radio("Action", ["Add New Logger", "Edit Existing Logger"], horizontal=True)
        selected_edit = None
        if mode == "Edit Existing Logger":
            edit_id = st.selectbox("Select Logger to Edit", [a["id"] for a in data["assets"]])
            selected_edit = next(a for a in data["assets"] if a["id"] == edit_id)

        with st.form("asset_form"):
            f1, f2, f3, f4 = st.columns(4)
            f_id = f1.text_input("Logger ID *", value=selected_edit["id"] if selected_edit else "", disabled=bool(selected_edit))
            f_model = f2.text_input("Make & Model *", value=selected_edit["model"] if selected_edit else "")
            categories = ["CAN Data Logger", "Thermal / DAQ Module", "GPS / Speed Sensor", "Charging Analyzer", "Harness / Cable Kit", "Other Instrumentation"]
            f_cat = f3.selectbox("Category *", categories, index=categories.index(selected_edit["category"]) if selected_edit else 0)
            f_serial = f4.text_input("Serial No. *", value=selected_edit["serial"] if selected_edit else "")

            d1, d2, d3, d4 = st.columns(4)
            f_purch = d1.date_input("Purchase Date", value=parse_dt(selected_edit["purchaseDate"]) if selected_edit else REFERENCE_DATE)
            f_warr = d2.date_input("Warranty Expiry", value=parse_dt(selected_edit["warrantyDate"]) if selected_edit else date(2029, 11, 16))
            f_calib = d3.date_input("Calibration Due", value=parse_dt(selected_edit["calibDate"]) if selected_edit else date(2027, 11, 16))
            statuses = ["Operational", "Under Repair", "Faulty - Needs Repair", "Scrapped"]
            f_stat = d4.selectbox("Health Status", statuses, index=statuses.index(selected_edit["status"]) if selected_edit else 0)

            r1, r2 = st.columns([1, 3])
            f_rep_days = r1.number_input("Repair Days", min_value=0, value=int(selected_edit["repairDays"]) if selected_edit else 0)
            f_eta = r2.text_input("Issue / Repair ETA Notes", value=selected_edit.get("issueEta", "") if selected_edit else "Healthy - Ready for deployment")

            if st.form_submit_button("Save Instrument Details"):
                if not f_id or not f_model or not f_serial:
                    st.error("Please fill all required (*) fields.")
                elif mode == "Add New Logger":
                    if any(a["id"] == f_id.upper() for a in data["assets"]):
                        st.error("Logger ID already exists!")
                    else:
                        data["assets"].append({
                            "id": f_id.upper(), "model": f_model, "category": f_cat, "serial": f_serial,
                            "purchaseDate": str(f_purch), "warrantyDate": str(f_warr), "calibDate": str(f_calib),
                            "status": f_stat, "repairDays": f_rep_days, "issueEta": f_eta
                        })
                        save_to_gsheet(data)
                        st.success(f"Instrument {f_id.upper()} saved to Google Sheet!")
                        st.rerun()
                else:
                    selected_edit.update({
                        "model": f_model, "category": f_cat, "serial": f_serial,
                        "purchaseDate": str(f_purch), "warrantyDate": str(f_warr), "calibDate": str(f_calib),
                        "status": f_stat, "repairDays": f_rep_days, "issueEta": f_eta
                    })
                    save_to_gsheet(data)
                    st.success(f"Instrument {f_id} updated in Google Sheet!")
                    st.rerun()

# ==============================================================================
# TAB 2: VEHICLE USAGE LOG + VECTOR vs IPEtronik UTILIZATION
# ==============================================================================
with tab2:
    # --- Vector vs IPEtronik Utilization Comparison Section ---
    st.subheader("Company-Wise Instrument Utilization: Vector vs. IPEtronik")
    asset_brand_map = {a["id"]: get_brand(a) for a in data["assets"]}

    brand_stats = {"Vector": {"units": 0, "deployments": 0, "active": 0, "days": 0},
                   "IPEtronik": {"units": 0, "deployments": 0, "active": 0, "days": 0},
                   "Other": {"units": 0, "deployments": 0, "active": 0, "days": 0}}

    for a in data["assets"]:
        b = get_brand(a)
        brand_stats[b]["units"] += 1

    for l in data["logs"]:
        b = asset_brand_map.get(l["loggerId"], "Other")
        brand_stats[b]["deployments"] += 1
        if not l["returnDate"]:
            brand_stats[b]["active"] += 1
        brand_stats[b]["days"] += diff_days_inclusive(l["issueDate"], l["returnDate"])

    total_logged_days = max(1, sum(v["days"] for v in brand_stats.values()))
    vec_pct = (brand_stats["Vector"]["days"] / total_logged_days) * 100
    ipe_pct = (brand_stats["IPEtronik"]["days"] / total_logged_days) * 100

    b1, b2, b3, b4 = st.columns([1.2, 1.2, 1.2, 2])
    b1.metric(
        "Vector Logged Days",
        f"{brand_stats['Vector']['days']} d",
        f"{vec_pct:.1f}% Share • {brand_stats['Vector']['active']} Active"
    )
    b2.metric(
        "IPEtronik Logged Days",
        f"{brand_stats['IPEtronik']['days']} d",
        f"{ipe_pct:.1f}% Share • {brand_stats['IPEtronik']['active']} Active"
    )
    leading_brand = "Vector" if brand_stats["Vector"]["days"] >= brand_stats["IPEtronik"]["days"] else "IPEtronik"
    b3.metric(
        "Most Used Brand",
        leading_brand,
        f"{abs(brand_stats['Vector']['days'] - brand_stats['IPEtronik']['days'])} d difference"
    )
    with b4:
        brand_df = pd.DataFrame([
            {"Company": "Vector", "Logged Days": brand_stats["Vector"]["days"], "Deployments": brand_stats["Vector"]["deployments"]},
            {"Company": "IPEtronik", "Logged Days": brand_stats["IPEtronik"]["days"], "Deployments": brand_stats["IPEtronik"]["deployments"]},
            {"Company": "Other", "Logged Days": brand_stats["Other"]["days"], "Deployments": brand_stats["Other"]["deployments"]},
        ])
        fig_brand = px.bar(
            brand_df, x="Company", y="Logged Days", color="Company", text="Logged Days",
            color_discrete_map={"Vector": "#dc2626", "IPEtronik": "#0d9488", "Other": "#64748b"},
            height=175
        )
        fig_brand.update_layout(margin=dict(l=0, r=0, t=5, b=0), showlegend=False)
        st.plotly_chart(fig_brand, use_container_width=True)

    st.divider()

    # --- Existing Vehicle Usage Log Filters & Table ---
    col_l1, col_l2, col_l3 = st.columns([2, 1, 1])
    st.subheader("3. Reminder Mail Recipients & Access Control List")
    st.dataframe(pd.DataFrame(data["recipients"]).drop(columns=["pin"], errors="ignore"), use_container_width=True, hide_index=True)
