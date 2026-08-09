import streamlit as st
from datetime import datetime
from textwrap import dedent

st.set_page_config(
    page_title="7x24 Sunucu Bakım Fiyatlama",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# HELPERS
# =========================================================
def htm(s: str):
    st.markdown(dedent(s), unsafe_allow_html=True)

def tr_num(value, decimals=0):
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "X").replace(".", ",").replace("X", ".")

def tl(value, decimals=0):
    return f"{tr_num(value, decimals)} TL"

def usd(value, decimals=0):
    return f"{tr_num(value, decimals)} $"

def pct_decimal(value, decimals=2):
    return f"%{tr_num(value * 100, decimals)}"

def pct_number(value, decimals=2):
    return f"%{tr_num(value, decimals)}"


def safe_div(a, b):
    return a / b if b else 0

def _sync_stepper_from_input(value_key, widget_key, min_value, max_value):
    value = float(st.session_state[widget_key])
    value = max(float(min_value), value)
    if max_value is not None:
        value = min(float(max_value), value)
    st.session_state[value_key] = value

def _adjust_stepper(value_key, widget_key, delta, min_value, max_value):
    current = float(st.session_state.get(value_key, st.session_state.get(widget_key, 0.0)))
    new_value = current + float(delta)
    new_value = max(float(min_value), new_value)
    if max_value is not None:
        new_value = min(float(max_value), new_value)

    # Callback runs before the next script rerun, so both states can be updated safely.
    st.session_state[value_key] = float(new_value)
    st.session_state[widget_key] = float(new_value)

def stepper_input(
    label,
    key,
    default,
    step,
    min_value=0.0,
    max_value=None,
    decimals=2,
):
    """Dark custom stepper with callback-safe Streamlit session state."""
    widget_key = f"{key}__input"

    if key not in st.session_state:
        st.session_state[key] = float(default)
    if widget_key not in st.session_state:
        st.session_state[widget_key] = float(st.session_state[key])

    st.markdown(
        f'<div class="custom-input-label">{label}</div>',
        unsafe_allow_html=True
    )

    c_input, c_minus, c_plus = st.columns([5.2, 1.0, 1.0], gap="small")

    with c_input:
        kwargs = {
            "label": label,
            "label_visibility": "collapsed",
            "key": widget_key,
            "step": float(step),
            "min_value": float(min_value),
            "format": f"%.{decimals}f",
            "on_change": _sync_stepper_from_input,
            "args": (key, widget_key, min_value, max_value),
        }
        if max_value is not None:
            kwargs["max_value"] = float(max_value)

        st.number_input(**kwargs)

    with c_minus:
        st.button(
            "−",
            key=f"{key}__minus",
            use_container_width=True,
            on_click=_adjust_stepper,
            args=(key, widget_key, -float(step), min_value, max_value),
        )

    with c_plus:
        st.button(
            "+",
            key=f"{key}__plus",
            use_container_width=True,
            on_click=_adjust_stepper,
            args=(key, widget_key, float(step), min_value, max_value),
        )

    return float(st.session_state[key])

