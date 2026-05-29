"""
PRANTL Sales Analytics Dashboard — Premium Edition
Streamlit interactive dashboard with sleek branding (#a31717),
flexible rolling analysis (configurable months + cutoff day),
and improved on-track logic (MISSED at month-end).
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta
from pathlib import Path
import calendar
import warnings
import os

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
# PAGE CONFIG & THEME
# ─────────────────────────────────────────────
st.set_page_config(page_title="PRANTL Sales Analytics", page_icon="📊", layout="wide", initial_sidebar_state="expanded")

# BRANDING COLORS
COMPANY_RED = "#a31717"
CLEAN_WHITE = "#ffffff"
SOFT_GRAY = "#f8f9fa"
TEXT_DARK = "#2d3436"
BORDER_GRAY = "#dee2e6"

st.markdown(f"""
<style>
/* ── FORCE LIGHT THEME EVERYWHERE ── */
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"],
.main, .block-container, [data-testid="stAppViewBlockContainer"] {{
    background-color: {CLEAN_WHITE} !important;
    color: {TEXT_DARK} !important;
}}
[data-testid="stHeader"] {{
    background-color: {CLEAN_WHITE} !important;
    border-bottom: 2px solid {COMPANY_RED} !important;
}}
p, span, li, td, th, div, label {{
    color: {TEXT_DARK} !important;
}}