# =========================================================
# UI THEME — LINEAR / MODERN SAAS
# =========================================================
htm("""
<style>
:root{
  --bg:#070b12;
  --panel:#0d131c;
  --panel2:#101821;
  --panel3:#111b26;
  --line:#1d2937;
  --line2:#263548;
  --text:#f7f9fc;
  --muted:#8b9aab;
  --muted2:#667587;
  --accent:#58e0c1;
  --accent2:#5aa7ff;
  --warn:#f3b95f;
  --good:#4ed0a4;
}

html, body, [class*="css"]{
  font-family: Inter, ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

.stApp{
  background:
    radial-gradient(circle at 80% -10%, rgba(90,167,255,.06), transparent 26%),
    linear-gradient(180deg,#060a10 0%, #08101a 100%);
  color:var(--text);
}

header[data-testid="stHeader"],
[data-testid="stToolbar"],
#MainMenu,
footer{
  display:none!important;
  visibility:hidden!important;
}

.block-container{
  max-width:1600px!important;
  padding:.65rem 1.1rem 1rem 1.1rem!important;
}

/* ---------------- SIDEBAR ---------------- */
section[data-testid="stSidebar"]{
  width:300px!important;
  min-width:300px!important;
  max-width:300px!important;
  background:#080d14!important;
  border-right:1px solid #182331!important;
}

section[data-testid="stSidebar"] [data-testid="stSidebarHeader"],
section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"]{
  display:none!important;
}

section[data-testid="stSidebar"] > div:first-child,
section[data-testid="stSidebar"] div[data-testid="stSidebarContent"]{
  padding-top:0!important;
  margin-top:0!important;
}

section[data-testid="stSidebar"] div[data-testid="stSidebarUserContent"]{
  padding-top:.65rem!important;
  padding-left:.7rem!important;
  padding-right:.7rem!important;
}

.side-heading{
  color:#7d8b9a;
  font-size:9px;
  font-weight:900;
  letter-spacing:.14em;
  text-transform:uppercase;
  padding:2px 2px 8px;
}

.side-note{
  border:1px solid #182633;
  background:#0b1119;
  border-radius:12px;
  color:#738294;
  font-size:9.5px;
  line-height:1.55;
  padding:10px 11px;
  margin-bottom:.7rem;
}

/* Expander */
section[data-testid="stSidebar"] [data-testid="stExpander"]{
  background:#0b1119!important;
  border:1px solid #1a2835!important;
  border-radius:12px!important;
  overflow:hidden!important;
  margin-bottom:.58rem!important;
  box-shadow:none!important;
}

section[data-testid="stSidebar"] [data-testid="stExpander"] details,
section[data-testid="stSidebar"] [data-testid="stExpander"] details summary{
  background:#0b1119!important;
}

section[data-testid="stSidebar"] [data-testid="stExpander"] details summary{
  min-height:42px!important;
  font-weight:800!important;
  border-bottom:1px solid rgba(255,255,255,.025)!important;
}

section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] summary{
  background:#0f1822!important;
  box-shadow:inset 2px 0 0 var(--accent)!important;
}

section[data-testid="stSidebar"] [data-testid="stExpander"] summary *,
section[data-testid="stSidebar"] [data-testid="stExpander"] details[open] summary *{
  color:#edf3f8!important;
  fill:#edf3f8!important;
}

/* Sidebar labels */
section[data-testid="stSidebar"] label{
  color:#aab7c4!important;
  font-size:11px!important;
  font-weight:650!important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span{
  color:#d9e1e9!important;
}

/* Inputs */
section[data-testid="stSidebar"] input{
  min-height:40px!important;
  background:#0e1721!important;
  color:#f7fafc!important;
  border:1px solid #243646!important;
  border-radius:9px!important;
  font-size:11.5px!important;
}

section[data-testid="stSidebar"] input:focus{
  border-color:var(--accent)!important;
  box-shadow:0 0 0 2px rgba(88,224,193,.08)!important;
}

/* +/- stepper buttons */
section[data-testid="stSidebar"] [data-testid="stNumberInput"] button{
  background:#0e1721!important;
  border:1px solid #243646!important;
  color:#eef5fa!important;
  border-radius:9px!important;
  box-shadow:none!important;
}
section[data-testid="stSidebar"] [data-testid="stNumberInput"] button:hover{
  background:#14202b!important;
  border-color:#355068!important;
}
section[data-testid="stSidebar"] [data-testid="stNumberInput"] button svg{
  fill:#eef5fa!important;
  stroke:#eef5fa!important;
  color:#eef5fa!important;
}

/* ---------------- TOP BAR ---------------- */
.topbar{
  display:grid;
  grid-template-columns:1fr auto;
  align-items:center;
  gap:20px;
  border:1px solid #1d2937;
  background:rgba(13,19,28,.92);
  border-radius:15px;
  padding:15px 18px;
  box-shadow:0 10px 24px rgba(0,0,0,.12);
}

.kicker{
  color:#6fd4c5;
  font-size:8.5px;
  font-weight:900;
  letter-spacing:.14em;
  text-transform:uppercase;
}

.title{
  color:#fff;
  font-size:29px;
  font-weight:900;
  letter-spacing:-.8px;
  line-height:1.05;
  margin-top:4px;
}

.subtitle{
  color:#8292a4;
  font-size:10.5px;
  margin-top:6px;
}

.top-meta{
  display:flex;
  flex-direction:column;
  align-items:flex-end;
  gap:7px;
}

.pills{
  display:flex;
  gap:6px;
  flex-wrap:wrap;
  justify-content:flex-end;
}

.pill{
  border:1px solid #263646;
  border-radius:999px;
  padding:5px 9px;
  font-size:8.5px;
  color:#9eacba;
  background:#0d151e;
}

.pill.good{
  color:#b5f5df;
  border-color:#245943;
  background:#0d1c18;
}

.timestamp{
  color:#617286;
  font-size:8.5px;
}

/* ---------------- PRIMARY KPI ---------------- */
.primary-grid{
  display:grid;
  grid-template-columns:1.4fr 1fr 1fr;
  gap:10px;
  margin:10px 0 9px;
}

.primary{
  border:1px solid #1d2937;
  background:linear-gradient(145deg,#0d151f,#0b121a);
  border-radius:15px;
  padding:15px 16px;
  min-height:110px;
  position:relative;
  overflow:hidden;
}

.primary.accent{
  background:
    radial-gradient(circle at 95% 10%, rgba(88,224,193,.06), transparent 28%),
    linear-gradient(145deg,#0d181e,#0b121a);
}

.primary:after{
  content:"";
  position:absolute;
  left:0;right:0;bottom:0;height:2px;
  background:linear-gradient(90deg,var(--pc),transparent 70%);
}

.p-label{
  color:#76899b;
  font-size:8.5px;
  font-weight:900;
  text-transform:uppercase;
  letter-spacing:.08em;
}

.p-value{
  color:#fff;
  font-size:28px;
  font-weight:950;
  letter-spacing:-.6px;
  margin-top:7px;
}

.p-sub{
  color:#718397;
  font-size:9px;
  margin-top:5px;
}

/* ---------------- COMPACT METRICS ---------------- */
.compact-grid{
  display:grid;
  grid-template-columns:repeat(6,minmax(0,1fr));
  gap:7px;
  margin-bottom:8px;
}

.compact{
  border:1px solid #1a2836;
  border-radius:12px;
  background:#0c131c;
  padding:9px 10px;
  min-height:62px;
}

.c-label{
  color:#67798c;
  font-size:7.7px;
  font-weight:900;
  letter-spacing:.07em;
  text-transform:uppercase;
}

.c-value{
  color:#f6f9fc;
  font-size:15.5px;
  font-weight:900;
  margin-top:6px;
  white-space:nowrap;
}

/* ---------------- TABS ---------------- */
.stTabs [data-baseweb="tab-list"]{
  border-bottom:1px solid #1c2835!important;
  gap:4px!important;
}

.stTabs [data-baseweb="tab"]{
  height:38px!important;
  padding:0 13px!important;
  color:#708194!important;
  font-size:10.5px!important;
  font-weight:800!important;
}

.stTabs [aria-selected="true"]{
  color:#65d8c4!important;
  background:transparent!important;
}

/* ---------------- PANELS ---------------- */
.panel{
  border:1px solid #1b2a38;
  border-radius:14px;
  background:#0c131c;
  padding:13px 14px;
  height:100%;
}

.panel-title{
  display:flex;
  align-items:center;
  gap:7px;
  color:#eaf0f6;
  font-size:10px;
  font-weight:900;
  text-transform:uppercase;
  letter-spacing:.05em;
  margin-bottom:10px;
}

.panel-title:before{
  content:"";
  width:6px;
  height:6px;
  border-radius:50%;
  background:var(--accent);
}

/* flow */
.flow-item{
  display:grid;
  grid-template-columns:22px 1fr auto;
  gap:9px;
  align-items:center;
  padding:6px 0;
}

.flow-num{
  width:22px;height:22px;
  border-radius:50%;
  display:grid;place-items:center;
  background:#102a29;
  border:1px solid #23524e;
  color:#79e5d3;
  font-size:8px;
  font-weight:900;
}

.flow-name{
  color:#dce5ee;
  font-size:10px;
  font-weight:800;
}

.flow-note{
  color:#61768a;
  font-size:8px;
  margin-top:2px;
}

.flow-val{
  color:#eef4fa;
  font-size:11px;
  font-weight:900;
  white-space:nowrap;
}

.flow-val.final{
  color:#62e0c7;
  font-size:13px;
}

/* summary */
.summary-row{
  display:flex;
  align-items:center;
  justify-content:space-between;
  gap:12px;
  padding:6px 0;
  border-bottom:1px solid #142231;
}

.summary-row:last-child{
  border-bottom:0;
}

.summary-key{
  color:#718397;
  font-size:8.8px;
}

.summary-value{
  color:#f0f5f9;
  font-size:9.5px;
  font-weight:850;
  text-align:right;
}

/* formula */
.formula{
  border:1px solid #182837;
  border-radius:11px;
  background:#0a1118;
  padding:9px 10px;
  margin-bottom:7px;
}

.formula-k{
  color:#6dd8c7;
  font-size:7.8px;
  font-weight:900;
  text-transform:uppercase;
  letter-spacing:.09em;
  margin-bottom:4px;
}

.formula-v{
  color:#7f91a4;
  font-size:9px;
  line-height:1.5;
}

.formula-v strong{
  color:#eef4f9;
}

/* risk */
.risk-wrap{
  display:grid;
  grid-template-columns:128px 1fr;
  align-items:center;
  gap:14px;
}

.donut{
  width:120px;height:120px;border-radius:50%;position:relative;
  background:conic-gradient(
    #52d9c3 0 var(--s1),
    #8978ee var(--s1) var(--s2),
    #4da0ed var(--s2) var(--s3),
    #dba74e var(--s3) 100%
  );
}

.donut:before{
  content:"";
  position:absolute;
  inset:19px;
  border-radius:50%;
  background:#0b131c;
  border:1px solid #1b2b39;
}

.donut-center{
  position:absolute;
  inset:0;
  display:grid;
  place-content:center;
  text-align:center;
  z-index:2;
}

.donut-center strong{
  color:#fff;
  font-size:19px;
  line-height:1;
}

.donut-center span{
  color:#6f8397;
  font-size:7.5px;
  margin-top:4px;
}

.legend{
  display:grid;
  grid-template-columns:8px 1fr auto;
  gap:7px;
  align-items:center;
  padding:5px 0;
  border-bottom:1px solid #142231;
}

.legend:last-child{border-bottom:0;}

.dot{
  width:7px;height:7px;border-radius:50%;
}

.lname{
  color:#8092a4;
  font-size:8.5px;
}

.lval{
  color:#eef4fa;
  font-size:9px;
  font-weight:850;
}

/* logic */
.logic-grid{
  display:grid;
  grid-template-columns:repeat(4,minmax(0,1fr));
  gap:7px;
  margin-bottom:10px;
}

.logic{
  border:1px solid #1a2836;
  border-radius:12px;
  background:#0b121a;
  padding:9px 10px;
}

.logic-label{
  color:#6d8194;
  font-size:7.8px;
  font-weight:900;
  text-transform:uppercase;
  letter-spacing:.07em;
}

.logic-value{
  color:#fff;
  font-size:17px;
  font-weight:900;
  margin-top:5px;
}

.logic-note{
  color:#566c80;
  font-size:7.8px;
  margin-top:3px;
}

/* status */
.status{
  border-radius:12px;
  padding:10px 12px;
  font-size:9.5px;
  line-height:1.55;
  font-weight:700;
}

.status.ok{
  color:#b5f3dd;
  background:#0d1b18;
  border:1px solid #224d40;
}

.status.warn{
  color:#f4d9a7;
  background:#1a150d;
  border:1px solid #514225;
}

/* native metrics */
div[data-testid="stMetric"]{
  background:#0c131c;
  border:1px solid #1a2836;
  border-radius:12px;
  padding:9px 10px!important;
}

div[data-testid="stMetric"] label{
  color:#718397!important;
  font-size:8.5px!important;
}

div[data-testid="stMetric"] [data-testid="stMetricValue"]{
  color:#fff!important;
  font-size:16px!important;
  font-weight:900!important;
}

.footerbar{
  margin-top:9px;
  border-top:1px solid #182533;
  color:#536579;
  font-size:8px;
  padding-top:8px;
  display:flex;
  justify-content:space-between;
  gap:10px;
}

@media(max-width:1300px){
  .compact-grid{grid-template-columns:repeat(3,minmax(0,1fr));}
  .logic-grid{grid-template-columns:repeat(2,minmax(0,1fr));}
}

@media(max-width:900px){
  section[data-testid="stSidebar"]{
    width:270px!important;
    min-width:270px!important;
    max-width:270px!important;
  }
  .topbar{grid-template-columns:1fr;}
  .top-meta{align-items:flex-start;}
  .pills{justify-content:flex-start;}
  .primary-grid{grid-template-columns:1fr;}
}

/* CUSTOM STEPPER — native Streamlit +/- is hidden completely */
section[data-testid="stSidebar"] [data-testid="stNumberInput"] button{
  display:none !important;
}

.custom-input-label{
  color:#aab7c4;
  font-size:11px;
  font-weight:650;
  line-height:1.45;
  margin:0 0 6px 1px;
}

/* Custom row spacing */
section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"]{
  gap:.42rem !important;
  align-items:stretch !important;
  margin-bottom:.78rem !important;
}

/* Input itself: no white outer ring */
section[data-testid="stSidebar"] [data-testid="stNumberInput"] > div,
section[data-testid="stSidebar"] [data-testid="stNumberInput"] [data-baseweb="input"],
section[data-testid="stSidebar"] [data-testid="stNumberInput"] [data-baseweb="base-input"]{
  background:#0e1721 !important;
  border:1px solid #243646 !important;
  box-shadow:none !important;
  outline:none !important;
  border-radius:10px !important;
}

/* Our minus/plus buttons — these are ordinary Streamlit buttons, fully controlled */
section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] [data-testid="stButton"] button{
  display:flex !important;
  align-items:center !important;
  justify-content:center !important;
  min-height:40px !important;
  height:40px !important;
  padding:0 !important;
  margin:0 !important;
  background:#0e1721 !important;
  color:#eef5fa !important;
  border:1px solid #243646 !important;
  border-radius:10px !important;
  box-shadow:none !important;
  outline:none !important;
  font-size:18px !important;
  font-weight:800 !important;
}

section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] [data-testid="stButton"] button:hover{
  background:#14202b !important;
  color:#ffffff !important;
  border-color:#3a596f !important;
}

section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] [data-testid="stButton"] button:focus{
  background:#14202b !important;
  color:#ffffff !important;
  border-color:#58e0c1 !important;
  box-shadow:0 0 0 2px rgba(88,224,193,.08) !important;
}

</style>
""")

# =========================================================
# INPUTS
# =========================================================
with st.sidebar:
    htm("""
    <div class="side-heading">Girdi Paneli</div>
    <div class="side-note">
      Kapasite manuel girilmez. Uzmanın çağrı hacmi ve proje çağrı adedine göre otomatik hesaplanır.
    </div>
    """)

    with st.expander("1. Ana Maliyet ve Kapasite", expanded=True):
        monthly_cost = stepper_input(
            "Sistem Uzmanı Aylık Toplam Maliyeti (TL)",
            "monthly_cost", 210000.0, 5000.0, min_value=0.0
        )
        avg_monthly_engineer_calls = stepper_input(
            "Uzmanın Aylık Ortalama Çağrı Sayısı",
            "avg_monthly_engineer_calls", 20.0, 1.0, min_value=1.0
        )
        project_annual_calls = stepper_input(
            "Projenin Yıllık Çağrı Sayısı",
            "project_annual_calls", 12.0, 1.0, min_value=0.0
        )
        capacity_buffer_pct = stepper_input(
            "Kapasite Buffer Oranı (%)",
            "capacity_buffer_pct", 20.0, 5.0, min_value=0.0
        )

    with st.expander("2. SLA / Operasyon Riskleri", expanded=False):
        oncall_risk_pct = stepper_input(
            "7x24 Hazır Bulunma Riski (%)",
            "oncall_risk_pct", 16.0, 1.0, min_value=0.0
        )
        critical_risk_pct = stepper_input(
            "Kritik Sistemler Riski (%)",
            "critical_risk_pct", 16.0, 1.0, min_value=0.0
        )
        onsite_risk_pct = stepper_input(
            "Onsite / Parça Değişimi Riski (%)",
            "onsite_risk_pct", 8.0, 1.0, min_value=0.0
        )
        backup_risk_pct = stepper_input(
            "Yedek Kaynak / Operasyon Sürekliliği Riski (%)",
            "backup_risk_pct", 4.0, 1.0, min_value=0.0
        )

    with st.expander("3. Satış Parametreleri", expanded=False):
        annual_direct_cost = stepper_input(
            "Diğer Yıllık Direkt Maliyetler (TL)",
            "annual_direct_cost", 50000.0, 5000.0, min_value=0.0
        )
        profit_margin_pct = stepper_input(
            "Hedef Kâr Marjı (%)",
            "profit_margin_pct", 30.0, 1.0, min_value=0.0, max_value=99.0
        )
        usd_try = stepper_input(
            "Dolar Kuru (TL)",
            "usd_try", 50.0, 0.5, min_value=0.01
        )

    with st.expander("4. Adam / Saat Doğrulama", expanded=False):
        monthly_work_hours = stepper_input(
            "Aylık Çalışılabilir Saat",
            "monthly_work_hours", 180.0, 5.0, min_value=1.0
        )
        avg_call_hours = stepper_input(
            "Çağrı Başına Ortalama Süre (saat)",
            "avg_call_hours", 9.0, 0.5, min_value=0.1
        )