/* ── SIDEBAR: dark + elegant ── */
[data-testid="stSidebar"], [data-testid="stSidebar"] > div {{
    background-color: #1a1a1a !important;
}}
[data-testid="stSidebar"] p, [data-testid="stSidebar"] span,
[data-testid="stSidebar"] label, [data-testid="stSidebar"] div,
[data-testid="stSidebar"] li, [data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {{
    color: #e8e8e8 !important;
}}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label,
[data-testid="stSidebar"] .stSlider label,
[data-testid="stSidebar"] .stNumberInput label,
[data-testid="stSidebar"] .stDateInput label {{
    color: #aaa !important; font-size: 0.8rem; font-weight: 600;
    text-transform: uppercase; letter-spacing: 0.5px;
}}
[data-testid="stSidebar"] hr {{ border-color: #333 !important; }}

/* ── METRIC CARDS ── */
[data-testid="stMetric"] {{
    background-color: {CLEAN_WHITE} !important;
    border-radius: 10px; padding: 18px 20px;
    border: 1px solid #e9ecef;
    border-left: 4px solid {COMPANY_RED};
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}}
[data-testid="stMetric"] label {{
    font-size: 0.78rem !important; color: #888 !important;
    font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;
}}
[data-testid="stMetric"] [data-testid="stMetricValue"] {{
    font-size: 1.7rem !important; color: {TEXT_DARK} !important; font-weight: 700;
}}
[data-testid="stMetric"] [data-testid="stMetricDelta"] svg {{ display: inline; }}

/* ── HEADINGS ── */
h1 {{ color: {TEXT_DARK} !important; font-weight: 800 !important; font-size: 2rem !important; }}
h2 {{
    color: {TEXT_DARK} !important; font-weight: 700 !important;
    border-left: 5px solid {COMPANY_RED}; padding-left: 20px;
    margin-top: 36px; margin-bottom: 16px; padding-top: 8px; padding-bottom: 8px;
    font-size: 1.3rem !important;
}}
h3 {{ color: {COMPANY_RED} !important; font-weight: 600 !important; font-size: 1.1rem !important; }}

/* ── STATUS BADGES ── */
.status-on-track {{
    background: linear-gradient(135deg, #27ae60, #2ecc71);
    color: white !important; padding: 12px 20px; border-radius: 8px;
    font-weight: 700; font-size: 0.95rem;
    box-shadow: 0 2px 8px rgba(39,174,96,0.25);
}}
.status-missed {{
    background: linear-gradient(135deg, {COMPANY_RED}, #c0392b);
    color: white !important; padding: 12px 20px; border-radius: 8px;
    font-weight: 700; font-size: 0.95rem;
    box-shadow: 0 2px 8px rgba(163,23,23,0.25);
}}
.status-behind {{
    background: linear-gradient(135deg, #e67e22, #f39c12);
    color: white !important; padding: 12px 20px; border-radius: 8px;
    font-weight: 700; font-size: 0.95rem;
    box-shadow: 0 2px 8px rgba(230,126,34,0.25);
}}
.status-close {{
    background: linear-gradient(135deg, #f39c12, #f1c40f);
    color: #2d3436 !important; padding: 12px 20px; border-radius: 8px;
    font-weight: 700; font-size: 0.95rem;
    box-shadow: 0 2px 8px rgba(241,196,15,0.25);
}}

/* ── TABLES ── */
[data-testid="stDataFrame"] {{
    border: 1px solid #e9ecef; border-radius: 8px;
    overflow: hidden;
}}
[data-testid="stDataFrame"] th {{
    background-color: #f8f9fa !important; color: {TEXT_DARK} !important;
    font-weight: 600 !important;
}}
[data-testid="stDataFrame"] td {{ color: {TEXT_DARK} !important; }}

/* ── EXPANDERS ── */
div[data-testid="stExpander"] {{
    border: 1px solid #e9ecef; border-radius: 8px; margin-bottom: 8px;
    background-color: {CLEAN_WHITE} !important;
}}

/* ── SELECTBOX / INPUTS ── */
.stSelectbox > div > div, .stNumberInput input {{
    background-color: {CLEAN_WHITE} !important;
    color: {TEXT_DARK} !important;
    border: 1px solid #ddd !important;
    border-radius: 6px !important;
}}

hr {{ border-color: #e9ecef !important; }}
.stCaption, [data-testid="stCaptionContainer"] {{ color: #888 !important; }}

/* ── CALENDAR CELLS ── */
.cal-cell {{
    border: 1px solid #e9ecef; border-radius: 6px; padding: 6px 8px;
    min-height: 70px; font-size: 0.8rem; margin: 1px;
}}
.cal-today {{ border: 2px solid {COMPANY_RED} !important; }}
.cal-event {{ background-color: #fff5f5 !important; }}
.cal-header {{ font-weight: 700; color: #888; text-align: center; padding: 4px; font-size: 0.75rem; }}
</style>
""", unsafe_allow_html=True)

EURO = "€"
MONTH_SHORT = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
MONTH_FULL = ["January","February","March","April","May","June","July","August","September","October","November","December"]
DAY_ORDER = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
CUST_COLORS = {"Standard": "#636e72", "Bespoke": COMPANY_RED, "Other": "#b2bec3"}
YEAR_COLORS = {2020: "#dfe6e9", 2021: "#b2bec3", 2022: "#636e72", 2023: "#e17055",
               2024: "#d63031", 2025: "#c0392b", 2026: COMPANY_RED, 2027: "#8e1010"}
ACCENT = COMPANY_RED
GREEN = "#27ae60"
RED = COMPANY_RED
AMBER = "#f1c40f"
PLOTLY_TEMPLATE = "plotly_white"

def styled_warning(msg):
    st.markdown(f'<div style="background:#fff5f5; border-left:4px solid {COMPANY_RED}; padding:12px 16px; '
                f'border-radius:6px; color:{TEXT_DARK}; font-weight:500; margin:8px 0;">⚠️ {msg}</div>',
                unsafe_allow_html=True)

def styled_info(msg):
    st.markdown(f'<div style="background:#f0f4f8; border-left:4px solid #636e72; padding:12px 16px; '
                f'border-radius:6px; color:{TEXT_DARK}; font-weight:500; margin:8px 0;">ℹ️ {msg}</div>',
                unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────

@st.cache_data(ttl=300)
def load_data(file_path):
    import io
    src = io.BytesIO(file_path) if isinstance(file_path, bytes) else file_path
    xls = pd.ExcelFile(src)
    db_sheets = sorted([s for s in xls.sheet_names if s.startswith("DB ")])
    frames = []
    for sheet in db_sheets:
        df = pd.read_excel(xls, sheet_name=sheet)
        rename = {}
        for c in df.columns:
            if c == "Year_Week": rename[c] = "ISO Week"
            elif c == "Weekday": rename[c] = "Weekday Name"
            elif c == "Roherlos": rename[c] = "Roherlös"
            elif c == "Anderungsdatum": rename[c] = "Änderungsdatum"
        if rename:
            df = df.rename(columns=rename)
        frames.append(df)

    data = pd.concat(frames, ignore_index=True)
    data["Belegdatum"] = pd.to_datetime(data["Belegdatum"], errors="coerce")
    data = data.dropna(subset=["Belegdatum"])

    for col in ["Umsatz Corrected", "Qty Corrected", "Roherlös", "Umsatz", "Menge"]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0)

    if "Year" not in data.columns or data["Year"].isna().all():
        data["Year"] = data["Belegdatum"].dt.year
    data["Year"] = data["Year"].astype(int)

    if "Month" not in data.columns or data["Month"].isna().all():
        data["Month"] = data["Belegdatum"].dt.month_name()

    data["MonthNum"] = data["Belegdatum"].dt.month
    data["DayOfMonth"] = data["Belegdatum"].dt.day
    data["Category EN"] = data["Category EN"].fillna("Uncategorized")
    data["Customization"] = data["Customization"].fillna("Other")
    data["ISOWeekNum"] = data["Belegdatum"].dt.isocalendar().week.astype(int)
    data["ISOYear"] = data["Belegdatum"].dt.isocalendar().year.astype(int)
    data["DayName"] = data["Belegdatum"].dt.day_name()

    # Build customer name from Kurzbez. if available, fall back to Kundenr.
    if "Kurzbez." in data.columns:
        data["CustomerName"] = data["Kurzbez."].fillna(data.get("Kundenr.", "Unknown").astype(str))
    elif "Kundenr." in data.columns:
        data["CustomerName"] = data["Kundenr."].astype(str)

    return data

@st.cache_data(ttl=300)
def load_monthly_targets(file_path):
    """Load per-month revenue targets from Weekly Analysis BB2:BM3."""
    import io
    defaults = {m: 25000.0 for m in range(1, 13)}
    try:
        from openpyxl import load_workbook
        src = io.BytesIO(file_path) if isinstance(file_path, bytes) else file_path
        wb = load_workbook(src, data_only=True, read_only=True)
        if "Weekly Analysis" in wb.sheetnames:
            ws = wb["Weekly Analysis"]
            # BB=col54 (January) through BM=col65 (December)
            for i, col in enumerate(range(54, 66)):
                v = ws.cell(row=3, column=col).value
                if v and isinstance(v, (int, float)) and v > 0:
                    defaults[i + 1] = float(v)
        wb.close()
    except Exception:
        pass
    return defaults

@st.cache_data(ttl=600, show_spinner="Downloading Excel from cloud...")
def download_from_url(url: str) -> bytes:
    """Download an Excel file from a OneDrive/SharePoint share link."""
    import requests
    # Convert OneDrive share links to direct download URLs
    dl_url = url
    if "sharepoint.com" in url or "1drv.ms" in url or "onedrive.live.com" in url:
        # SharePoint: replace last path segment or add download=1
        if "download=1" not in url:
            dl_url = url.rstrip("/") + "?download=1" if "?" not in url else url + "&download=1"
    resp = requests.get(dl_url, timeout=60, allow_redirects=True)
    resp.raise_for_status()
    return resp.content

def find_excel_file():
    """Check for a local Excel file next to the script (cloud deployment fallback)."""
    for p in [Path(__file__).parent / "Financial Dashboard with weekly.xlsm",
              Path(__file__).parent / "data.xlsm"]:
        if p.exists():
            return str(p)
    return ""

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────

def fmt(val, d=0):
    """Format as Euro. Default 0 decimals (rounded)."""
    if pd.isna(val): return "—"
    return f"{EURO}{val:,.{d}f}"

def fmt_c(val):
    if pd.isna(val): return "—"
    if val == 0: return f"{EURO}0"
    if abs(val) >= 1e6: return f"{EURO}{val/1e6:,.1f}M"
    if abs(val) >= 1e4: return f"{EURO}{val/1e3:,.1f}K"
    return f"{EURO}{val:,.0f}"

def fmt_p(val):
    if pd.isna(val): return "—"
    return f"{val:+.1%}"

def sdiv(a, b):
    if pd.isna(a) or pd.isna(b) or b == 0: return np.nan
    return a / b

def filt_rolling(df, ref, months=3, cutoff_day=20):
    try:
        end = ref.replace(day=cutoff_day)
    except ValueError:
        last_day = calendar.monthrange(ref.year, ref.month)[1]
        end = ref.replace(day=last_day)
    start = end - relativedelta(months=months)
    return df[(df["Belegdatum"] >= pd.Timestamp(start)) & (df["Belegdatum"] < pd.Timestamp(end))], start, end

def filt_rolling_py(df, ref, months=3, cutoff_day=20):
    return filt_rolling(df, ref - relativedelta(years=1), months, cutoff_day)

def filt_ytd(df, ref):
    return df[(df["Belegdatum"] >= pd.Timestamp(date(ref.year, 1, 1))) & (df["Belegdatum"] <= pd.Timestamp(ref))]

def filt_ytd_py(df, ref):
    s = date(ref.year - 1, 1, 1)
    e = date(ref.year - 1, ref.month, min(ref.day, 28))
    return df[(df["Belegdatum"] >= pd.Timestamp(s)) & (df["Belegdatum"] <= pd.Timestamp(e))]

def filt_week(df, y, w):
    return df[(df["ISOYear"] == y) & (df["ISOWeekNum"] == w)]

def filt_month(df, y, m):
    return df[(df["Year"] == y) & (df["MonthNum"] == m)]

def yoy_row(label, cy, py):
    d = cy - py if not (pd.isna(cy) or pd.isna(py)) else np.nan
    return {"Metric": label, "This Year": fmt(cy), "Last Year": fmt(py),
            "Δ": fmt(d) if not pd.isna(d) else "—",
            "Δ %": fmt_p(sdiv(d, abs(py)))}

def make_gauge(value, target, label="", color=ACCENT):
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta", value=value,
        number={"prefix": EURO, "font": {"size": 28, "color": TEXT_DARK}, "valueformat": ",.0f"},
        delta={"reference": target, "prefix": EURO, "increasing": {"color": GREEN}, "decreasing": {"color": RED}, "valueformat": ",.0f"},
        gauge={
            "axis": {"range": [0, target * 1.2], "tickprefix": EURO, "tickformat": ",.0f"},
            "bar": {"color": color, "thickness": 0.6}, "bgcolor": "#f0f0f0", "borderwidth": 0,
            "threshold": {"line": {"color": TEXT_DARK, "width": 3}, "thickness": 0.8, "value": target},
        },
        title={"text": label, "font": {"size": 14, "color": "#636e72"}},
    ))
    fig.update_layout(height=220, margin=dict(t=40, b=10, l=30, r=30), paper_bgcolor="rgba(0,0,0,0)")
    return fig

def pace_chart(daily_actual, daily_target, days_labels, days_in_month=None, target_total=None):
    cum_actual = np.round(np.cumsum(daily_actual), 0)
    cum_target = np.round(np.cumsum(daily_target), 0)

    # Build full-month target line if we have month info
    if days_in_month and target_total and days_in_month > len(days_labels):
        full_labels = [str(d) for d in range(1, days_in_month + 1)]
        full_target = np.round(np.cumsum([target_total / days_in_month] * days_in_month), 0)
    else:
        full_labels = days_labels
        full_target = cum_target

    fig = go.Figure()
    # Full-month target pace (light, full width)
    fig.add_trace(go.Scatter(x=full_labels, y=full_target, mode="lines", name="Target Pace",
                             line=dict(color="#dfe6e9", width=2, dash="dash"),
                             hovertemplate="Target Pace : €%{y:,.0f}<extra></extra>"))
    # Actual cumulative revenue
    fig.add_trace(go.Scatter(x=days_labels, y=cum_actual, mode="lines+markers", name="Actual",
                             line=dict(color=COMPANY_RED, width=3), fill="tonexty",
                             fillcolor="rgba(163,23,23,0.05)",
                             hovertemplate="Actual : €%{y:,.0f}<extra></extra>"))

    # Projection to end of month
    if days_in_month and len(cum_actual) >= 2 and days_in_month > len(days_labels):
        current_total = cum_actual[-1]
        days_elapsed = len(daily_actual)
        daily_avg = current_total / days_elapsed
        remaining_days = days_in_month - days_elapsed
        proj_labels = [days_labels[-1]] + [str(d) for d in range(days_elapsed + 1, days_in_month + 1)]
        proj_values = [float(current_total)] + [round(current_total + daily_avg * i, 0) for i in range(1, remaining_days + 1)]
        projected_eom = proj_values[-1]
        fig.add_trace(go.Scatter(
            x=proj_labels, y=proj_values, mode="lines", name="Projected",
            line=dict(color=COMPANY_RED, width=2, dash="dot"),
            hovertemplate="Projected : €%{y:,.0f}<extra></extra>",
        ))
        # End-of-month marker
        fig.add_trace(go.Scatter(
            x=[proj_labels[-1]], y=[projected_eom], mode="markers+text", name="EOM Forecast",
            marker=dict(size=12, color=COMPANY_RED, symbol="diamond"),
            text=[f"€{projected_eom:,.0f}"], textposition="top center",
            textfont=dict(size=11, color=COMPANY_RED, weight="bold"),
            hovertemplate="End of Month Forecast : €%{y:,.0f}<extra></extra>",
            showlegend=False,
        ))

    fig.update_layout(template=PLOTLY_TEMPLATE, height=350, margin=dict(t=20, b=30),
                      yaxis=dict(tickprefix=EURO, tickformat=",.0f"),
                      legend=dict(x=0.02, y=0.98), hovermode="x unified")
    return fig

def sparkline(values, color=COMPANY_RED, height=60):
    fig = go.Figure(go.Scatter(y=values, mode="lines", line=dict(color=color, width=2),
                               fill="tozeroy", fillcolor=f"rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},0.08)"))
    fig.update_layout(height=height, margin=dict(t=2, b=2, l=2, r=2),
                      xaxis=dict(visible=False), yaxis=dict(visible=False), paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)")
    return fig

# ── German public holidays (Bavaria) ──
GERMAN_HOLIDAYS = {
    (1, 1): "New Year's Day",
    (1, 6): "Epiphany",
    (5, 1): "Labour Day",
    (8, 15): "Assumption",
    (10, 3): "German Unity Day",
    (11, 1): "All Saints' Day",
    (12, 25): "Christmas Day",
    (12, 26): "St Stephen's Day",
    (12, 31): "New Year's Eve",
}

def easter_date(year):
    """Compute Easter Sunday using the Anonymous Gregorian algorithm."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, month, day)

def get_holidays_for_year(year):
    """Return dict of date -> holiday name for a given year (Bavaria)."""
    holidays = {}
    for (m, d), name in GERMAN_HOLIDAYS.items():
        holidays[date(year, m, d)] = name

    e = easter_date(year)
    holidays[e - timedelta(days=2)] = "Good Friday"
    holidays[e] = "Easter Sunday"
    holidays[e + timedelta(days=1)] = "Easter Monday"
    holidays[e + timedelta(days=39)] = "Ascension Day"
    holidays[e + timedelta(days=49)] = "Whit Sunday"
    holidays[e + timedelta(days=50)] = "Whit Monday"
    holidays[e + timedelta(days=60)] = "Corpus Christi"

    # Key commercial events (approximate, not holidays but sales-relevant)
    holidays[date(year, 2, 14)] = "Valentine's Day"

    # Carnival / Fasching (Shrove Tuesday = 47 days before Easter)
    shrove = e - timedelta(days=47)
    holidays[shrove] = "Shrove Tuesday"
    # Fasching week (Thursday before Shrove Tuesday)
    fasching_start = shrove - timedelta(days=5)
    holidays[fasching_start] = "Carnival / Fasching"

    # Mother's Day (second Sunday in May)
    may1 = date(year, 5, 1)
    mothers_day = may1 + timedelta(days=(6 - may1.weekday()) % 7 + 7)
    holidays[mothers_day] = "Mother's Day"

    # Back to School (typically first/second week of September in Bavaria)
    holidays[date(year, 9, 8)] = "Back to School"

    # Halloween / Reformation Day
    holidays[date(year, 10, 31)] = "Halloween / Reformation"

    # Oktoberfest: typically third Saturday in Sept to first Sunday in Oct
    sept1 = date(year, 9, 1)
    first_sat = sept1 + timedelta(days=(5 - sept1.weekday()) % 7)
    okto_start = first_sat + timedelta(weeks=2)
    holidays[okto_start] = "Oktoberfest Start"

    # St. Nicholas Day
    holidays[date(year, 12, 6)] = "St. Nicholas Day"

    # Christmas Eve
    holidays[date(year, 12, 24)] = "Christmas Eve"

    # Advent season: 4th Sunday before Christmas
    dec25 = date(year, 12, 25)
    advent1 = dec25 - timedelta(days=dec25.weekday() + 22)
    holidays[advent1] = "1st Advent"

    return holidays


# ─────────────────────────────────────────────
# AUTHENTICATION
# ─────────────────────────────────────────────

def _hash_password(pw: str) -> str:
    """SHA-256 hash a password string."""
    import hashlib
    return hashlib.sha256(pw.strip().encode("utf-8")).hexdigest()

def _check_credentials(username: str, password: str) -> bool:
    """Verify username/password against hashed credentials in st.secrets."""
    try:
        stored_hash = st.secrets["passwords"].get(username.strip().lower())
        if stored_hash is None:
            return False
        return _hash_password(password) == stored_hash
    except Exception:
        return False

def login_screen():
    """Show a branded login page. Returns True if authenticated."""
    if st.session_state.get("authenticated"):
        return True

    st.markdown(f"""
    <div style="max-width:400px; margin:80px auto; text-align:center;">
        <h1 style="color:{COMPANY_RED}; font-weight:800; font-size:2.2rem; margin-bottom:4px; border:none; padding:0;">
            PRANTL Analytics
        </h1>
        <p style="color:#888; font-size:0.95rem; margin-bottom:32px;">Sign in to access the dashboard</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign In", use_container_width=True)

            if submitted:
                if _check_credentials(username, password):
                    st.session_state["authenticated"] = True
                    st.session_state["user"] = username.strip().lower()
                    st.rerun()
                else:
                    st.error("Invalid username or password.")
    return False


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

def main():
    st.sidebar.markdown(f"<h1 style='color:{COMPANY_RED}; font-size: 1.5rem;'>PRANTL Analytics</h1>", unsafe_allow_html=True)
    user = st.session_state.get("user", "")
    if user:
        c1, c2 = st.sidebar.columns([2, 1])
        c1.caption(f"Signed in as **{user}**")
        if c2.button("Logout", use_container_width=True):
            st.session_state["authenticated"] = False
            st.session_state["user"] = ""
            st.rerun()
    st.sidebar.markdown("---")

    # ── Data source: file upload (primary) or URL / local file (fallback) ──
    st.sidebar.subheader("Load Data")
    uploaded_file = st.sidebar.file_uploader(
        "Upload Excel file",
        type=["xlsm", "xlsx"],
        help="Open your OneDrive app → find the Excel file → upload it here",
    )

    with st.sidebar.expander("Or paste a URL / local path"):
        default_path = find_excel_file()
        excel_source = st.text_input("🔗 SharePoint / OneDrive URL", value=default_path,
                                     help="Paste a share link to your Excel file")

    # Decide which source to use: upload takes priority
    excel_path = None
    target_path = None  # separate handle for monthly-targets (BytesIO can only be read once)

    if uploaded_file is not None:
        # Pass raw bytes — cacheable and functions wrap in BytesIO internally
        file_bytes = uploaded_file.getvalue()
        excel_path = file_bytes
        target_path = file_bytes
    elif excel_source:
        is_url = excel_source.startswith("http://") or excel_source.startswith("https://")
        if is_url:
            try:
                file_bytes = download_from_url(excel_source)
                excel_path = file_bytes
                target_path = file_bytes
            except Exception as e:
                styled_warning(f"Could not download from URL: {e}")
                return
        elif Path(excel_source).exists():
            excel_path = excel_source
            target_path = excel_source
        else:
            styled_warning("File not found. Paste a valid URL or upload the Excel file above.")
            return

    if excel_path is None:
        styled_warning("Upload your Excel file in the sidebar (or paste a SharePoint URL) to load data.")
        return

    data = load_data(excel_path)
    try:
        monthly_targets = load_monthly_targets(target_path)
    except Exception:
        monthly_targets = {m: 25000.0 for m in range(1, 13)}
    years = sorted(data["Year"].unique())

    st.sidebar.subheader("Time Parameters")
    analysis_year = st.sidebar.selectbox("Analysis Year", years, index=len(years) - 1)
    reference_date = st.sidebar.date_input("Reference Date", value=data["Belegdatum"].max().date())

    st.sidebar.subheader("Rolling Analysis (LXM)")
    roll_months = st.sidebar.slider("Lookback Months", 1, 12, 3)
    cutoff_day = st.sidebar.number_input("Cutoff Day of Month", 1, 31, 20)

    st.sidebar.subheader("Filters")
    all_cats = sorted(data["Category EN"].unique())
    sel_cats = st.sidebar.multiselect("Categories", all_cats, default=all_cats)
    all_cust = sorted(data["Customization"].unique())
    sel_cust = st.sidebar.multiselect("Customization", all_cust, default=all_cust)

    f = data[(data["Category EN"].isin(sel_cats)) & (data["Customization"].isin(sel_cust))]

    lxm, lxm_s, lxm_e = filt_rolling(f, reference_date, roll_months, cutoff_day)
    py_lxm, _, _ = filt_rolling_py(f, reference_date, roll_months, cutoff_day)
    ytd = filt_ytd(f, reference_date)
    py_ytd = filt_ytd_py(f, reference_date)

    page = st.sidebar.radio("Page", [
        "Executive Summary",
        "Weekly Report",
        f"L{roll_months}M vs YTD",
        "Monthly Trends",
        "Customization Mix",
        "Category Deep Dive",
        "Customer Intelligence",
        "Calendar Analysis",
    ])

    if page == "Executive Summary":
        page_executive(f, lxm, py_lxm, ytd, py_ytd, reference_date, analysis_year, monthly_targets, lxm_s, lxm_e, roll_months)
    elif page == "Weekly Report":
        page_weekly(f, analysis_year, reference_date, monthly_targets, roll_months, cutoff_day)
    elif page.startswith("L") and "vs YTD" in page:
        page_lxm(f, lxm, py_lxm, ytd, py_ytd, reference_date, lxm_s, lxm_e, roll_months, cutoff_day)
    elif page == "Monthly Trends":
        page_monthly(f, analysis_year, years)
    elif page == "Customization Mix":
        page_customization(f, lxm, py_lxm, ytd, py_ytd, reference_date, analysis_year, roll_months, lxm_s, lxm_e)
    elif page == "Category Deep Dive":
        page_category(f, lxm, py_lxm, ytd, py_ytd, reference_date, analysis_year, roll_months, lxm_s, lxm_e)
    elif page == "Customer Intelligence":
        page_customer(f, lxm, py_lxm, ytd, py_ytd, reference_date, analysis_year, roll_months)
    elif page == "Calendar Analysis":
        page_calendar(f, analysis_year, years, monthly_targets)


# ═════════════════════════════════════════════
# PAGE 1: EXECUTIVE SUMMARY
# ═════════════════════════════════════════════

def page_executive(f, lxm, py_lxm, ytd, py_ytd, ref_date, year, monthly_targets, lxm_s, lxm_e, roll_months):
    st.title("Executive Summary")
    st.caption(f"Status as of {ref_date:%B %d, %Y} | Rolling Period: {roll_months} Months")

    lxm_rev = lxm["Umsatz Corrected"].sum()
    py_lxm_rev = py_lxm["Umsatz Corrected"].sum()
    ytd_rev = ytd["Umsatz Corrected"].sum()
    py_ytd_rev = py_ytd["Umsatz Corrected"].sum()
    lxm_qty = lxm["Qty Corrected"].sum()
    py_lxm_qty = py_lxm["Qty Corrected"].sum()
    ytd_qty = ytd["Qty Corrected"].sum()
    py_ytd_qty = py_ytd["Qty Corrected"].sum()
    lxm_txn = lxm["Belegnr."].nunique() if "Belegnr." in lxm.columns else len(lxm)
    py_lxm_txn = py_lxm["Belegnr."].nunique() if "Belegnr." in py_lxm.columns else len(py_lxm)
    ytd_txn = ytd["Belegnr."].nunique() if "Belegnr." in ytd.columns else len(ytd)
    py_ytd_txn = py_ytd["Belegnr."].nunique() if "Belegnr." in py_ytd.columns else len(py_ytd)

    # Row 1: Revenue & Quantity with YoY deltas
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric(f"L{roll_months}M Revenue", fmt_c(lxm_rev), f"{fmt_p(sdiv(lxm_rev - py_lxm_rev, abs(py_lxm_rev)))} vs PY")
    with c2:
        st.metric("YTD Revenue", fmt_c(ytd_rev), f"{fmt_p(sdiv(ytd_rev - py_ytd_rev, abs(py_ytd_rev)))} vs PY")
    with c3:
        st.metric(f"L{roll_months}M Quantity", f"{lxm_qty:,.0f}", f"{fmt_p(sdiv(lxm_qty - py_lxm_qty, abs(py_lxm_qty)))} vs PY")
    with c4:
        st.metric("YTD Quantity", f"{ytd_qty:,.0f}", f"{fmt_p(sdiv(ytd_qty - py_ytd_qty, abs(py_ytd_qty)))} vs PY")

    c5, c6, c7, c8 = st.columns(4)
    with c5:
        bespoke_share = sdiv(lxm[lxm["Customization"] == "Bespoke"]["Umsatz Corrected"].sum(), lxm_rev)
        bespoke_str = f"{bespoke_share:.0%}" if not pd.isna(bespoke_share) else "—"
        st.metric("Bespoke Share", bespoke_str)
    with c6:
        aov = sdiv(ytd_rev, ytd_txn)
        py_aov = sdiv(py_ytd_rev, py_ytd_txn)
        st.metric("Avg Order Value", fmt(aov), f"{fmt_p(sdiv(aov - py_aov, abs(py_aov)))} vs PY")
    with c7:
        st.metric("YTD Transactions", f"{ytd_txn:,}", f"{fmt_p(sdiv(ytd_txn - py_ytd_txn, abs(py_ytd_txn)))} vs PY")
    with c8:
        st.metric(f"L{roll_months}M Transactions", f"{lxm_txn:,}", f"{fmt_p(sdiv(lxm_txn - py_lxm_txn, abs(py_lxm_txn)))} vs PY")

    st.markdown("---")

    # Current month gauge + pace
    cur_month = ref_date.month
    month_name = MONTH_FULL[cur_month - 1]
    target = monthly_targets.get(cur_month, 25000.0)
    mtd = filt_month(f, year, cur_month)
    mtd = mtd[mtd["Belegdatum"].dt.date <= ref_date]  # Only count revenue up to reference date
    mtd_rev = mtd["Umsatz Corrected"].sum()
    days_in_m = calendar.monthrange(year, cur_month)[1]
    days_elapsed = min(ref_date.day, days_in_m)

    st.header(f"{month_name} {year} Target Progress")
    g1, g2 = st.columns([1, 2])
    with g1:
        st.plotly_chart(make_gauge(mtd_rev, target, f"{month_name} Target"), use_container_width=True)
        st.caption(f"As of {ref_date:%B %d, %Y}")
    with g2:
        daily = mtd.groupby("DayOfMonth")["Umsatz Corrected"].sum()
        daily_vals = [daily.get(d, 0) for d in range(1, days_elapsed + 1)]
        daily_tgt = [target / days_in_m] * days_elapsed
        st.plotly_chart(pace_chart(daily_vals, daily_tgt,
                                   [str(d) for d in range(1, days_elapsed + 1)],
                                   days_in_month=days_in_m, target_total=target), use_container_width=True)

    st.markdown("---")

    # Sparklines + donut row
    st.header("Trends at a Glance")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown("**Monthly Revenue Trend**")
        monthly_rev = f[f["Year"] == year].groupby("MonthNum")["Umsatz Corrected"].sum().sort_index()
        if len(monthly_rev) > 1:
            st.plotly_chart(sparkline(monthly_rev.values, COMPANY_RED, 80), use_container_width=True)
        else:
            styled_info("Not enough months yet.")
    with s2:
        st.markdown("**Weekly Revenue Trend**")
        weekly_rev = f[(f["Year"] == year)].groupby("ISOWeekNum")["Umsatz Corrected"].sum().sort_index().tail(12)
        if len(weekly_rev) > 1:
            st.plotly_chart(sparkline(weekly_rev.values, "#636e72", 80), use_container_width=True)
        else:
            styled_info("Not enough weeks yet.")
    with s3:
        st.markdown("**Customization Donut**")
        cust_data = lxm.groupby("Customization")["Umsatz Corrected"].sum().reset_index()
        if len(cust_data) > 0:
            fig = px.pie(cust_data, values="Umsatz Corrected", names="Customization", hole=0.55,
                         color="Customization", color_discrete_map=CUST_COLORS)
            fig.update_layout(height=120, margin=dict(t=5, b=5, l=5, r=5), showlegend=True,
                              legend=dict(orientation="h", y=-0.1), paper_bgcolor="rgba(0,0,0,0)")
            fig.update_traces(textinfo="percent+label", textfont_size=10)
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # YoY Snapshot
    st.header("Year-over-Year Snapshot")
    rows = [
        yoy_row(f"L{roll_months}M Revenue", lxm_rev, py_lxm_rev),
        yoy_row(f"L{roll_months}M Quantity", lxm_qty, py_lxm_qty),
        yoy_row("YTD Revenue", ytd_rev, py_ytd_rev),
        yoy_row("YTD Quantity", ytd_qty, py_ytd_qty),
    ]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    st.markdown("---")

    # ── Sequential Revenue Chart ──
    st.header("Revenue Timeline — Monthly Sequence")

    # Year selector — user picks which years to include
    available_years = sorted(f["Belegdatum"].dt.year.dropna().unique())
    default_years = [y for y in available_years if y >= 2024]
    if not default_years:
        default_years = available_years[-3:] if len(available_years) >= 3 else available_years
    selected_years = st.multiselect("Years to display", available_years, default=default_years, key="seq_years")

    if not selected_years:
        styled_info("Select at least one year above.")
        return
    start_ts = pd.Timestamp(f"{min(selected_years)}-01-01")
    seq_data = f[(f["Belegdatum"] >= start_ts) & (f["Belegdatum"].dt.year.isin(selected_years))].copy()
    if len(seq_data) > 0:
        seq_data["YM"] = seq_data["Belegdatum"].dt.to_period("M")
        seq_monthly = seq_data.groupby("YM")["Umsatz Corrected"].sum().sort_index().reset_index()
        seq_monthly["date"] = seq_monthly["YM"].dt.to_timestamp()
        seq_monthly["year"] = seq_monthly["date"].dt.year
        seq_monthly["month"] = seq_monthly["date"].dt.month
        seq_monthly["label"] = seq_monthly["date"].dt.strftime("%b %Y")

        # Year-specific colours (extend if needed)
        SEQ_YEAR_COLORS = {2024: "#d63031", 2025: "#e17055", 2026: COMPANY_RED, 2027: "#8e1010", 2028: "#636e72"}

        fig_seq = go.Figure()

        # Background shading for each semester
        all_years = sorted(seq_monthly["year"].unique())
        sem_colors = ["rgba(248,249,250,0.6)", "rgba(233,236,239,0.45)"]
        for yr in all_years:
            for sem_idx, (sm, em) in enumerate([(1, 6), (7, 12)]):
                s_start = pd.Timestamp(f"{yr}-{sm:02d}-01")
                if em == 12:
                    s_end = pd.Timestamp(f"{yr}-12-31")
                else:
                    s_end = pd.Timestamp(f"{yr}-{em + 1:02d}-01") - pd.Timedelta(days=1)
                fig_seq.add_vrect(
                    x0=s_start, x1=s_end,
                    fillcolor=sem_colors[sem_idx],
                    layer="below", line_width=0,
                )
                # Semester label at top
                mid = s_start + (s_end - s_start) / 2
                fig_seq.add_annotation(
                    x=mid, y=1.06, yref="paper",
                    text=f"<b>{'H1' if sem_idx == 0 else 'H2'} {yr}</b>",
                    showarrow=False, font=dict(size=10, color="#888"),
                )

        # Year separator vertical lines
        for yr in all_years[1:]:
            fig_seq.add_vline(x=pd.Timestamp(f"{yr}-01-01"), line_width=2,
                              line_dash="solid", line_color="#636e72", opacity=0.5)

        # Plot each year as its own coloured trace, bridging into the next year's first point
        for i, yr in enumerate(all_years):
            yr_slice = seq_monthly[seq_monthly["year"] == yr].copy()
            clr = SEQ_YEAR_COLORS.get(yr, "#636e72")

            # Prepend last point of previous year so the line connects seamlessly
            if i > 0:
                prev_slice = seq_monthly[seq_monthly["year"] == all_years[i - 1]]
                if len(prev_slice) > 0:
                    bridge = prev_slice.iloc[[-1]].copy()
                    yr_slice = pd.concat([bridge, yr_slice], ignore_index=True)

            fig_seq.add_trace(go.Scatter(
                x=yr_slice["date"], y=yr_slice["Umsatz Corrected"],
                mode="lines+markers",
                name=str(yr),
                line=dict(color=clr, width=3),
                marker=dict(size=7, color=clr),
                hovertemplate="%{x|%b %Y}: €%{y:,.0f}<extra>" + str(yr) + "</extra>",
            ))

        # Overall linear trendline
        x_num = (seq_monthly["date"] - seq_monthly["date"].min()).dt.days.values.astype(float)
        y_vals = seq_monthly["Umsatz Corrected"].values
        if len(x_num) > 1:
            coeffs = np.polyfit(x_num, y_vals, 1)
            trend_y = np.polyval(coeffs, x_num)
            fig_seq.add_trace(go.Scatter(
                x=seq_monthly["date"], y=trend_y,
                mode="lines", name="Trend",
                line=dict(color="#636e72", width=2, dash="dash"),
                hoverinfo="skip",
            ))

        fig_seq.update_layout(
            template=PLOTLY_TEMPLATE, height=420,
            yaxis=dict(tickprefix=EURO, tickformat=",.0f", title="Monthly Revenue"),
            xaxis=dict(title="", dtick="M1", tickformat="%b\n%Y", tickangle=0),
            legend=dict(orientation="h", y=-0.18, x=0.5, xanchor="center"),
            margin=dict(t=50, b=60, l=60, r=20),
            hovermode="x unified",
        )
        st.plotly_chart(fig_seq, use_container_width=True)
    else:
        styled_info("No data from Jan 2024 onwards to display.")


# ═════════════════════════════════════════════
# PAGE 2: WEEKLY REPORT
# ═════════════════════════════════════════════

def page_weekly(f, year, ref_date, monthly_targets, roll_months, cutoff_day):
    st.title("Weekly Analysis")

    weeks = sorted(f[f["Year"] == year]["ISOWeekNum"].unique())
    if len(weeks) == 0:
        styled_warning("No data for selected year.")
        return
    sel_week = st.selectbox("Select Week", weeks, index=len(weeks) - 1, format_func=lambda w: f"Week {w}")

    cy = filt_week(f, year, sel_week)
    py = filt_week(f, year - 1, sel_week)

    # Compute actual ISO calendar week dates (not just last transaction date)
    import datetime as dt_mod
    try:
        iso_ws = dt_mod.datetime.strptime(f"{year}-W{sel_week:02d}-1", "%G-W%V-%u").date()
        iso_we = iso_ws + timedelta(days=6)  # Sunday
    except ValueError:
        iso_ws = iso_we = ref_date

    if len(cy) > 0:
        ws, we = cy["Belegdatum"].min().date(), cy["Belegdatum"].max().date()
    else:
        ws = we = ref_date

    st.caption(f"Week {sel_week}: {iso_ws:%b %d} — {iso_we:%b %d, %Y}")

    # ── Section 1: Performance at a Glance ──
    st.header("1. Performance at a Glance")
    cr = cy["Umsatz Corrected"].sum()
    pr = py["Umsatz Corrected"].sum()
    cq = cy["Qty Corrected"].sum()
    pq = py["Qty Corrected"].sum()
    ct = cy["Belegnr."].nunique() if "Belegnr." in cy.columns else len(cy)
    pt = py["Belegnr."].nunique() if "Belegnr." in py.columns else len(py)
    aov = sdiv(cr, ct)
    py_aov = sdiv(pr, pt)

    k1, k2, k3, k4 = st.columns(4)
    with k1: st.metric("Revenue", fmt(cr), f"{fmt_p(sdiv(cr - pr, abs(pr)))} vs PY")
    with k2: st.metric("Quantity", f"{cq:,.0f}", f"{fmt_p(sdiv(cq - pq, abs(pq)))} vs PY")
    with k3: st.metric("Transactions", f"{ct:,}", f"{ct - pt:+,} vs PY")
    with k4: st.metric("Avg Order Value", fmt(aov), f"{fmt_p(sdiv(aov - py_aov, abs(py_aov)))} vs PY")

    # ── Section 2: Day-by-Day Breakdown ──
    st.header("2. Day-by-Day Breakdown")
    if len(cy) > 0:
        daily = cy.groupby("DayName").agg(
            Revenue=("Umsatz Corrected", "sum"),
            Quantity=("Qty Corrected", "sum"),
            Transactions=("Belegnr.", "nunique")
        ).reindex([d for d in DAY_ORDER if d in cy["DayName"].values]).reset_index()
        daily.columns = ["Day", "Revenue", "Quantity", "Transactions"]

        fig = go.Figure()
        fig.add_trace(go.Bar(x=daily["Day"], y=daily["Revenue"], name="Revenue",
                             marker_color=COMPANY_RED, text=daily["Revenue"].apply(lambda v: fmt(v)),
                             textposition="outside",
                             hovertemplate="%{x}: €%{y:,.0f}<extra></extra>"))
        fig.update_layout(template=PLOTLY_TEMPLATE, height=350,
                          yaxis=dict(tickprefix=EURO, tickformat=",.0f"),
                          margin=dict(t=20, b=30))
        st.plotly_chart(fig, use_container_width=True)

        daily_display = daily.copy()
        daily_display["Revenue"] = daily_display["Revenue"].apply(lambda v: fmt(v))
        st.dataframe(daily_display, use_container_width=True, hide_index=True)

        zero_days = [d for d in DAY_ORDER if d not in cy["DayName"].values]
        if zero_days:
            styled_warning(f"Zero-revenue days: {', '.join(zero_days)}")
    else:
        styled_info("No transactions this week.")

    # ── Section 3: Standard vs Bespoke ──
    st.header("3. Standard vs Bespoke")
    if len(cy) > 0:
        cust = cy.groupby("Customization").agg(
            Revenue=("Umsatz Corrected", "sum"),
            Quantity=("Qty Corrected", "sum")
        ).reset_index()
        cust_py = py.groupby("Customization").agg(Revenue=("Umsatz Corrected", "sum")).reset_index()

        cb, cb2 = st.columns(2)
        with cb:
            fig = px.pie(cust, values="Revenue", names="Customization", hole=0.5,
                         color="Customization", color_discrete_map=CUST_COLORS)
            fig.update_layout(height=280, margin=dict(t=10, b=10), paper_bgcolor="rgba(0,0,0,0)")
            fig.update_traces(textinfo="percent+label+value", texttemplate="%{label}<br>%{percent}<br>€%{value:,.0f}")
            st.plotly_chart(fig, use_container_width=True)
        with cb2:
            for _, row in cust.iterrows():
                ctype = row["Customization"]
                rev = row["Revenue"]
                py_rev_val = cust_py.loc[cust_py["Customization"] == ctype, "Revenue"]
                py_rev = py_rev_val.values[0] if len(py_rev_val) > 0 else 0
                yoy_chg = sdiv(rev - py_rev, abs(py_rev))
                yoy_str = f"{fmt_p(yoy_chg)} vs PY" if not pd.isna(yoy_chg) else "N/A"
                st.metric(ctype, fmt(rev), yoy_str)

    # ── Section 4: Category Performance ──
    st.header("4. Category Performance")
    if len(cy) > 0:
        cat_cy = cy.groupby("Category EN")["Umsatz Corrected"].sum().sort_values(ascending=False).reset_index()
        cat_cy.columns = ["Category", "Revenue"]
        cat_py = py.groupby("Category EN")["Umsatz Corrected"].sum().reset_index()
        cat_py.columns = ["Category", "PY Revenue"]
        cat_merged = cat_cy.merge(cat_py, on="Category", how="left").fillna(0)
        cat_merged["YoY"] = cat_merged.apply(lambda r: sdiv(r["Revenue"] - r["PY Revenue"], abs(r["PY Revenue"])), axis=1)
        total_rev = cat_merged["Revenue"].sum()
        cat_merged["Share"] = cat_merged["Revenue"] / total_rev if total_rev > 0 else 0

        fig = px.bar(cat_merged, x="Revenue", y="Category", orientation="h",
                     color_discrete_sequence=[COMPANY_RED])
        fig.update_layout(template=PLOTLY_TEMPLATE, height=max(300, len(cat_merged) * 35),
                          yaxis=dict(categoryorder="total ascending"),
                          xaxis=dict(tickprefix=EURO, tickformat=",.0f"),
                          margin=dict(t=10, b=20))
        st.plotly_chart(fig, use_container_width=True)

        cat_display = cat_merged.copy()
        cat_display["Revenue"] = cat_display["Revenue"].apply(lambda v: fmt(v))
        cat_display["PY Revenue"] = cat_display["PY Revenue"].apply(lambda v: fmt(v))
        cat_display["YoY"] = cat_display["YoY"].apply(lambda v: fmt_p(v))
        cat_display["Share"] = cat_display["Share"].apply(lambda v: f"{v:.0%}" if not pd.isna(v) else "—")
        st.dataframe(cat_display, use_container_width=True, hide_index=True)

    # ── Section 5: Monthly Target & On-Track ──
    st.header("5. Monthly Target & On-Track Analysis")
    # Use week START month for target lookup (matching Excel: MONTH($AX$5))
    cur_month = iso_ws.month
    month_name = MONTH_FULL[cur_month - 1]
    month_default_target = monthly_targets.get(cur_month, 25000.0)
    target = st.number_input(f"Target for {month_name}", value=month_default_target, key="weekly_target")

    # Match Excel: MTD = all revenue in the month up to MIN(week_end, month_end)
    days_in_m = calendar.monthrange(year, cur_month)[1]
    month_end = date(year, cur_month, days_in_m)
    pace_cutoff = min(iso_we, month_end)  # Clamp week end to month end
    days_elapsed = pace_cutoff.day
    pace_target = target * (days_elapsed / days_in_m)

    mtd = filt_month(f, year, cur_month)
    mtd = mtd[mtd["Belegdatum"].dt.date <= pace_cutoff]  # Revenue up to pace cutoff
    mtd_rev = mtd["Umsatz Corrected"].sum()

    on_track = mtd_rev >= pace_target
    is_month_end = days_elapsed >= (days_in_m - 4)

    pct_of_pace = sdiv(mtd_rev, pace_target)
    pct_str = f"{pct_of_pace:.0%}" if not pd.isna(pct_of_pace) else "—"

    if on_track:
        ahead = fmt(mtd_rev - pace_target)
        st.markdown(f'<div class="status-on-track">✅ ON TRACK — {pct_str} of linear pace. Currently {ahead} ahead.</div>', unsafe_allow_html=True)
    elif is_month_end and not on_track:
        shortfall = fmt(target - mtd_rev)
        st.markdown(f'<div class="status-missed">❌ TARGET MISSED — Reached {fmt(mtd_rev)} of {fmt(target)} target. Missed by {shortfall}.</div>', unsafe_allow_html=True)
    elif mtd_rev >= pace_target * 0.85:
        st.markdown(f'<div class="status-close">⚠️ SLIGHTLY BEHIND — {pct_str} of pace. Within striking distance.</div>', unsafe_allow_html=True)
    else:
        behind = fmt(pace_target - mtd_rev)
        st.markdown(f'<div class="status-behind">❌ BEHIND — {pct_str} of pace. Currently {behind} below target pace.</div>', unsafe_allow_html=True)

    g1, g2 = st.columns([1, 2])
    with g1:
        st.plotly_chart(make_gauge(mtd_rev, target, f"{month_name} Target"), use_container_width=True)
    with g2:
        daily_mtd = mtd.groupby("DayOfMonth")["Umsatz Corrected"].sum()
        daily_vals = [daily_mtd.get(d, 0) for d in range(1, days_elapsed + 1)]
        daily_tgt = [target / days_in_m] * days_elapsed
        st.plotly_chart(pace_chart(daily_vals, daily_tgt,
                                   [str(d) for d in range(1, days_elapsed + 1)],
                                   days_in_month=days_in_m, target_total=target), use_container_width=True)

    # Monthly recap: weekly progression
    st.subheader(f"{month_name} Weekly Progression")
    month_data = filt_month(f, year, cur_month)
    if len(month_data) > 0:
        weekly_prog = month_data.groupby("ISOWeekNum").agg(
            Revenue=("Umsatz Corrected", "sum"),
            Quantity=("Qty Corrected", "sum"),
            Transactions=("Belegnr.", "nunique")
        ).reset_index()
        weekly_prog.columns = ["Week", "Revenue", "Quantity", "Transactions"]
        weekly_prog["Cumulative"] = weekly_prog["Revenue"].cumsum()

        fig = go.Figure()
        fig.add_trace(go.Bar(x=weekly_prog["Week"].apply(lambda w: f"W{w}"), y=weekly_prog["Revenue"],
                             name="Weekly Revenue", marker_color=COMPANY_RED,
                             hovertemplate="Weekly: €%{y:,.0f}<extra></extra>"))
        fig.add_trace(go.Scatter(x=weekly_prog["Week"].apply(lambda w: f"W{w}"), y=weekly_prog["Cumulative"],
                                 name="Cumulative", mode="lines+markers",
                                 line=dict(color="#636e72", width=2), yaxis="y2",
                                 hovertemplate="Cumulative: €%{y:,.0f}<extra></extra>"))
        fig.update_layout(template=PLOTLY_TEMPLATE, height=300,
                          yaxis=dict(tickprefix=EURO, tickformat=",.0f", title="Weekly"),
                          yaxis2=dict(tickprefix=EURO, tickformat=",.0f", title="Cumulative",
                                      overlaying="y", side="right"),
                          margin=dict(t=20, b=30), legend=dict(x=0.02, y=0.98))
        st.plotly_chart(fig, use_container_width=True)

        wp_display = weekly_prog.copy()
        wp_display["Revenue"] = wp_display["Revenue"].apply(lambda v: fmt(v))
        wp_display["Cumulative"] = wp_display["Cumulative"].apply(lambda v: fmt(v))
        st.dataframe(wp_display, use_container_width=True, hide_index=True)

    # ── Section 6: YTD Overview ──
    st.header("6. YTD Overview")
    ytd_data = filt_ytd(f, we)
    py_ytd_data = filt_ytd_py(f, we)
    ytd_r = ytd_data["Umsatz Corrected"].sum()
    py_ytd_r = py_ytd_data["Umsatz Corrected"].sum()
    ytd_q = ytd_data["Qty Corrected"].sum()
    py_ytd_q = py_ytd_data["Qty Corrected"].sum()
    ytd_t = ytd_data["Belegnr."].nunique() if "Belegnr." in ytd_data.columns else len(ytd_data)
    py_ytd_t = py_ytd_data["Belegnr."].nunique() if "Belegnr." in py_ytd_data.columns else len(py_ytd_data)

    y1, y2, y3 = st.columns(3)
    with y1: st.metric("YTD Revenue", fmt_c(ytd_r), f"{fmt_p(sdiv(ytd_r - py_ytd_r, abs(py_ytd_r)))} vs PY")
    with y2: st.metric("YTD Quantity", f"{ytd_q:,.0f}", f"{fmt_p(sdiv(ytd_q - py_ytd_q, abs(py_ytd_q)))} vs PY")
    with y3: st.metric("YTD Transactions", f"{ytd_t:,}", f"{fmt_p(sdiv(ytd_t - py_ytd_t, abs(py_ytd_t)))} vs PY")


# ═════════════════════════════════════════════
# PAGE 3: LXM vs YTD
# ═════════════════════════════════════════════

def page_lxm(f, lxm, py_lxm, ytd, py_ytd, ref_date, lxm_s, lxm_e, roll_months, cutoff_day):
    st.title(f"L{roll_months}M vs YTD Analysis")
    st.caption(f"Rolling Window: {lxm_s:%d %b %Y} — {lxm_e:%d %b %Y} (cutoff day: {cutoff_day})")

    lr = lxm["Umsatz Corrected"].sum()
    plr = py_lxm["Umsatz Corrected"].sum()
    yr = ytd["Umsatz Corrected"].sum()
    pyr = py_ytd["Umsatz Corrected"].sum()
    lq = lxm["Qty Corrected"].sum()
    plq = py_lxm["Qty Corrected"].sum()
    yq = ytd["Qty Corrected"].sum()
    pyq = py_ytd["Qty Corrected"].sum()
    k1, k2, k3, k4 = st.columns(4)
    with k1: st.metric(f"L{roll_months}M Revenue", fmt_c(lr), f"{fmt_p(sdiv(lr - plr, abs(plr)))} vs PY")
    with k2: st.metric("YTD Revenue", fmt_c(yr), f"{fmt_p(sdiv(yr - pyr, abs(pyr)))} vs PY")
    with k3: st.metric(f"L{roll_months}M Quantity", f"{lq:,.0f}", f"{fmt_p(sdiv(lq - plq, abs(plq)))} vs PY")
    with k4: st.metric("YTD Quantity", f"{yq:,.0f}", f"{fmt_p(sdiv(yq - pyq, abs(pyq)))} vs PY")

    st.markdown("---")

    st.header("Summary Comparison")
    rows = [
        yoy_row(f"L{roll_months}M Revenue", lr, plr),
        yoy_row(f"L{roll_months}M Quantity", lq, plq),
        yoy_row("YTD Revenue", yr, pyr),
        yoy_row("YTD Quantity", yq, pyq),
    ]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    st.markdown("---")

    st.header("Customization Breakdown")
    cb1, cb2 = st.columns(2)
    with cb1:
        st.subheader(f"L{roll_months}M")
        cust_lxm = lxm.groupby("Customization")["Umsatz Corrected"].sum().reset_index()
        if len(cust_lxm) > 0:
            fig = px.pie(cust_lxm, values="Umsatz Corrected", names="Customization", hole=0.5,
                         color="Customization", color_discrete_map=CUST_COLORS)
            fig.update_layout(height=280, margin=dict(t=10, b=10), paper_bgcolor="rgba(0,0,0,0)")
            fig.update_traces(textinfo="percent+label")
            st.plotly_chart(fig, use_container_width=True)
    with cb2:
        st.subheader("YTD")
        cust_ytd = ytd.groupby("Customization")["Umsatz Corrected"].sum().reset_index()
        if len(cust_ytd) > 0:
            fig = px.pie(cust_ytd, values="Umsatz Corrected", names="Customization", hole=0.5,
                         color="Customization", color_discrete_map=CUST_COLORS)
            fig.update_layout(height=280, margin=dict(t=10, b=10), paper_bgcolor="rgba(0,0,0,0)")
            fig.update_traces(textinfo="percent+label")
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    st.header("Category Performance Matrix")
    cat_lxm = lxm.groupby("Category EN")["Umsatz Corrected"].sum().reset_index()
    cat_lxm.columns = ["Category", f"L{roll_months}M"]
    cat_py_lxm = py_lxm.groupby("Category EN")["Umsatz Corrected"].sum().reset_index()
    cat_py_lxm.columns = ["Category", f"PY L{roll_months}M"]
    cat_ytd_g = ytd.groupby("Category EN")["Umsatz Corrected"].sum().reset_index()
    cat_ytd_g.columns = ["Category", "YTD"]
    cat_py_ytd_g = py_ytd.groupby("Category EN")["Umsatz Corrected"].sum().reset_index()
    cat_py_ytd_g.columns = ["Category", "PY YTD"]

    cat_matrix = cat_lxm.merge(cat_py_lxm, on="Category", how="outer") \
                        .merge(cat_ytd_g, on="Category", how="outer") \
                        .merge(cat_py_ytd_g, on="Category", how="outer").fillna(0)

    cat_matrix[f"L{roll_months}M YoY"] = cat_matrix.apply(
        lambda r: sdiv(r[f"L{roll_months}M"] - r[f"PY L{roll_months}M"], abs(r[f"PY L{roll_months}M"])), axis=1)
    cat_matrix["YTD YoY"] = cat_matrix.apply(lambda r: sdiv(r["YTD"] - r["PY YTD"], abs(r["PY YTD"])), axis=1)
    cat_matrix = cat_matrix.sort_values(f"L{roll_months}M", ascending=False)

    cat_display = cat_matrix.copy()
    for col in [f"L{roll_months}M", f"PY L{roll_months}M", "YTD", "PY YTD"]:
        cat_display[col] = cat_display[col].apply(lambda v: fmt(v))
    cat_display[f"L{roll_months}M YoY"] = cat_display[f"L{roll_months}M YoY"].apply(lambda v: fmt_p(v))
    cat_display["YTD YoY"] = cat_display["YTD YoY"].apply(lambda v: fmt_p(v))
    st.dataframe(cat_display, use_container_width=True, hide_index=True)

    st.markdown("---")

    st.header(f"Monthly Revenue in L{roll_months}M Window")
    lxm_monthly = lxm.groupby(lxm["Belegdatum"].dt.to_period("M"))["Umsatz Corrected"].sum().reset_index()
    lxm_monthly.columns = ["Month", "Revenue"]
    lxm_monthly["Month"] = lxm_monthly["Month"].astype(str)

    if len(lxm_monthly) > 0:
        fig = px.bar(lxm_monthly, x="Month", y="Revenue", color_discrete_sequence=[COMPANY_RED],
                     text=lxm_monthly["Revenue"].apply(lambda v: fmt_c(v)))
        fig.update_layout(template=PLOTLY_TEMPLATE, height=350,
                          yaxis=dict(tickprefix=EURO, tickformat=",.0f"),
                          margin=dict(t=20, b=30))
        fig.update_traces(textposition="outside")
        st.plotly_chart(fig, use_container_width=True)


# ═════════════════════════════════════════════
# PAGE 4: MONTHLY TRENDS
# ═════════════════════════════════════════════

def page_monthly(f, year, years):
    st.title("Monthly Revenue Trends")

    st.header("Year-over-Year Monthly Comparison")
    sel_years = st.multiselect("Compare Years", years, default=[y for y in years if y >= year - 2])
    if not sel_years:
        styled_warning("Select at least one year.")
        return

    monthly = f[f["Year"].isin(sel_years)].groupby(["Year", "MonthNum"])["Umsatz Corrected"].sum().reset_index()
    monthly["Mon"] = monthly["MonthNum"].apply(lambda m: MONTH_SHORT[m - 1])

    fig = go.Figure()
    for y in sorted(sel_years):
        yd = monthly[monthly["Year"] == y].sort_values("MonthNum")
        color = YEAR_COLORS.get(y, "#636e72")
        width = 3 if y == year else 1.5
        fig.add_trace(go.Scatter(x=yd["Mon"], y=yd["Umsatz Corrected"], mode="lines+markers",
                                 name=str(y), line=dict(color=color, width=width),
                                 hovertemplate=f"{y}: €%{{y:,.0f}}<extra></extra>"))
    fig.update_layout(template=PLOTLY_TEMPLATE, height=450,
                      yaxis=dict(tickprefix=EURO, tickformat=",.0f", title="Revenue"),
                      xaxis=dict(title=""), legend=dict(x=0.02, y=0.98),
                      margin=dict(t=20, b=30), hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    st.header("Monthly Revenue Table")
    pivot = f[f["Year"].isin(sel_years)].groupby(["Year", "MonthNum"])["Umsatz Corrected"].sum().unstack(level=0)
    pivot.index = pivot.index.map(lambda m: MONTH_SHORT[m - 1])
    total_row = pivot.sum()
    pivot.loc["TOTAL"] = total_row
    styled = pivot.map(lambda v: fmt(v) if not pd.isna(v) else "—")
    st.dataframe(styled, use_container_width=True)

    st.markdown("---")

    if len(sel_years) >= 2:
        st.header("Year-over-Year Growth (%)")
        yoy_table = pd.DataFrame(index=pivot.index)
        sorted_years = sorted(sel_years)
        for i in range(1, len(sorted_years)):
            prev_y = sorted_years[i - 1]
            curr_y = sorted_years[i]
            if prev_y in pivot.columns and curr_y in pivot.columns:
                yoy_table[f"{curr_y} vs {prev_y}"] = pivot.apply(
                    lambda row: fmt_p(sdiv(row.get(curr_y, 0) - row.get(prev_y, 0), abs(row.get(prev_y, 0)))), axis=1)
        st.dataframe(yoy_table, use_container_width=True)

    st.markdown("---")

    st.header("Cumulative Revenue")
    fig2 = go.Figure()
    for y in sorted(sel_years):
        yd = f[f["Year"] == y].groupby("MonthNum")["Umsatz Corrected"].sum().sort_index().cumsum()
        color = YEAR_COLORS.get(y, "#636e72")
        width = 3 if y == year else 1.5
        months_labels = [MONTH_SHORT[m - 1] for m in yd.index]
        fig2.add_trace(go.Scatter(x=months_labels, y=yd.values, mode="lines+markers",
                                  name=str(y), line=dict(color=color, width=width),
                                  hovertemplate=f"{y}: €%{{y:,.0f}}<extra></extra>"))
    fig2.update_layout(template=PLOTLY_TEMPLATE, height=400,
                       yaxis=dict(tickprefix=EURO, tickformat=",.0f", title="Cumulative Revenue"),
                       margin=dict(t=20, b=30), hovermode="x unified")
    st.plotly_chart(fig2, use_container_width=True)


# ═════════════════════════════════════════════
# PAGE 5: CUSTOMIZATION MIX
# ═════════════════════════════════════════════

def page_customization(f, lxm, py_lxm, ytd, py_ytd, ref_date, year, roll_months, lxm_s, lxm_e):
    st.title("Customization Mix Analysis")
    st.caption(f"L{roll_months}M: {lxm_s:%d %b %Y} — {lxm_e:%d %b %Y}")

    st.header("Revenue by Customization Type")
    types = ["Bespoke", "Standard", "Other"]
    cols = st.columns(len(types))
    for i, t in enumerate(types):
        rev = lxm[lxm["Customization"] == t]["Umsatz Corrected"].sum()
        py_rev = py_lxm[py_lxm["Customization"] == t]["Umsatz Corrected"].sum()
        with cols[i]:
            st.metric(t, fmt_c(rev), f"{fmt_p(sdiv(rev - py_rev, abs(py_rev)))} vs PY")

    st.markdown("---")

    st.header("Customization Mix Evolution")
    monthly_cust = f[f["Year"].isin([year, year - 1])].copy()
    monthly_cust["Period"] = monthly_cust["Belegdatum"].dt.to_period("M").astype(str)
    pivot_cust = monthly_cust.groupby(["Period", "Customization"])["Umsatz Corrected"].sum().reset_index()

    fig = px.area(pivot_cust, x="Period", y="Umsatz Corrected", color="Customization",
                  color_discrete_map=CUST_COLORS, groupnorm="percent")
    fig.update_layout(template=PLOTLY_TEMPLATE, height=400,
                      yaxis=dict(title="Share %", tickformat=".0%"),
                      xaxis=dict(title=""), margin=dict(t=20, b=30))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    st.header("Absolute Revenue by Month & Type")
    fig2 = px.bar(pivot_cust, x="Period", y="Umsatz Corrected", color="Customization",
                  color_discrete_map=CUST_COLORS, barmode="stack")
    fig2.update_layout(template=PLOTLY_TEMPLATE, height=400,
                       yaxis=dict(tickprefix=EURO, tickformat=",.0f", title="Revenue"),
                       xaxis=dict(title=""), margin=dict(t=20, b=30))
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    st.header("Average Selling Price by Type")
    asp_data = []
    for t in types:
        lxm_t = lxm[lxm["Customization"] == t]
        py_t = py_lxm[py_lxm["Customization"] == t]
        asp_cy = sdiv(lxm_t["Umsatz Corrected"].sum(), lxm_t["Qty Corrected"].sum())
        asp_py = sdiv(py_t["Umsatz Corrected"].sum(), py_t["Qty Corrected"].sum())
        asp_data.append({"Type": t, f"L{roll_months}M ASP": fmt(asp_cy),
                         f"PY L{roll_months}M ASP": fmt(asp_py),
                         "YoY": fmt_p(sdiv(asp_cy - asp_py, abs(asp_py))) if not (pd.isna(asp_cy) or pd.isna(asp_py)) else "—"})
    st.dataframe(pd.DataFrame(asp_data), use_container_width=True, hide_index=True)


# ═════════════════════════════════════════════
# PAGE 6: CATEGORY DEEP DIVE
# ═════════════════════════════════════════════

def page_category(f, lxm, py_lxm, ytd, py_ytd, ref_date, year, roll_months, lxm_s, lxm_e):
    st.title("Category Deep Dive")
    st.caption(f"L{roll_months}M: {lxm_s:%d %b %Y} — {lxm_e:%d %b %Y}")

    st.header("Revenue by Category")
    cat = lxm.groupby("Category EN").agg(
        Revenue=("Umsatz Corrected", "sum"),
        Quantity=("Qty Corrected", "sum"),
        Transactions=("Belegnr.", "nunique"),
    ).sort_values("Revenue", ascending=False).reset_index()
    cat.columns = ["Category", "Revenue", "Quantity", "Transactions"]

    cat_py = py_lxm.groupby("Category EN")["Umsatz Corrected"].sum().reset_index()
    cat_py.columns = ["Category", "PY Revenue"]
    cat = cat.merge(cat_py, on="Category", how="left").fillna(0)
    cat["YoY"] = cat.apply(lambda r: sdiv(r["Revenue"] - r["PY Revenue"], abs(r["PY Revenue"])), axis=1)

    total_rev = cat["Revenue"].sum()
    cat["Share"] = cat["Revenue"] / total_rev if total_rev > 0 else 0

    fig = px.bar(cat, x="Revenue", y="Category", orientation="h",
                 color_discrete_sequence=[COMPANY_RED],
                 text=cat["Revenue"].apply(lambda v: fmt_c(v)))
    fig.update_layout(template=PLOTLY_TEMPLATE, height=max(400, len(cat) * 40),
                      yaxis=dict(categoryorder="total ascending"),
                      xaxis=dict(tickprefix=EURO, tickformat=",.0f"),
                      margin=dict(t=20, b=20))
    fig.update_traces(textposition="outside")
    st.plotly_chart(fig, use_container_width=True)

    cat_display = cat.copy()
    for col in ["Revenue", "PY Revenue"]:
        cat_display[col] = cat_display[col].apply(lambda v: fmt(v))
    cat_display["YoY"] = cat_display["YoY"].apply(lambda v: fmt_p(v))
    cat_display["Share"] = cat_display["Share"].apply(lambda v: f"{v:.0%}" if not pd.isna(v) else "—")
    st.dataframe(cat_display, use_container_width=True, hide_index=True)

    st.markdown("---")

    st.header("Pareto Analysis (Revenue Concentration)")
    cat_pareto = lxm.groupby("Category EN")["Umsatz Corrected"].sum().sort_values(ascending=False).reset_index()
    cat_pareto.columns = ["Category", "Revenue"]
    cat_pareto["CumPct"] = cat_pareto["Revenue"].cumsum() / cat_pareto["Revenue"].sum()

    fig2 = go.Figure()
    fig2.add_trace(go.Bar(x=cat_pareto["Category"], y=cat_pareto["Revenue"], name="Revenue",
                          marker_color=COMPANY_RED))
    fig2.add_trace(go.Scatter(x=cat_pareto["Category"], y=cat_pareto["CumPct"], name="Cumulative %",
                              mode="lines+markers", line=dict(color="#636e72", width=2),
                              yaxis="y2"))
    fig2.update_layout(template=PLOTLY_TEMPLATE, height=400,
                       yaxis=dict(tickprefix=EURO, tickformat=",.0f", title="Revenue"),
                       yaxis2=dict(tickformat=".0%", title="Cumulative %", overlaying="y",
                                   side="right", range=[0, 1.05]),
                       margin=dict(t=20, b=60), xaxis=dict(tickangle=-45))
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    st.header("Monthly Category Revenue Heatmap")
    cat_monthly = lxm.copy()
    cat_monthly["MonthPeriod"] = cat_monthly["Belegdatum"].dt.to_period("M").astype(str)
    heat = cat_monthly.groupby(["Category EN", "MonthPeriod"])["Umsatz Corrected"].sum().reset_index()
    heat_pivot = heat.pivot(index="Category EN", columns="MonthPeriod", values="Umsatz Corrected").fillna(0)

    if len(heat_pivot) > 0:
        fig3 = px.imshow(heat_pivot.values, x=heat_pivot.columns.tolist(), y=heat_pivot.index.tolist(),
                         color_continuous_scale=["#f8f9fa", COMPANY_RED], aspect="auto",
                         text_auto=".0f")
        fig3.update_layout(height=max(350, len(heat_pivot) * 35), margin=dict(t=20, b=20))
        st.plotly_chart(fig3, use_container_width=True)


# ═════════════════════════════════════════════
# PAGE 7: CUSTOMER INTELLIGENCE
# ═════════════════════════════════════════════

def page_customer(f, lxm, py_lxm, ytd, py_ytd, ref_date, year, roll_months):
    st.title("Customer Intelligence")

    cust_col = "CustomerName"
    if cust_col not in lxm.columns:
        styled_warning("No customer column found in data.")
        return

    st.header(f"Top 10 Customers — L{roll_months}M")
    top = lxm.groupby(cust_col).agg(
        Revenue=("Umsatz Corrected", "sum"),
        Quantity=("Qty Corrected", "sum"),
        Transactions=("Belegnr.", "nunique")
    ).sort_values("Revenue", ascending=False).head(10).reset_index()
    top.columns = ["Customer", "Revenue", "Quantity", "Transactions"]

    total_rev = lxm["Umsatz Corrected"].sum()
    top["Share"] = top["Revenue"] / total_rev if total_rev > 0 else 0

    fig = px.bar(top, x="Revenue", y="Customer", orientation="h",
                 color_discrete_sequence=[COMPANY_RED],
                 text=top["Revenue"].apply(lambda v: fmt_c(v)))
    fig.update_layout(template=PLOTLY_TEMPLATE, height=400,
                      yaxis=dict(categoryorder="total ascending"),
                      xaxis=dict(tickprefix=EURO, tickformat=",.0f"),
                      margin=dict(t=20, b=20))
    fig.update_traces(textposition="outside")
    st.plotly_chart(fig, use_container_width=True)

    top_display = top.copy()
    top_display["Revenue"] = top_display["Revenue"].apply(lambda v: fmt(v))
    top_display["Share"] = top_display["Share"].apply(lambda v: f"{v:.0%}" if not pd.isna(v) else "—")
    st.dataframe(top_display, use_container_width=True, hide_index=True)

    st.markdown("---")

    st.header("Customer Concentration")
    all_cust_rev = lxm.groupby(cust_col)["Umsatz Corrected"].sum().sort_values(ascending=False)
    total_customers = len(all_cust_rev)
    top10_rev = all_cust_rev.head(10).sum()
    top10_pct = sdiv(top10_rev, total_rev)
    top10_str = f"{top10_pct:.0%}" if not pd.isna(top10_pct) else "—"

    c1, c2, c3 = st.columns(3)
    with c1: st.metric("Total Customers", f"{total_customers:,}")
    with c2: st.metric("Top 10 Concentration", top10_str)
    with c3:
        rev_per_cust = sdiv(total_rev, total_customers)
        st.metric("Revenue per Customer", fmt(rev_per_cust))

    st.subheader("Revenue Distribution")
    brackets = [0, 100, 500, 1000, 5000, 10000, float("inf")]
    bracket_labels = ["<€100", "€100-500", "€500-1K", "€1K-5K", "€5K-10K", ">€10K"]
    cust_brackets = pd.cut(all_cust_rev, bins=brackets, labels=bracket_labels)
    bracket_counts = cust_brackets.value_counts().reindex(bracket_labels).fillna(0)

    fig2 = px.bar(x=bracket_labels, y=bracket_counts.values, color_discrete_sequence=[COMPANY_RED],
                  labels={"x": "Revenue Bracket", "y": "Number of Customers"})
    fig2.update_layout(template=PLOTLY_TEMPLATE, height=300, margin=dict(t=20, b=30))
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    st.header("New vs Returning Customers")
    ytd_customers = set(ytd[cust_col].unique())
    prev_years = f[f["Year"] < year]
    prev_customers = set(prev_years[cust_col].unique()) if len(prev_years) > 0 else set()
    new_customers = ytd_customers - prev_customers
    returning_customers = ytd_customers & prev_customers

    n1, n2 = st.columns(2)
    with n1: st.metric("New Customers (YTD)", f"{len(new_customers):,}")
    with n2: st.metric("Returning Customers (YTD)", f"{len(returning_customers):,}")

    new_rev = ytd[ytd[cust_col].isin(new_customers)]["Umsatz Corrected"].sum()
    ret_rev = ytd[ytd[cust_col].isin(returning_customers)]["Umsatz Corrected"].sum()

    nr_data = pd.DataFrame({"Type": ["New", "Returning"], "Revenue": [new_rev, ret_rev]})
    fig3 = px.pie(nr_data, values="Revenue", names="Type", hole=0.5,
                  color_discrete_sequence=[COMPANY_RED, "#636e72"])
    fig3.update_layout(height=280, margin=dict(t=10, b=10), paper_bgcolor="rgba(0,0,0,0)")
    fig3.update_traces(textinfo="percent+label+value", texttemplate="%{label}<br>%{percent}<br>€%{value:,.0f}")
    st.plotly_chart(fig3, use_container_width=True)


# ═════════════════════════════════════════════
# PAGE 8: CALENDAR ANALYSIS
# ═════════════════════════════════════════════

def _render_calendar_html(cal_year, month_num, daily_rev, daily_qty, holidays, compare_year, py_daily_rev, year_data=None):
    """Build a self-contained HTML calendar grid for one month and render via st.components.
    Clicking a day reveals a transaction detail panel below it."""
    import streamlit.components.v1 as components
    import json as _json

    month_days_count = calendar.monthrange(cal_year, month_num)[1]
    first_weekday = date(cal_year, month_num, 1).weekday()  # Mon=0, Sun=6
    max_day_rev = max((v for dd, v in daily_rev.items() if dd.month == month_num), default=1) or 1

    # Build per-day transaction data for the detail panel
    txn_by_day = {}
    if year_data is not None and len(year_data) > 0:
        month_data = year_data[year_data["MonthNum"] == month_num].copy()
        if len(month_data) > 0:
            for day_num in range(1, month_days_count + 1):
                day_df = month_data[month_data["DayOfMonth"] == day_num]
                if len(day_df) == 0:
                    continue
                txns = []
                for _, row in day_df.iterrows():
                    cust = str(row.get("CustomerName", "Unknown"))
                    amt = float(row.get("Umsatz Corrected", 0))
                    prod = str(row.get("Artikel-Kurzbez.", "")) if pd.notna(row.get("Artikel-Kurzbez.")) else ""
                    # Truncate long product names for a clean display
                    if len(prod) > 45:
                        prod = prod[:42] + "..."
                    txns.append({"c": cust, "a": amt, "p": prod})
                # Sort by amount descending
                txns.sort(key=lambda t: t["a"], reverse=True)
                txn_by_day[day_num] = txns

    txn_json = _json.dumps(txn_by_day)

    html = f'''<html><head><style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #fff; }}
    table {{ width: 100%; border-collapse: separate; border-spacing: 3px; table-layout: fixed; }}
    td {{ width: 14.28%; }}
    .cal-header {{ font-weight: 700; color: #888; text-align: center; padding: 6px 4px; font-size: 0.75rem; }}
    .cal-cell {{
        border: 1px solid #e9ecef; border-radius: 6px; padding: 6px 8px;
        min-height: 72px; font-size: 0.8rem; vertical-align: top; overflow: visible;
        cursor: pointer; transition: box-shadow 0.15s;
        position: relative;
    }}
    .cal-cell:hover {{ box-shadow: 0 2px 8px rgba(163,23,23,0.15); }}
    .cal-empty {{ background: #fafafa; border: 1px solid #f0f0f0; border-radius: 6px; min-height: 72px; }}
    .cal-today {{ border: 2px solid {COMPANY_RED} !important; }}
    .txn-panel {{
        display: none; margin-top: 6px; padding: 8px 6px;
        background: #fff; border: 1px solid #e0e0e0; border-radius: 6px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        max-height: 200px; overflow-y: auto;
        font-size: 0.72rem; line-height: 1.45;
    }}
    .txn-panel.open {{ display: block; }}
    .txn-row {{
        padding: 3px 4px; border-bottom: 1px solid #f0f0f0;
    }}
    .txn-row:last-child {{ border-bottom: none; }}
    .txn-top {{
        display: flex; justify-content: space-between; align-items: center;
    }}
    .txn-cust {{
        flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
        color: {TEXT_DARK}; font-weight: 500; padding-right: 8px;
    }}
    .txn-amt {{ font-weight: 700; color: {COMPANY_RED}; white-space: nowrap; }}
    .txn-prod {{
        font-size: 0.63rem; color: #888; overflow: hidden;
        text-overflow: ellipsis; white-space: nowrap; margin-top: 1px;
    }}
    .txn-header {{
        display: flex; justify-content: space-between; align-items: center;
        margin-bottom: 4px; padding-bottom: 4px; border-bottom: 2px solid {COMPANY_RED};
    }}
    .txn-header-title {{ font-weight: 700; color: {TEXT_DARK}; font-size: 0.73rem; }}
    .txn-header-count {{ font-size: 0.65rem; color: #888; }}
    .txn-close {{
        position: absolute; top: 3px; right: 6px;
        font-size: 0.7rem; color: #bbb; cursor: pointer; font-weight: 700;
        display: none;
    }}
    .txn-close:hover {{ color: {COMPANY_RED}; }}
    .cal-cell.expanded .txn-close {{ display: block; }}
    </style></head><body>
    <table><tr>'''
    for dn in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]:
        html += f'<td class="cal-header">{dn}</td>'
    html += '</tr><tr>'

    # Empty cells before first day
    for _ in range(first_weekday):
        html += '<td class="cal-empty"></td>'

    current_weekday = first_weekday
    for day in range(1, month_days_count + 1):
        d = date(cal_year, month_num, day)
        rev = daily_rev.get(d, 0)
        is_holiday = d in holidays
        is_today = d == date.today()

        if rev > 0:
            intensity = min(rev / max_day_rev, 1.0)
            bg = f"rgba(163,23,23,{0.05 + intensity * 0.2})"
        else:
            bg = "#fafafa"

        cls = "cal-cell cal-today" if is_today else "cal-cell"
        hol_badge = f'<div style="font-size:0.6rem; color:{COMPANY_RED}; font-weight:600; margin-top:2px;">{holidays[d]}</div>' if is_holiday else ""
        rev_str = f"{EURO}{rev:,.0f}" if rev > 0 else '<span style="color:#ccc;">&mdash;</span>'

        py_note = ""
        if compare_year:
            try:
                py_d = d.replace(year=compare_year)
                py_r = py_daily_rev.get(py_d, 0)
                if py_r > 0 and rev > 0:
                    chg = (rev - py_r) / abs(py_r) if py_r != 0 else 0
                    clr = GREEN if chg >= 0 else COMPANY_RED
                    py_note = f'<div style="font-size:0.6rem; color:{clr};">{chg:+.0%}</div>'
            except ValueError:
                pass

        html += f'''<td class="{cls}" style="background:{bg};" data-day="{day}" onclick="toggleDay(this, {day})">
            <span class="txn-close" onclick="event.stopPropagation(); closeDay(this.parentNode, {day});">&times;</span>
            <div style="font-weight:700; font-size:0.85rem; color:{TEXT_DARK};">{day}</div>
            <div style="font-size:0.75rem; color:{TEXT_DARK};">{rev_str}</div>
            {py_note}{hol_badge}
            <div class="txn-panel" id="txn-{day}"></div>
        </td>'''

        current_weekday += 1
        if current_weekday == 7 and day < month_days_count:
            html += '</tr><tr>'
            current_weekday = 0

    # Fill remaining cells in the last row
    while 0 < current_weekday < 7:
        html += '<td class="cal-empty"></td>'
        current_weekday += 1

    html += '</tr></table>'

    # JavaScript for click-to-expand transaction detail
    html += f'''<script>
    var TXN_DATA = {txn_json};

    function fmtEuro(v) {{
        return "\\u20AC" + v.toLocaleString("de-DE", {{minimumFractionDigits: 0, maximumFractionDigits: 0}});
    }}

    function closeDay(cell, day) {{
        var panel = document.getElementById("txn-" + day);
        panel.classList.remove("open");
        panel.innerHTML = "";
        cell.classList.remove("expanded");
        setTimeout(resizeFrame, 50);
    }}

    function toggleDay(cell, day) {{
        var panel = document.getElementById("txn-" + day);

        // If already open, close it
        if (panel.classList.contains("open")) {{
            closeDay(cell, day);
            return;
        }}

        // Close any other open panels
        document.querySelectorAll(".txn-panel.open").forEach(function(p) {{
            p.classList.remove("open");
            p.innerHTML = "";
            p.parentNode.classList.remove("expanded");
        }});

        var txns = TXN_DATA[String(day)];
        if (!txns || txns.length === 0) {{
            panel.innerHTML = '<div style="color:#bbb; padding:4px; text-align:center;">No transactions</div>';
            panel.classList.add("open");
            cell.classList.add("expanded");
            setTimeout(resizeFrame, 50);
            return;
        }}

        var total = txns.reduce(function(s, t) {{ return s + t.a; }}, 0);
        var h = '<div class="txn-header">';
        h += '<span class="txn-header-title">' + txns.length + ' transaction' + (txns.length > 1 ? 's' : '') + '</span>';
        h += '<span class="txn-header-count">Total: ' + fmtEuro(total) + '</span>';
        h += '</div>';

        txns.forEach(function(t) {{
            h += '<div class="txn-row">';
            h += '<div class="txn-top">';
            h += '<span class="txn-cust">' + t.c + '</span>';
            h += '<span class="txn-amt">' + fmtEuro(t.a) + '</span>';
            h += '</div>';
            if (t.p) {{
                h += '<div class="txn-prod">' + t.p + '</div>';
            }}
            h += '</div>';
        }});

        panel.innerHTML = h;
        panel.classList.add("open");
        cell.classList.add("expanded");
        setTimeout(resizeFrame, 50);
    }}

    function resizeFrame() {{
        var h = document.body.scrollHeight + 20;
        window.frameElement.style.height = h + "px";
    }}
    window.addEventListener("load", resizeFrame);
    setTimeout(resizeFrame, 100);
    setTimeout(resizeFrame, 500);
    </script>'''
    html += '</body></html>'

    # Set initial height; the JS resizeFrame will shrink-wrap to actual content
    total_cells = first_weekday + month_days_count
    total_rows = (total_cells + 6) // 7
    height = 6 + total_rows * 100
    components.html(html, height=height, scrolling=False)


# ── Event definitions for sales impact analysis ──
EVENT_CATALOG = {
    "New Year's Day": {"products": "Calendars, planners, greeting cards", "desc": "Public holiday"},
    "Epiphany": {"products": "Gift wrap, greeting cards", "desc": "Bavarian public holiday"},
    "Valentine's Day": {"products": "Love cards, gift wrap, special paper", "desc": "Peak greeting card sales"},
    "Carnival / Fasching": {"products": "Party cards, invitations", "desc": "Munich Fasching season"},
    "Shrove Tuesday": {"products": "Party supplies, carnival cards", "desc": "Faschingsdienstag"},
    "Good Friday": {"products": "Easter cards, spring stationery", "desc": "Public holiday"},
    "Easter Sunday": {"products": "Easter cards, gift wrap, spring items", "desc": "Peak Easter retail"},
    "Easter Monday": {"products": "Easter cards, spring themes", "desc": "Public holiday"},
    "Labour Day": {"products": "Seasonal cards, spring items", "desc": "Public holiday"},
    "Mother's Day": {"products": "Mother's Day cards, gift wrap", "desc": "Top greeting card holiday"},
    "Ascension Day": {"products": "Religious cards, spring themes", "desc": "Public holiday"},
    "Whit Sunday": {"products": "Summer stationery, cards", "desc": "Public holiday"},
    "Whit Monday": {"products": "Summer stationery, cards", "desc": "Public holiday"},
    "Corpus Christi": {"products": "Religious items, cards", "desc": "Bavarian public holiday"},
    "Assumption": {"products": "Religious cards, back-to-school", "desc": "Bavarian public holiday"},
    "German Unity Day": {"products": "Seasonal cards, autumn items", "desc": "Public holiday"},
    "All Saints' Day": {"products": "Sympathy cards, religious items", "desc": "Bavarian public holiday"},
    "Oktoberfest Start": {"products": "Bavarian themed cards, Wiesn items", "desc": "Themed stationery boost"},
    "1st Advent": {"products": "Advent calendars, Christmas cards", "desc": "Christmas season begins"},
    "Christmas Day": {"products": "Christmas cards, gift items", "desc": "Public holiday"},
    "St Stephen's Day": {"products": "Thank-you cards, gift wrap", "desc": "Public holiday"},
    "New Year's Eve": {"products": "NYE cards, party invitations", "desc": "Party & planning"},
    "Back to School": {"products": "Notebooks, pens, school supplies", "desc": "Major sales driver"},
    "Halloween / Reformation": {"products": "Halloween cards, autumn themes", "desc": "Growing trend"},
    "St. Nicholas Day": {"products": "Gift bags, Christmas cards", "desc": "Nikolaus tradition"},
    "Christmas Eve": {"products": "Last-minute cards, gift wrap", "desc": "Peak retail day"},
    "1st Advent": {"products": "Advent calendars, Christmas cards", "desc": "Christmas season begins"},
}

def page_calendar(f, year, years, monthly_targets):
    st.title("Sales Impact Calendar")

    cal_year = st.selectbox("Select Year", years, index=years.index(year) if year in years else len(years) - 1, key="cal_year")
    compare_year = st.selectbox("Compare With", [None] + [y for y in years if y != cal_year],
                                 index=0, format_func=lambda y: "— None —" if y is None else str(y), key="cal_compare")

    holidays = get_holidays_for_year(cal_year)
    year_data = f[f["Year"] == cal_year]

    # Daily revenue lookup
    daily_rev = year_data.groupby(year_data["Belegdatum"].dt.date)["Umsatz Corrected"].sum().to_dict()
    daily_qty = year_data.groupby(year_data["Belegdatum"].dt.date)["Qty Corrected"].sum().to_dict()
    daily_txn = year_data.groupby(year_data["Belegdatum"].dt.date)["Belegnr."].nunique().to_dict()

    if compare_year:
        py_data = f[f["Year"] == compare_year]
        py_daily_rev = py_data.groupby(py_data["Belegdatum"].dt.date)["Umsatz Corrected"].sum().to_dict()
    else:
        py_daily_rev = {}

    st.markdown("---")

    # ── Annual Overview ──
    st.header("Annual Overview")
    total_rev = sum(daily_rev.values())
    # Simple: count Tue-Sat days that had no sales
    CLOSED_WEEKDAYS = {0, 6}  # Monday=0, Sunday=6
    latest_date = max(daily_rev.keys()) if daily_rev else date(cal_year, 1, 1)
    # Build set of all Tue-Sat dates from Jan 1 to latest data date
    all_open_dates = set()
    for i in range((latest_date - date(cal_year, 1, 1)).days + 1):
        d = date(cal_year, 1, 1) + timedelta(days=i)
        if d.weekday() not in CLOSED_WEEKDAYS:
            all_open_dates.add(d)
    # Trading days = open dates that had revenue
    dates_with_rev = {d for d, v in daily_rev.items() if v > 0 and d.weekday() not in CLOSED_WEEKDAYS}
    trading_days = len(dates_with_rev)
    zero_days = len(all_open_dates - dates_with_rev)
    avg_daily = sdiv(total_rev, trading_days) if trading_days > 0 else 0

    o1, o2, o3, o4 = st.columns(4)
    with o1: st.metric(f"{cal_year} Total Revenue", fmt_c(total_rev))
    with o2: st.metric("Avg Daily Revenue", fmt(avg_daily))
    with o3: st.metric("Trading Days", f"{trading_days}")
    with o4: st.metric("Zero-Revenue Days", f"{zero_days}")

    st.markdown("---")

    # ── Weekly Sales & Event Impact (Excel-style) ──
    st.header("Weekly Sales & Event Impact")
    st.caption("Weekly performance with key events, YoY comparison, and product opportunities")

    # Build weekly data
    weekly_data = year_data.groupby("ISOWeekNum").agg(
        Revenue=("Umsatz Corrected", "sum"),
        Quantity=("Qty Corrected", "sum"),
    ).reset_index()
    weekly_data.columns = ["Week", "Sales", "Qty"]

    # Average weekly sales for the year
    avg_weekly = weekly_data["Sales"].mean() if len(weekly_data) > 0 else 0

    # Build multi-year averages per week (for "3Y Avg" column)
    avail_years = sorted([y for y in years if y != cal_year and y >= cal_year - 3])
    if avail_years:
        hist_data = f[f["Year"].isin(avail_years)]
        hist_weekly = hist_data.groupby(["Year", "ISOWeekNum"])["Umsatz Corrected"].sum().reset_index()
        hist_avg = hist_weekly.groupby("ISOWeekNum")["Umsatz Corrected"].mean().to_dict()
    else:
        hist_avg = {}

    # PY weekly data
    if compare_year:
        py_weekly = f[f["Year"] == compare_year].groupby("ISOWeekNum")["Umsatz Corrected"].sum().to_dict()
    else:
        py_weekly = {}

    # Map events to ISO weeks
    event_by_week = {}
    for hdate, hname in sorted(holidays.items()):
        if hdate.year != cal_year:
            continue
        wk = hdate.isocalendar()[1]
        if wk not in event_by_week:
            event_by_week[wk] = []
        event_by_week[wk].append(hname)

    # Build the weekly table rows
    weekly_rows = []
    for _, row in weekly_data.iterrows():
        wk = int(row["Week"])
        sales = row["Sales"]

        # Determine week date range
        try:
            import datetime as dt_mod
            week_start = dt_mod.datetime.strptime(f"{cal_year}-W{wk:02d}-1", "%G-W%V-%u").date()
            week_end = week_start + timedelta(days=6)
        except ValueError:
            week_start = week_end = date(cal_year, 1, 1)

        period_str = f"{week_start:%d %b} – {week_end:%d %b}"

        # % vs average
        pct_vs_avg = sdiv(sales - avg_weekly, abs(avg_weekly)) if avg_weekly > 0 else np.nan

        # Historical average
        h_avg = hist_avg.get(wk, np.nan)

        # Events this week
        events = event_by_week.get(wk, [])
        event_str = ", ".join(events) if events else "—"

        # Products to push
        products = []
        for evt in events:
            info = EVENT_CATALOG.get(evt, {})
            if info.get("products"):
                products.append(info["products"])
        products_str = "; ".join(products) if products else "—"

        # YoY comparison
        py_val = py_weekly.get(wk, 0)
        yoy = sdiv(sales - py_val, abs(py_val)) if py_val > 0 else np.nan

        has_event = len(events) > 0

        weekly_rows.append({
            "Wk": f"W{wk}",
            "Period": period_str,
            f"Sales ({EURO})": fmt(sales),
            "% vs Avg": fmt_p(pct_vs_avg) if not pd.isna(pct_vs_avg) else "—",
            f"Hist Avg ({EURO})": fmt(h_avg) if not pd.isna(h_avg) else "—",
            "Events": event_str,
            f"Y-1 ({EURO})": fmt(py_val) if py_val > 0 else "—",
            "YoY %": fmt_p(yoy) if not pd.isna(yoy) else "—",
            "Products?": "✓" if has_event else "",
            "_sales": sales,
            "_pct": pct_vs_avg if not pd.isna(pct_vs_avg) else 0,
        })

    if weekly_rows:
        wdf = pd.DataFrame(weekly_rows)
        display_cols = [c for c in wdf.columns if not c.startswith("_")]
        st.dataframe(wdf[display_cols], use_container_width=True, hide_index=True, height=500)

        # Weekly revenue chart with event markers
        fig = go.Figure()
        wk_labels = [r["Wk"] for r in weekly_rows]
        wk_sales = [r["_sales"] for r in weekly_rows]
        wk_events = [r["Events"] for r in weekly_rows]
        wk_colors = [COMPANY_RED if r["Events"] != "—" else "#636e72" for r in weekly_rows]

        fig.add_trace(go.Bar(x=wk_labels, y=wk_sales, marker_color=wk_colors,
                             hovertemplate="%{x}: €%{y:,.0f}<extra></extra>"))

        # Average line
        fig.add_hline(y=avg_weekly, line_dash="dash", line_color="#dfe6e9",
                      annotation_text=f"Avg: {fmt(avg_weekly)}", annotation_position="top left")

        fig.update_layout(template=PLOTLY_TEMPLATE, height=400,
                          yaxis=dict(tickprefix=EURO, tickformat=",.0f"),
                          margin=dict(t=30, b=30),
                          title=dict(text="Weekly Revenue (event weeks highlighted in red)", font=dict(size=14)))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # ── Key Events & Sales Impact Summary ──
    st.header("Key Events & Sales Impact")
    st.caption("Impact of each event on the week's sales vs yearly average")

    impact_rows = []
    for hdate, hname in sorted(holidays.items()):
        if hdate.year != cal_year:
            continue
        wk = hdate.isocalendar()[1]

        # Get week's sales
        wk_sales_val = weekly_data.loc[weekly_data["Week"] == wk, "Sales"].values
        wk_sales = wk_sales_val[0] if len(wk_sales_val) > 0 else 0

        pct_vs_avg = sdiv(wk_sales - avg_weekly, abs(avg_weekly)) if avg_weekly > 0 else np.nan

        # Historical data for this event
        h_avg = hist_avg.get(wk, np.nan)
        hist_pct = sdiv(wk_sales - h_avg, abs(h_avg)) if not pd.isna(h_avg) and h_avg > 0 else np.nan

        # PY comparison
        py_val = py_weekly.get(wk, 0)
        yoy = sdiv(wk_sales - py_val, abs(py_val)) if py_val > 0 else np.nan

        info = EVENT_CATALOG.get(hname, {})
        data_years = len([y for y in avail_years if wk in f[f["Year"] == y].groupby("ISOWeekNum").groups]) if avail_years else 0

        impact_rows.append({
            "Date": hdate.strftime("%d %b"),
            "Event": hname,
            f"Wk Sales ({EURO})": fmt(wk_sales),
            "% vs Avg": fmt_p(pct_vs_avg) if not pd.isna(pct_vs_avg) else "—",
            "Hist. Uplift": fmt_p(hist_pct) if not pd.isna(hist_pct) else "—",
            f"Y-1 ({EURO})": fmt(py_val) if py_val > 0 else "—",
            "YoY %": fmt_p(yoy) if not pd.isna(yoy) else "—",
            "What Sells": info.get("products", "—"),
            "Data": f"{data_years}/{len(avail_years)}" if avail_years else "—",
        })

    if impact_rows:
        idf = pd.DataFrame(impact_rows)
        st.dataframe(idf, use_container_width=True, hide_index=True)

    st.markdown("---")

    # ── Monthly Calendar View ──
    st.header("Monthly Calendar View")
    sel_months = st.multiselect("Show Months", list(range(1, 13)),
                                 default=list(range(1, min(ref_month_for_year(year_data) + 2, 13))),
                                 format_func=lambda m: MONTH_FULL[m - 1], key="cal_months")

    for month_num in sorted(sel_months):
        month_name = MONTH_FULL[month_num - 1]
        month_rev = sum(v for d, v in daily_rev.items() if d.month == month_num)

        st.subheader(f"{month_name} {cal_year} — {fmt(month_rev)}")

        _render_calendar_html(cal_year, month_num, daily_rev, daily_qty, holidays, compare_year, py_daily_rev, year_data)

        # Month summary: count Tue-Sat days with no sales
        month_days_total = calendar.monthrange(cal_year, month_num)[1]
        latest_in_month = max((d for d in daily_rev.keys() if d.month == month_num), default=None)
        last_day = min(latest_in_month.day, month_days_total) if latest_in_month else month_days_total
        month_open = {date(cal_year, month_num, day) for day in range(1, last_day + 1)
                      if date(cal_year, month_num, day).weekday() not in CLOSED_WEEKDAYS}
        month_with_rev = {d for d, v in daily_rev.items()
                          if d.month == month_num and v > 0 and d.weekday() not in CLOSED_WEEKDAYS}
        month_trading = len(month_with_rev)
        month_zero = len(month_open - month_with_rev)
        best_day_val = max((v for d, v in daily_rev.items() if d.month == month_num), default=0)
        best_day = [d for d, v in daily_rev.items() if d.month == month_num and v == best_day_val]
        best_day_str = f"{best_day[0]:%a %d}" if best_day else "—"

        m1, m2, m3, m4 = st.columns(4)
        with m1: st.metric("Month Total", fmt(month_rev))
        with m2: st.metric("Trading / Zero Days", f"{month_trading} / {month_zero}")
        with m3: st.metric("Best Day", f"{best_day_str} ({fmt(best_day_val)})")
        with m4:
            avg_m = sdiv(month_rev, month_trading) if month_trading > 0 else 0
            st.metric("Avg (Trading Days)", fmt(avg_m))

        st.markdown("---")

    # ── Day-of-Week Analysis ──
    st.header("Day-of-Week Revenue Pattern")
    dow = year_data.groupby("DayName").agg(
        TotalRevenue=("Umsatz Corrected", "sum"),
        AvgRevenue=("Umsatz Corrected", "mean"),
        TradingDays=("Belegdatum", "nunique")
    ).reindex([d for d in DAY_ORDER if d in year_data["DayName"].values]).reset_index()
    dow.columns = ["Day", "Total Revenue", "Avg Revenue", "Trading Days"]

    fig = go.Figure()
    fig.add_trace(go.Bar(x=dow["Day"], y=dow["Total Revenue"], name="Total Revenue",
                         marker_color=COMPANY_RED))
    fig.update_layout(template=PLOTLY_TEMPLATE, height=350,
                      yaxis=dict(tickprefix=EURO, tickformat=",.0f"),
                      margin=dict(t=20, b=30))
    st.plotly_chart(fig, use_container_width=True)

    dow_display = dow.copy()
    dow_display["Total Revenue"] = dow_display["Total Revenue"].apply(lambda v: fmt(v))
    dow_display["Avg Revenue"] = dow_display["Avg Revenue"].apply(lambda v: fmt(v))
    st.dataframe(dow_display, use_container_width=True, hide_index=True)

    st.markdown("---")

    # ── Daily Revenue Heatmap ──
    st.header("Daily Revenue Heatmap")

    cap_outliers = st.checkbox("Cap outliers (use 95th percentile as max)", value=True, key="heatmap_outliers")

    all_dates = pd.date_range(date(cal_year, 1, 1), date(cal_year, 12, 31))
    max_date = max(daily_rev.keys()) if daily_rev else date(cal_year, 1, 1)
    all_dates = [d.date() for d in all_dates if d.date() <= max_date]

    if all_dates:
        heatmap_data = pd.DataFrame({
            "Date": all_dates,
            "Revenue": [daily_rev.get(d, 0) for d in all_dates],
            "Week": [d.isocalendar()[1] for d in all_dates],
            "Weekday": [d.weekday() for d in all_dates],
        })

        pivot_heat = heatmap_data.pivot(index="Weekday", columns="Week", values="Revenue").fillna(0)
        pivot_heat.index = pivot_heat.index.map(lambda i: DAY_ORDER[i][:3])

        heat_values = pivot_heat.values.copy()

        # Determine color scale max
        if cap_outliers:
            non_zero = heat_values[heat_values > 0]
            if len(non_zero) > 0:
                p95 = np.percentile(non_zero, 95)
                zmax = p95
                # Show which values were capped
                outlier_count = int((non_zero > p95).sum())
                if outlier_count > 0:
                    outlier_max = non_zero.max()
                    styled_info(f"{outlier_count} outlier day(s) capped at {fmt(p95)} (max was {fmt(outlier_max)}). Uncheck the box above to see the full range.")
            else:
                zmax = None
        else:
            zmax = None

        fig2 = px.imshow(heat_values, x=[f"W{w}" for w in pivot_heat.columns],
                         y=pivot_heat.index.tolist(),
                         color_continuous_scale=["#f8f9fa", "#fce4e4", COMPANY_RED],
                         aspect="auto",
                         zmin=0, zmax=zmax)
        fig2.update_layout(height=250, margin=dict(t=20, b=20, l=40),
                           xaxis=dict(tickangle=-90, dtick=4))
        st.plotly_chart(fig2, use_container_width=True)


def ref_month_for_year(year_data):
    """Get the latest month number with data."""
    if len(year_data) == 0:
        return 1
    return year_data["MonthNum"].max()


if __name__ == "__main__":
    if login_screen():
        main()