# =========================================================
# CALCULATIONS
# =========================================================
annual_engineer_calls = avg_monthly_engineer_calls * 12
base_capacity = safe_div(project_annual_calls, annual_engineer_calls)
capacity_buffer = capacity_buffer_pct / 100
final_capacity = base_capacity * (1 + capacity_buffer)

annual_person_cost = monthly_cost * 12
allocated_person_cost = annual_person_cost * final_capacity

r_oncall = oncall_risk_pct / 100
r_critical = critical_risk_pct / 100
r_onsite = onsite_risk_pct / 100
r_backup = backup_risk_pct / 100
total_risk = r_oncall + r_critical + r_onsite + r_backup

risk_premium = allocated_person_cost * total_risk
service_cost = allocated_person_cost + risk_premium

margin = profit_margin_pct / 100
service_sale_price = service_cost / (1 - margin) if margin < 1 else 0
final_sale_price = service_sale_price + annual_direct_cost
monthly_sale_price = final_sale_price / 12
sale_price_usd = safe_div(final_sale_price, usd_try)
gross_profit = service_sale_price - service_cost
markup = safe_div(gross_profit, service_cost)

monthly_call_capacity_hours = avg_monthly_engineer_calls * avg_call_hours
monthly_hours_gap = monthly_call_capacity_hours - monthly_work_hours
hourly_person_cost = safe_div(monthly_cost, monthly_work_hours)
annual_total_work_hours = monthly_work_hours * 12
project_annual_call_hours = project_annual_calls * avg_call_hours
buffered_project_hours = project_annual_call_hours * (1 + capacity_buffer)
hour_based_capacity = safe_div(buffered_project_hours, annual_total_work_hours)
hour_based_allocated_cost = hourly_person_cost * buffered_project_hours
capacity_allocated_cost = allocated_person_cost
capacity_gap = hour_based_capacity - final_capacity
cost_gap = hour_based_allocated_cost - capacity_allocated_cost

is_consistent = (
    abs(monthly_hours_gap) <= 1
    and abs(capacity_gap) < 0.0001
    and abs(cost_gap) < 1
)

risk_total = oncall_risk_pct + critical_risk_pct + onsite_risk_pct + backup_risk_pct
if risk_total:
    s1 = oncall_risk_pct / risk_total * 100
    s2 = s1 + critical_risk_pct / risk_total * 100
    s3 = s2 + onsite_risk_pct / risk_total * 100
else:
    s1, s2, s3 = 25, 50, 75

now_text = datetime.now().strftime("%d.%m.%Y • %H:%M")

# =========================================================
# HEADER
# =========================================================
htm(f"""
<div class="topbar">
  <div>
    <div class="kicker">Infrastructure Services / Commercial Model</div>
    <div class="title">7x24 Sunucu Bakım Fiyatlama</div>
    <div class="subtitle">Maliyet, kapasite, risk ve adam/saat doğrulamasını tek bakışta yönetin.</div>
  </div>
  <div class="top-meta">
    <div class="pills">
      <div class="pill good">● Model Aktif</div>
      <div class="pill">Baz Kapasite {pct_decimal(base_capacity)}</div>
      <div class="pill">Nihai Kapasite {pct_decimal(final_capacity)}</div>
      <div class="pill">Risk {pct_decimal(total_risk)}</div>
    </div>
    <div class="timestamp">Son hesaplama · {now_text}</div>
  </div>
</div>
""")

status_text = "TUTARLI" if is_consistent else "KONTROL ET"
status_color = "#4ed0a4" if is_consistent else "#f3b95f"
status_sub = "Çağrı ve saat bazlı hesaplar eşleşiyor" if is_consistent else "Kapasite doğrulaması kontrol edilmeli"

# =========================================================
# PRIMARY
# =========================================================
htm(f"""
<div class="primary-grid">
  <div class="primary accent" style="--pc:#58e0c1">
    <div class="p-label">Yıllık Satış Fiyatı</div>
    <div class="p-value">{tl(final_sale_price)}</div>
    <div class="p-sub">Nihai yıllık teklif</div>
  </div>

  <div class="primary" style="--pc:#5aa7ff">
    <div class="p-label">Aylık Eşdeğer</div>
    <div class="p-value">{tl(monthly_sale_price)}</div>
    <div class="p-sub">12 aya bölünmüş eşdeğer</div>
  </div>

  <div class="primary" style="--pc:{status_color}">
    <div class="p-label">Kapasite Doğrulama</div>
    <div class="p-value">{status_text}</div>
    <div class="p-sub">{status_sub}</div>
  </div>
</div>
""")

htm(f"""
<div class="compact-grid">
  <div class="compact"><div class="c-label">Baz Kapasite</div><div class="c-value">{pct_decimal(base_capacity)}</div></div>
  <div class="compact"><div class="c-label">Nihai Kapasite</div><div class="c-value">{pct_decimal(final_capacity)}</div></div>
  <div class="compact"><div class="c-label">Tahsis Edilen Personel</div><div class="c-value">{tl(allocated_person_cost)}</div></div>
  <div class="compact"><div class="c-label">Toplam Risk</div><div class="c-value">{pct_decimal(total_risk)}</div></div>
  <div class="compact"><div class="c-label">Hizmet Satış Fiyatı</div><div class="c-value">{tl(service_sale_price)}</div></div>
  <div class="compact"><div class="c-label">USD Karşılığı</div><div class="c-value">{usd(sale_price_usd)}</div></div>
</div>
""")

# =========================================================
# TABS
# =========================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "Özet",
    "Kapasite",
    "Adam / Saat",
    "Hesap Detayları",
])

with tab1:
    c1, c2, c3 = st.columns([1.18, .95, .92], gap="medium")

    with c1:
        htm(f"""
        <div class="panel">
          <div class="panel-title">Fiyat Akışı</div>
          <div class="flow-item"><div class="flow-num">1</div><div><div class="flow-name">Yıllık uzman maliyeti</div><div class="flow-note">{tl(monthly_cost)} × 12</div></div><div class="flow-val">{tl(annual_person_cost)}</div></div>
          <div class="flow-item"><div class="flow-num">2</div><div><div class="flow-name">Kapasiteye göre tahsis</div><div class="flow-note">{pct_decimal(final_capacity)} nihai kapasite</div></div><div class="flow-val">{tl(allocated_person_cost)}</div></div>
          <div class="flow-item"><div class="flow-num">3</div><div><div class="flow-name">SLA / operasyon risk primi</div><div class="flow-note">Toplam risk {pct_decimal(total_risk)}</div></div><div class="flow-val">{tl(risk_premium)}</div></div>
          <div class="flow-item"><div class="flow-num">4</div><div><div class="flow-name">Hizmet maliyeti</div><div class="flow-note">Tahsis + risk primi</div></div><div class="flow-val">{tl(service_cost)}</div></div>
          <div class="flow-item"><div class="flow-num">5</div><div><div class="flow-name">Marjlı hizmet satış fiyatı</div><div class="flow-note">{pct_number(profit_margin_pct)} hedef marj</div></div><div class="flow-val">{tl(service_sale_price)}</div></div>
          <div class="flow-item"><div class="flow-num">6</div><div><div class="flow-name">Nihai yıllık teklif</div><div class="flow-note">Direkt giderler dahil</div></div><div class="flow-val final">{tl(final_sale_price)}</div></div>
        </div>
        """)

    with c2:
        htm(f"""
        <div class="panel">
          <div class="panel-title">Risk Dağılımı</div>
          <div class="risk-wrap">
            <div class="donut" style="--s1:{s1:.2f}%;--s2:{s2:.2f}%;--s3:{s3:.2f}%;">
              <div class="donut-center"><strong>{pct_decimal(total_risk)}</strong><span>Toplam Risk</span></div>
            </div>
            <div>
              <div class="legend"><i class="dot" style="background:#52d9c3"></i><div class="lname">7x24 Hazır Bulunma</div><div class="lval">{pct_number(oncall_risk_pct)}</div></div>
              <div class="legend"><i class="dot" style="background:#8978ee"></i><div class="lname">Kritik Sistemler</div><div class="lval">{pct_number(critical_risk_pct)}</div></div>
              <div class="legend"><i class="dot" style="background:#4da0ed"></i><div class="lname">Onsite / Parça Değişimi</div><div class="lval">{pct_number(onsite_risk_pct)}</div></div>
              <div class="legend"><i class="dot" style="background:#dba74e"></i><div class="lname">Yedek Kaynak / Süreklilik</div><div class="lval">{pct_number(backup_risk_pct)}</div></div>
            </div>
          </div>
        </div>
        """)

    with c3:
        htm(f"""
        <div class="panel">
          <div class="panel-title">Teklif Özeti</div>
          <div class="summary-row"><div class="summary-key">Aylık uzman maliyeti</div><div class="summary-value">{tl(monthly_cost)}</div></div>
          <div class="summary-row"><div class="summary-key">Uzman aylık çağrı ortalaması</div><div class="summary-value">{tr_num(avg_monthly_engineer_calls,0)}</div></div>
          <div class="summary-row"><div class="summary-key">Proje yıllık çağrı</div><div class="summary-value">{tr_num(project_annual_calls,0)}</div></div>
          <div class="summary-row"><div class="summary-key">Nihai kapasite</div><div class="summary-value">{pct_decimal(final_capacity)}</div></div>
          <div class="summary-row"><div class="summary-key">Direkt giderler</div><div class="summary-value">{tl(annual_direct_cost)}</div></div>
          <div class="summary-row"><div class="summary-key">Hedef marj</div><div class="summary-value">{pct_number(profit_margin_pct)}</div></div>
          <div class="summary-row"><div class="summary-key">USD kuru</div><div class="summary-value">{tl(usd_try,2)}</div></div>
          <div class="summary-row"><div class="summary-key">Markup</div><div class="summary-value">{pct_decimal(markup)}</div></div>
        </div>
        """)

with tab2:
    htm(f"""
    <div class="logic-grid">
      <div class="logic"><div class="logic-label">Aylık Ortalama Çağrı</div><div class="logic-value">{tr_num(avg_monthly_engineer_calls,0)}</div><div class="logic-note">adet / ay</div></div>
      <div class="logic"><div class="logic-label">Yıllık Toplam Çağrı</div><div class="logic-value">{tr_num(annual_engineer_calls,0)}</div><div class="logic-note">{tr_num(avg_monthly_engineer_calls,0)} × 12</div></div>
      <div class="logic"><div class="logic-label">Proje Yıllık Çağrı</div><div class="logic-value">{tr_num(project_annual_calls,0)}</div><div class="logic-note">proje parametresi</div></div>
      <div class="logic"><div class="logic-label">Nihai Kapasite</div><div class="logic-value">{pct_decimal(final_capacity)}</div><div class="logic-note">buffer dahil</div></div>
    </div>
    """)

    l, r = st.columns(2, gap="medium")
    with l:
        htm(f"""
        <div class="panel">
          <div class="panel-title">Kapasite Formülü</div>
          <div class="formula"><div class="formula-k">Yıllık çağrı kapasitesi</div><div class="formula-v">{tr_num(avg_monthly_engineer_calls,0)} × 12 = <strong>{tr_num(annual_engineer_calls,0)} çağrı / yıl</strong></div></div>
          <div class="formula"><div class="formula-k">Buffer öncesi kapasite</div><div class="formula-v">{tr_num(project_annual_calls,0)} ÷ {tr_num(annual_engineer_calls,0)} = <strong>{pct_decimal(base_capacity)}</strong></div></div>
          <div class="formula"><div class="formula-k">Nihai kapasite</div><div class="formula-v">{pct_decimal(base_capacity)} × (1 + {pct_number(capacity_buffer_pct)}) = <strong>{pct_decimal(final_capacity)}</strong></div></div>
        </div>
        """)
    with r:
        htm(f"""
        <div class="panel">
          <div class="panel-title">Kapasitenin Maliyet Karşılığı</div>
          <div class="summary-row"><div class="summary-key">Yıllık uzman maliyeti</div><div class="summary-value">{tl(annual_person_cost)}</div></div>
          <div class="summary-row"><div class="summary-key">Buffer öncesi proje payı</div><div class="summary-value">{pct_decimal(base_capacity)}</div></div>
          <div class="summary-row"><div class="summary-key">Kapasite buffer</div><div class="summary-value">{pct_number(capacity_buffer_pct)}</div></div>
          <div class="summary-row"><div class="summary-key">Nihai kapasite</div><div class="summary-value">{pct_decimal(final_capacity)}</div></div>
          <div class="summary-row"><div class="summary-key">Tahsis edilen personel</div><div class="summary-value">{tl(allocated_person_cost)}</div></div>
        </div>
        """)

with tab3:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Aylık Çağrı Kapasitesi / Saat", f"{tr_num(monthly_call_capacity_hours,1)} saat")
    m2.metric("Aylık Çalışılabilir Saat", f"{tr_num(monthly_work_hours,1)} saat")
    m3.metric("Saatten Türetilen Kapasite", pct_decimal(hour_based_capacity))
    m4.metric("Çağrıdan Türetilen Kapasite", pct_decimal(final_capacity))

    st.write("")

    if is_consistent:
        htm(f"""
        <div class="status ok">
          ✓ TUTARLI — Saat bazlı kapasite <b>{pct_decimal(hour_based_capacity)}</b>,
          çağrı bazlı kapasite <b>{pct_decimal(final_capacity)}</b>.
          Adam/saat tahsis maliyeti ile capacity allocation maliyeti eşleşiyor.
        </div>
        """)
    else:
        htm(f"""
        <div class="status warn">
          ⚠ KONTROL GEREKİYOR — Saat bazlı kapasite <b>{pct_decimal(hour_based_capacity)}</b>,
          çağrı bazlı kapasite <b>{pct_decimal(final_capacity)}</b>.
          Aylık saat farkı <b>{tr_num(monthly_hours_gap,1)} saat</b>,
          tahsis maliyeti farkı <b>{tl(cost_gap)}</b>.
        </div>
        """)

    st.write("")
    l, r = st.columns(2, gap="medium")
    with l:
        htm(f"""
        <div class="panel">
          <div class="panel-title">Saat Bazlı Kapasite</div>
          <div class="formula"><div class="formula-k">Aylık çağrı kapasitesinin saat karşılığı</div><div class="formula-v">{tr_num(avg_monthly_engineer_calls,0)} × {tr_num(avg_call_hours,1)} = <strong>{tr_num(monthly_call_capacity_hours,1)} saat</strong></div></div>
          <div class="formula"><div class="formula-k">Projenin yıllık çağrı iş yükü</div><div class="formula-v">{tr_num(project_annual_calls,0)} × {tr_num(avg_call_hours,1)} = <strong>{tr_num(project_annual_call_hours,1)} saat</strong></div></div>
          <div class="formula"><div class="formula-k">Buffer dahil proje süresi</div><div class="formula-v">{tr_num(project_annual_call_hours,1)} × (1 + {pct_number(capacity_buffer_pct)}) = <strong>{tr_num(buffered_project_hours,1)} saat</strong></div></div>
          <div class="formula"><div class="formula-k">Saat bazlı kapasite</div><div class="formula-v">{tr_num(buffered_project_hours,1)} ÷ {tr_num(annual_total_work_hours,1)} = <strong>{pct_decimal(hour_based_capacity)}</strong></div></div>
        </div>
        """)
    with r:
        htm(f"""
        <div class="panel">
          <div class="panel-title">Maliyet Eşleştirmesi</div>
          <div class="formula"><div class="formula-k">Saatlik personel maliyeti</div><div class="formula-v">{tl(monthly_cost)} ÷ {tr_num(monthly_work_hours,1)} = <strong>{tl(hourly_person_cost,2)} / saat</strong></div></div>
          <div class="formula"><div class="formula-k">Adam / saat bazlı tahsis maliyeti</div><div class="formula-v">{tl(hourly_person_cost,2)} × {tr_num(buffered_project_hours,1)} = <strong>{tl(hour_based_allocated_cost)}</strong></div></div>
          <div class="formula"><div class="formula-k">Capacity allocation tahsis maliyeti</div><div class="formula-v">{tl(annual_person_cost)} × {pct_decimal(final_capacity)} = <strong>{tl(capacity_allocated_cost)}</strong></div></div>
        </div>
        """)

with tab4:
    l, r = st.columns(2, gap="medium")
    with l:
        htm(f"""
        <div class="panel">
          <div class="panel-title">Maliyet Modeli</div>
          <div class="formula"><div class="formula-k">Yıllık personel maliyeti</div><div class="formula-v">{tl(monthly_cost)} × 12 = <strong>{tl(annual_person_cost)}</strong></div></div>
          <div class="formula"><div class="formula-k">Tahsis edilen personel</div><div class="formula-v">{tl(annual_person_cost)} × {pct_decimal(final_capacity)} = <strong>{tl(allocated_person_cost)}</strong></div></div>
          <div class="formula"><div class="formula-k">Risk primi</div><div class="formula-v">{tl(allocated_person_cost)} × {pct_decimal(total_risk)} = <strong>{tl(risk_premium)}</strong></div></div>
          <div class="formula"><div class="formula-k">Hizmet maliyeti</div><div class="formula-v">{tl(allocated_person_cost)} + {tl(risk_premium)} = <strong>{tl(service_cost)}</strong></div></div>
        </div>
        """)
    with r:
        htm(f"""
        <div class="panel">
          <div class="panel-title">Satış Modeli</div>
          <div class="formula"><div class="formula-k">Marjlı hizmet fiyatı</div><div class="formula-v">{tl(service_cost)} ÷ (1 - {pct_number(profit_margin_pct)}) = <strong>{tl(service_sale_price)}</strong></div></div>
          <div class="formula"><div class="formula-k">Nihai yıllık satış fiyatı</div><div class="formula-v">{tl(service_sale_price)} + {tl(annual_direct_cost)} = <strong>{tl(final_sale_price)}</strong></div></div>
          <div class="formula"><div class="formula-k">Aylık eşdeğer</div><div class="formula-v">{tl(final_sale_price)} ÷ 12 = <strong>{tl(monthly_sale_price)}</strong></div></div>
          <div class="formula"><div class="formula-k">USD karşılığı</div><div class="formula-v">{tl(final_sale_price)} ÷ {tl(usd_try,2)} = <strong>{usd(sale_price_usd)}</strong></div></div>
        </div>
        """)

htm(f"""
<div class="footerbar">
  <span>7x24 Server Maintenance Pricing Engine</span>
  <span>Gerçek zamanlı hesaplama · {now_text}</span>
</div>
""")
