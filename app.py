"""
World-Class Expense Analytics Dashboard
Senior Data Analyst | Business Intelligence | Streamlit
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
from datetime import datetime, timedelta
import io

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="FinSight — Analytics Dashboard",
    page_icon="💹",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# THEME & CSS
# ─────────────────────────────────────────────
# ─────────────────────────────────────────────
# THEME & CSS  — replace the entire st.markdown("""<style>...""") block
# ─────────────────────────────────────────────
st.markdown("""
<style>
  /* ── Base ── */
  [data-testid="stAppViewContainer"] { background: #f4f6f9; }
  [data-testid="stSidebar"]          { background: #1e2a3a; }
  [data-testid="stSidebar"] *        { color: #e2e8f0 !important; }
  [data-testid="stSidebar"] label    { color: #94a3b8 !important; font-size:0.8rem; }

  /* ── KPI Cards ── */
  .kpi-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-left: 5px solid #3b82f6;
    border-radius: 10px;
    padding: 18px 20px;
    margin-bottom: 10px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
  }
  .kpi-icon  { font-size: 1.4rem; margin-bottom: 4px; }
  .kpi-label { font-size: 0.75rem; color: #64748b; font-weight:700;
               text-transform:uppercase; letter-spacing:.06em; }
  .kpi-value { font-size: 1.6rem; font-weight: 800; color: #1e293b; line-height:1.1; }
  .kpi-sub   { font-size: 0.75rem; color: #3b82f6; margin-top: 4px; }

  /* ── Alert variants ── */
  .kpi-card.red   { border-left-color:#ef4444; }
  .kpi-card.red   .kpi-value { color:#991b1b; }
  .kpi-card.red   .kpi-sub   { color:#ef4444; }

  .kpi-card.amber { border-left-color:#f59e0b; }
  .kpi-card.amber .kpi-value { color:#78350f; }
  .kpi-card.amber .kpi-sub   { color:#d97706; }

  .kpi-card.blue  { border-left-color:#3b82f6; }
  .kpi-card.blue  .kpi-value { color:#1e3a8a; }
  .kpi-card.blue  .kpi-sub   { color:#3b82f6; }

  .kpi-card.green { border-left-color:#10b981; }
  .kpi-card.green .kpi-value { color:#064e3b; }
  .kpi-card.green .kpi-sub   { color:#10b981; }

  /* ── Section titles ── */
  .section-title {
    font-size: 1.05rem; font-weight: 700; color: #1e293b;
    border-bottom: 2px solid #3b82f6;
    padding-bottom: 5px; margin-bottom: 18px;
  }

  /* ── Insight chips ── */
  .insight-box {
    background:#ffffff; border:1px solid #e2e8f0;
    border-radius:10px; padding:14px 18px; margin-bottom:8px;
    display:flex; align-items:flex-start; gap:12px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
  }
  .insight-icon { font-size:1.3rem; min-width:28px; }
  .insight-text { font-size:0.86rem; color:#1e293b; line-height:1.55; }

  /* ── Tabs ── */
  button[data-baseweb="tab"] { font-size:0.82rem; font-weight:600; color:#475569; }
  button[data-baseweb="tab"][aria-selected="true"] {
    color:#3b82f6 !important;
    border-bottom:3px solid #3b82f6 !important;
  }

  /* ── Table ── */
  .stDataFrame { border-radius:10px; overflow:hidden; }

  /* ── Header ── */
  .dashboard-header {
    background: #1e2a3a;
    border-radius: 14px; padding: 28px 32px; margin-bottom: 24px;
    color: white;
    border-left: 6px solid #3b82f6;
  }
  .dashboard-header h1 { font-size:1.9rem; font-weight:900; margin:0; color:#ffffff; }
  .dashboard-header p  { font-size:0.88rem; opacity:0.75; margin:5px 0 0 0; }
</style>
""", unsafe_allow_html=True)
# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def fmt_inr(v):
    """Format number as Indian currency (₹ with Cr/L suffix)."""
    if pd.isna(v): return "N/A"
    v = float(v)
    if abs(v) >= 1e7:  return f"₹{v/1e7:.2f} Cr"
    if abs(v) >= 1e5:  return f"₹{v/1e5:.2f} L"
    return f"₹{v:,.0f}"

def fmt_num(v):
    if pd.isna(v): return "N/A"
    return f"{float(v):,.0f}"

def pct(a, b):
    return f"{(a/b*100):.1f}%" if b else "0%"

def kpi(icon, label, value, sub="", css=""):
    return f"""
    <div class="kpi-card {css}">
      <div class="kpi-icon">{icon}</div>
      <div class="kpi-label">{label}</div>
      <div class="kpi-value">{value}</div>
      {'<div class="kpi-sub">'+sub+'</div>' if sub else ''}
    </div>"""

def plotly_defaults(fig, h=420):
    fig.update_layout(
        height=h,
        margin=dict(l=60, r=30, t=55, b=110),   # b=10 was clipping ALL x labels
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",                   # NOT transparent — that was the blur issue
        font=dict(family="Inter,sans-serif", size=13, color="#1e293b"),
        legend=dict(
            bgcolor="#ffffff",
            bordercolor="#e2e8f0",
            borderwidth=1,
            font=dict(size=12, color="#1e293b")
        ),
    )
    fig.update_xaxes(
        showgrid=True, gridcolor="#f1f5f9", gridwidth=1,
        tickfont=dict(size=12, color="#1e293b"),
        title_font=dict(size=13, color="#1e293b"),
        showticklabels=True,
        automargin=True                           # auto-expands margin for long labels
    )
    fig.update_yaxes(
        showgrid=True, gridcolor="#f1f5f9", gridwidth=1,
        tickfont=dict(size=12, color="#1e293b"),
        title_font=dict(size=13, color="#1e293b"),
        showticklabels=True,
        automargin=True
    )
    return fig
ACCENT = "#3b82f6"
GREEN  = "#28a745"
GREENS = px.colors.sequential.Greens
QUAL   = ["#28a745","#20c997","#6f42c1","#fd7e14","#007bff","#dc3545","#ffc107","#17a2b8","#e83e8c","#6c757d","#343a40","#4db6ac"]

# ─────────────────────────────────────────────
# DATA LOADING & COLUMN DETECTION
# ─────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_data():
    df = pd.read_excel("cleaned_data.xlsx", parse_dates=["submission_date","entry_date"])

    # ── Normalise column aliases ──
    aliases = {
        "amount": ["amount_inr","amount","total","expense_amount","amt"],
        "date":   ["submission_date","date","expense_date","txn_date","transaction_date"],
        "dept":   ["department","dept","division","team"],
        "emp":    ["submitted_by","employee","employee_name","name","submitter"],
        "vendor": ["canonical_vendor","vendor","supplier","merchant"],
        "status": ["approval_status","status","approval"],
        "cat":    ["description","category","expense_category"],
        "personal": ["is_personal"],
        "flagged":  ["is_flagged"],
        "dup":      ["is_duplicate"],
        "currency": ["original_currency","currency"],
    }
    cols = {}
    for key, options in aliases.items():
        for o in options:
            if o in df.columns:
                cols[key] = o
                break

    # ── Derived columns ──
    date_col = cols.get("date","submission_date")
    if date_col in df.columns:
        df["_month"]   = df[date_col].dt.to_period("M").astype(str)
        df["_quarter"] = df[date_col].dt.to_period("Q").astype(str)
        df["_year"]    = df[date_col].dt.year
        df["_week"]    = df[date_col].dt.isocalendar().week.astype("Int64").astype("float64")
        df["_dow"]     = df[date_col].dt.day_name()
        df["_monthnum"]= df[date_col].dt.month

    return df, cols

df_raw, COLS = load_data()

# ─────────────────────────────────────────────
# SIDEBAR FILTERS
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔍 Filters")
    st.markdown("---")

    # Date range
    date_col = COLS.get("date","submission_date")
    dmin = df_raw[date_col].dropna().min().date()
    dmax = df_raw[date_col].dropna().max().date()
    d_start, d_end = st.date_input("📅 Date Range", value=(dmin, dmax), min_value=dmin, max_value=dmax)

    # Categorical filters
    dept_col  = COLS.get("dept","department")
    emp_col   = COLS.get("emp","submitted_by")
    vendor_col= COLS.get("vendor","canonical_vendor")
    status_col= COLS.get("status","approval_status")
    cur_col   = COLS.get("currency","original_currency")

    all_depts   = sorted(df_raw[dept_col].dropna().unique())
    all_statuses= sorted(df_raw[status_col].dropna().unique()) if status_col in df_raw else []
    all_curr    = sorted(df_raw[cur_col].dropna().unique()) if cur_col in df_raw else []

    sel_dept   = st.multiselect("🏢 Department",   all_depts,   placeholder="All")
    sel_status = st.multiselect("✅ Approval Status", all_statuses, placeholder="All")
    sel_curr   = st.multiselect("💱 Currency",     all_curr,    placeholder="All")

    personal_filter = st.radio("👤 Expense Type", ["All","Business Only","Personal Only"], horizontal=True)

    st.markdown("---")
    st.markdown("### 💾 Export")
    export_btn = st.button("⬇️ Download Filtered Data", use_container_width=True)

# ─────────────────────────────────────────────
# APPLY FILTERS
# ─────────────────────────────────────────────
df = df_raw.copy()
df = df[df[date_col].notna() & (df[date_col].dt.date >= d_start) & (df[date_col].dt.date <= d_end)]
if sel_dept:   df = df[df[dept_col].isin(sel_dept)]
if sel_status: df = df[df[status_col].isin(sel_status)]
if sel_curr:   df = df[df[cur_col].isin(sel_curr)]
if personal_filter == "Business Only":
    df = df[df["is_personal"] == False]
elif personal_filter == "Personal Only":
    df = df[df["is_personal"] == True]

amt_col = COLS.get("amount","amount_inr")

if export_btn:
    buf = io.BytesIO()
    df.to_excel(buf, index=False)
    st.sidebar.download_button("💾 Click to Download", buf.getvalue(), "filtered_expenses.xlsx", use_container_width=True)

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown(f"""
<div class="dashboard-header">
  <h1>💹 FinSight Analytics Dashboard</h1>
  <p>Real-time Business Expense Intelligence &nbsp;|&nbsp;
     {len(df):,} records &nbsp;|&nbsp;
     {d_start.strftime('%d %b %Y')} → {d_end.strftime('%d %b %Y')}
  </p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tabs = st.tabs([
    "📊 Executive Summary",
    "👤 Personal Expenses",
    "🗂️ Category Analysis",
    "🏢 Department Analysis",
    "👥 Employee Analysis",
    "📈 Time Series",
    "🏪 Vendor Analysis",
    "🚨 Anomaly Detection",
    "🔬 Data Quality",
    "🤖 AI Insights",
    "🧠 Advanced Insights Engine",
])

# ═══════════════════════════════════════════════════════════════
# TAB 1 — EXECUTIVE SUMMARY
# ═══════════════════════════════════════════════════════════════
with tabs[0]:
    st.markdown('<div class="section-title">📊 Executive KPIs</div>', unsafe_allow_html=True)

    total_amt     = df[amt_col].sum()
    approved      = df[df[status_col]=="approved"][amt_col].sum() if "approved" in df[status_col].values else 0
    rejected      = df[df[status_col]=="rejected"][amt_col].sum() if "rejected" in df[status_col].values else 0
    pending       = df[df[status_col]=="pending"][amt_col].sum()
    n_records     = len(df)
    n_emp         = df[emp_col].nunique()
    n_dept        = df[dept_col].nunique()
    avg_exp       = df[amt_col].mean()
    med_exp       = df[amt_col].median()
    max_exp       = df[amt_col].max()
    min_exp       = df[df[amt_col]>0][amt_col].min()
    n_flagged     = df["is_flagged"].sum()
    pct_flagged   = n_flagged/n_records*100
    dup_removed   = df_raw["is_duplicate"].sum()
    null_pct      = df.isnull().sum().sum()/(df.shape[0]*df.shape[1])*100
    dq_score      = max(0, 100 - null_pct - (dup_removed/len(df_raw)*10))

    r1 = st.columns(5)
    r1[0].markdown(kpi("💰","Total Expenses (INR)", fmt_inr(total_amt), f"{n_records:,} transactions"), unsafe_allow_html=True)
    r1[1].markdown(kpi("✅","Pending Amount", fmt_inr(pending), pct(pending,total_amt)+" of total","amber"), unsafe_allow_html=True)
    r1[2].markdown(kpi("🚩","Flagged Transactions", fmt_num(n_flagged), f"{pct_flagged:.1f}% flagged","red"), unsafe_allow_html=True)
    r1[3].markdown(kpi("👥","Unique Employees", fmt_num(n_emp), f"Across {n_dept} depts"), unsafe_allow_html=True)
    r1[4].markdown(kpi("🏢","Departments", fmt_num(n_dept), "Active departments"), unsafe_allow_html=True)

    r2 = st.columns(5)
    r2[0].markdown(kpi("📈","Average Expense", fmt_inr(avg_exp), "Per transaction"), unsafe_allow_html=True)
    r2[1].markdown(kpi("📊","Median Expense",  fmt_inr(med_exp), "50th percentile"), unsafe_allow_html=True)
    r2[2].markdown(kpi("🔝","Highest Expense", fmt_inr(max_exp), "Single transaction","red"), unsafe_allow_html=True)
    r2[3].markdown(kpi("🔽","Lowest Expense",  fmt_inr(min_exp), "Minimum positive"), unsafe_allow_html=True)
    r2[4].markdown(kpi("🧹","Data Quality Score", f"{dq_score:.1f}/100", f"{dup_removed} dupes removed","blue"), unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="section-title">📦 Approval Status Breakdown</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        status_grp = df.groupby(status_col)[amt_col].agg(["sum","count"]).reset_index()
        status_grp.columns = ["Status","Amount","Count"]
        status_grp["Status"] = status_grp["Status"].str.strip().str.title()
        fig = px.bar(status_grp, x="Status", y="Amount", color="Status",
                     color_discrete_sequence=QUAL,
                     text=status_grp["Count"].apply(lambda x: f"{x:,} txns"),
                     title="Amount by Approval Status")
        fig.update_traces(textposition="outside", textfont=dict(size=12, color="#1e293b"))
        fig.update_xaxes(title="Status", tickfont=dict(size=13, color="#1e293b"), showticklabels=True)
        fig.update_yaxes(title="Amount (INR)", tickformat=",.0f")
        st.plotly_chart(plotly_defaults(fig, h=400), use_container_width=True)

    with c2:
        curr_grp = df.groupby(cur_col)[amt_col].sum().reset_index()
        curr_grp.columns = ["Currency","Amount"]
        curr_grp["Amount_Label"] = curr_grp["Amount"].apply(fmt_inr)
        fig2 = px.pie(curr_grp, names="Currency", values="Amount",
                      color_discrete_sequence=QUAL, title="Spend by Currency",
                      hole=0.45)
        fig2.update_traces(
            textposition="inside",
            textinfo="percent+label",
            textfont=dict(size=13, color="#ffffff"),
            pull=[0.03] * len(curr_grp),
            hovertemplate="<b>%{label}</b><br>%{customdata}<br>%{percent}<extra></extra>",
            customdata=curr_grp["Amount_Label"]
        )
        st.plotly_chart(plotly_defaults(fig2, h=400), use_container_width=True)

    # Monthly overview
    st.markdown('<div class="section-title">📅 Monthly Spend Overview</div>', unsafe_allow_html=True)
    mon = df.groupby("_month")[amt_col].sum().reset_index().sort_values("_month")
    fig3 = px.area(mon, x="_month", y=amt_col, title="Monthly Total Expenses (INR)",
               color_discrete_sequence=[GREEN], markers=True)
    fig3.update_traces(fill="tozeroy", line_color=GREEN, marker_color=GREEN)
    fig3.update_xaxes(title="Month", tickangle=45, tickfont=dict(size=11),
                  showticklabels=True)   # ADD THIS
    fig3.update_yaxes(title="Amount (INR)", tickfont=dict(size=11),
                  showticklabels=True)   # ADD THIS
    st.plotly_chart(plotly_defaults(fig3, h=400), use_container_width=True)

# ═══════════════════════════════════════════════════════════════
# TAB 2 — PERSONAL EXPENSES
# ═══════════════════════════════════════════════════════════════
with tabs[1]:
    st.markdown('<div class="section-title">👤 Personal vs Business Expense Analysis</div>', unsafe_allow_html=True)

    personal_col = COLS.get("personal","is_personal")
    biz  = df[df[personal_col]==False][amt_col].sum()
    pers = df[df[personal_col]==True][amt_col].sum()
    n_biz  = (df[personal_col]==False).sum()
    n_pers = (df[personal_col]==True).sum()

    c1,c2,c3,c4 = st.columns(4)
    c1.markdown(kpi("💼","Business Expenses", fmt_inr(biz), pct(biz, biz+pers)), unsafe_allow_html=True)
    c2.markdown(kpi("🧾","Personal Expenses", fmt_inr(pers), pct(pers, biz+pers),"red"), unsafe_allow_html=True)
    c3.markdown(kpi("📋","Business Records", fmt_num(n_biz), pct(n_biz, len(df))), unsafe_allow_html=True)
    c4.markdown(kpi("📝","Personal Records", fmt_num(n_pers), pct(n_pers, len(df)),"amber"), unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        pie_data = pd.DataFrame({"Type":["Business","Personal"],"Amount":[biz,pers]})
        fig = px.pie(pie_data, names="Type", values="Amount",
                     color_discrete_sequence=["#28a745","#dc3545"],
                     title="Business vs Personal Split", hole=0.5)
        fig.update_traces(textinfo="percent+label+value", pull=[0,0.05])
        st.plotly_chart(plotly_defaults(fig), use_container_width=True)

    with c2:
        # Top personal spenders
        top_pers = (df[df[personal_col]==True]
                    .groupby(emp_col)[amt_col].sum()
                    .sort_values(ascending=False).head(10).reset_index())
        top_pers.columns = ["Employee","Personal Spend"]
        fig2 = px.bar(top_pers, x="Personal Spend", y="Employee", orientation="h",
                      color="Personal Spend", color_continuous_scale=px.colors.sequential.Reds,
                      title="Top 10 Personal Spenders")
        fig2.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(plotly_defaults(fig2), use_container_width=True)

    # Personal trend over time
    st.markdown('<div class="section-title">📈 Personal Expense Trend</div>', unsafe_allow_html=True)
    # REPLACE the personal trend chart:
    pers_trend = (df.groupby(["_month", personal_col])[amt_col].sum()
              .reset_index().sort_values("_month"))
    pers_trend[personal_col] = pers_trend[personal_col].map({True:"Personal", False:"Business"})

    fig3 = px.line(
        pers_trend, x="_month", y=amt_col,
        color=personal_col,
        color_discrete_map={"Business": ACCENT, "Personal": "#ef4444"},
        title="Monthly Business vs Personal Spend",
        markers=True
    )
    fig3.update_traces(line=dict(width=2.5), marker=dict(size=6))
    fig3.update_xaxes(
        title="Month", tickangle=45,
        tickfont=dict(size=11, color="#1e293b"),
        showticklabels=True
    )
    fig3.update_yaxes(
        title="Amount (INR)",
        tickformat=",.0f",
        tickfont=dict(size=12, color="#1e293b")
    )
    st.plotly_chart(plotly_defaults(fig3, h=400), use_container_width=True)

# ═══════════════════════════════════════════════════════════════
# TAB 3 — CATEGORY ANALYSIS
# ═══════════════════════════════════════════════════════════════
with tabs[2]:
    st.markdown('<div class="section-title">🗂️ Category (Vendor) Spending Analysis</div>', unsafe_allow_html=True)

    # Using vendor as proxy for category since no dedicated category column
    cat_col = vendor_col
    cat_grp = (df.groupby(cat_col)[amt_col].agg(["sum","count"])
               .reset_index().sort_values("sum", ascending=False))
    cat_grp.columns = ["Category","Total Amount","Count"]
    cat_grp["% Share"] = (cat_grp["Total Amount"]/cat_grp["Total Amount"].sum()*100).round(2)

    c1, c2 = st.columns(2)
    with c1:
        top10 = cat_grp.head(10)
        fig = px.bar(top10, x="Total Amount", y="Category", orientation="h",
                     color="Total Amount", color_continuous_scale=GREENS,
                     title="Top 10 Vendors by Total Spend")
        fig.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(plotly_defaults(fig), use_container_width=True)

    with c2:
        top15 = cat_grp.head(15)
        fig2 = px.treemap(top15, path=["Category"], values="Total Amount",
                          color="Total Amount", color_continuous_scale=GREENS,
                          title="Vendor Spend Treemap")
        st.plotly_chart(plotly_defaults(fig2), use_container_width=True)

    # Pareto chart
    st.markdown('<div class="section-title">📊 Pareto Analysis — Cumulative Vendor Contribution</div>', unsafe_allow_html=True)
    pareto = cat_grp.head(20).copy()
    pareto["Cumulative %"] = pareto["% Share"].cumsum()
    fig3 = make_subplots(specs=[[{"secondary_y": True}]])
    fig3.add_trace(go.Bar(x=pareto["Category"], y=pareto["Total Amount"],
                          name="Amount", marker_color=GREEN), secondary_y=False)
    fig3.add_trace(go.Scatter(x=pareto["Category"], y=pareto["Cumulative %"],
                               name="Cumulative %", line=dict(color="#dc3545", width=2.5),
                               mode="lines+markers"), secondary_y=True)
    fig3.add_hline(y=80, line_dash="dash", line_color="#ffc107", secondary_y=True, annotation_text="80%")
    fig3.update_layout(height=400, margin=dict(l=10,r=10,t=40,b=80),
                       paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                       title="Pareto: Top 20 Vendors")
    fig3.update_xaxes(tickangle=45)
    fig3.update_yaxes(title_text="Amount (INR)", secondary_y=False)
    fig3.update_yaxes(title_text="Cumulative %", secondary_y=True)
    st.plotly_chart(fig3, use_container_width=True)

    # Heatmap: vendor × month
    st.markdown('<div class="section-title">🔥 Top Vendors × Month Heatmap</div>', unsafe_allow_html=True)
    top_vendors = cat_grp.head(12)["Category"].tolist()
    hm = (df[df[cat_col].isin(top_vendors)]
          .groupby([cat_col,"_month"])[amt_col].sum()
          .reset_index().pivot(index=cat_col, columns="_month", values=amt_col).fillna(0))
    fig4 = px.imshow(hm, color_continuous_scale=GREENS, aspect="auto",
                     title="Vendor Spend Heatmap by Month")
    fig4.update_xaxes(tickangle=45)
    st.plotly_chart(plotly_defaults(fig4, 420), use_container_width=True)

# ═══════════════════════════════════════════════════════════════
# TAB 4 — DEPARTMENT ANALYSIS
# ═══════════════════════════════════════════════════════════════
with tabs[3]:
    st.markdown('<div class="section-title">🏢 Department Expense Analysis</div>', unsafe_allow_html=True)

    dept_grp = (df.groupby(dept_col)[amt_col].agg(["sum","mean","count"])
                .reset_index().sort_values("sum", ascending=False))
    dept_grp.columns = ["Department","Total","Average","Count"]
    dept_grp["% Share"] = (dept_grp["Total"]/dept_grp["Total"].sum()*100).round(2)

    c1,c2,c3 = st.columns(3)
    c1.markdown(kpi("🥇","Top Department", dept_grp.iloc[0]["Department"],
                    fmt_inr(dept_grp.iloc[0]["Total"])), unsafe_allow_html=True)
    c2.markdown(kpi("📊","Avg Dept Spend", fmt_inr(dept_grp["Average"].mean()),
                    "Per transaction"), unsafe_allow_html=True)
    c3.markdown(kpi("🏢","Active Depts", fmt_num(len(dept_grp)),
                    f"In selected period"), unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(dept_grp, x="Department", y="Total",
                     color="Total", color_continuous_scale=GREENS,
                     text="% Share", title="Total Spend by Department")
        fig.update_traces(texttemplate="%{text}%", textposition="outside")
        fig.update_xaxes(tickangle=45)
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(plotly_defaults(fig), use_container_width=True)

    with c2:
        fig2 = px.pie(dept_grp, names="Department", values="Total",
                      color_discrete_sequence=QUAL,
                      title="Department Share %", hole=0.4)
        fig2.update_traces(textinfo="percent+label")
        st.plotly_chart(plotly_defaults(fig2), use_container_width=True)

    # Monthly dept heatmap
    st.markdown('<div class="section-title">📅 Department × Month Heatmap</div>', unsafe_allow_html=True)
    dept_mon = (df.groupby([dept_col,"_month"])[amt_col].sum()
                .reset_index().pivot(index=dept_col, columns="_month", values=amt_col).fillna(0))
    fig3 = px.imshow(dept_mon, color_continuous_scale=GREENS, aspect="auto",
                     title="Dept Monthly Spend Heatmap")
    fig3.update_xaxes(tickangle=45)
    st.plotly_chart(plotly_defaults(fig3, 450), use_container_width=True)

    # Stacked bar: dept × personal/business
    st.markdown('<div class="section-title">🔀 Personal vs Business by Department</div>', unsafe_allow_html=True)
    dept_pb = (df.groupby([dept_col,"is_personal"])[amt_col].sum()
               .reset_index())
    dept_pb["is_personal"] = dept_pb["is_personal"].map({True:"Personal",False:"Business"})
    fig4 = px.bar(dept_pb, x=dept_col, y=amt_col, color="is_personal",
                  color_discrete_map={"Business":GREEN,"Personal":"#dc3545"},
                  title="Business vs Personal Spend by Department", barmode="stack")
    fig4.update_xaxes(tickangle=45)
    st.plotly_chart(plotly_defaults(fig4, 380), use_container_width=True)

# ═══════════════════════════════════════════════════════════════
# TAB 5 — EMPLOYEE ANALYSIS
# ═══════════════════════════════════════════════════════════════
with tabs[4]:
    st.markdown('<div class="section-title">👥 Employee Expense Analysis</div>', unsafe_allow_html=True)

    emp_grp = (df.groupby(emp_col)[amt_col].agg(["sum","mean","count"])
               .reset_index().sort_values("sum", ascending=False))
    emp_grp.columns = ["Employee","Total","Average","Count"]

    c1, c2 = st.columns(2)
    with c1:
        top20 = emp_grp.head(20)
        fig = px.bar(top20, x="Total", y="Employee", orientation="h",
                     color="Total", color_continuous_scale=GREENS,
                     title="Top 20 Employees by Total Spend")
        fig.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(plotly_defaults(fig, 520), use_container_width=True)

    with c2:
        fig2 = px.box(df, y=amt_col, color=dept_col,
                      color_discrete_sequence=QUAL,
                      title="Expense Distribution by Department (Boxplot)")
        fig2.update_yaxes(title="Amount (INR)")
        st.plotly_chart(plotly_defaults(fig2, 520), use_container_width=True)

    # Histogram
    st.markdown('<div class="section-title">📊 Expense Value Distribution</div>', unsafe_allow_html=True)
    df_pos = df[df[amt_col]>0]
    fig3 = px.histogram(df_pos, x=amt_col, nbins=60, color_discrete_sequence=[GREEN],
                        title="Expense Amount Distribution",
                        log_y=True)
    fig3.update_xaxes(title="Amount (INR)")
    fig3.update_yaxes(title="Count (log scale)")
    st.plotly_chart(plotly_defaults(fig3, 340), use_container_width=True)

    # Scatter: count vs total spend per employee
    st.markdown('<div class="section-title">🔵 Employee Spend Frequency vs Total</div>', unsafe_allow_html=True)
    fig4 = px.scatter(emp_grp, x="Count", y="Total", hover_name="Employee",
                      size="Total", color="Total",
                      color_continuous_scale=GREENS,
                      title="Employee: Frequency vs Total Spend")
    fig4.update_layout(coloraxis_showscale=False)
    st.plotly_chart(plotly_defaults(fig4, 400), use_container_width=True)

    # Leaderboard table
    st.markdown('<div class="section-title">🏆 Employee Leaderboard</div>', unsafe_allow_html=True)
    lb = emp_grp.head(15).copy()
    lb["Total"] = lb["Total"].apply(fmt_inr)
    lb["Average"] = lb["Average"].apply(fmt_inr)
    lb.insert(0, "Rank", range(1, len(lb)+1))
    st.dataframe(lb, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════
# TAB 6 — TIME SERIES
# ═══════════════════════════════════════════════════════════════
with tabs[5]:
    st.markdown('<div class="section-title">📈 Time Series & Trend Analysis</div>', unsafe_allow_html=True)

    # Monthly trend
    mon = df.groupby("_month")[amt_col].agg(["sum","count","mean"]).reset_index().sort_values("_month")
    mon.columns = ["Month","Total","Count","Average"]

    fig = px.line(mon, x="Month", y="Total", markers=True,
                  color_discrete_sequence=[GREEN],
                  title="Monthly Total Expenses (INR)")
    fig.add_scatter(x=mon["Month"], y=mon["Average"], name="Avg/txn",
                    line=dict(color="#007bff", dash="dash"), yaxis="y2")
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", title="Avg per txn (INR)"),
                      xaxis=dict(tickangle=45))
    st.plotly_chart(plotly_defaults(fig, 380), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        # Quarterly
        q = df.groupby("_quarter")[amt_col].sum().reset_index().sort_values("_quarter")
        fig2 = px.bar(q, x="_quarter", y=amt_col, color=amt_col,
                      color_continuous_scale=GREENS, title="Quarterly Spend")
        fig2.update_layout(coloraxis_showscale=False)
        fig2.update_xaxes(tickangle=45)
        st.plotly_chart(plotly_defaults(fig2), use_container_width=True)

    with c2:
        # Day-of-week
        dow_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        dow = df.groupby("_dow")[amt_col].mean().reset_index()
        dow["_dow"] = pd.Categorical(dow["_dow"], categories=dow_order, ordered=True)
        dow = dow.sort_values("_dow")
        fig3 = px.bar(dow, x="_dow", y=amt_col, color=amt_col,
                      color_continuous_scale=GREENS, title="Avg Spend by Day of Week")
        fig3.update_layout(coloraxis_showscale=False)
        st.plotly_chart(plotly_defaults(fig3), use_container_width=True)

    # Year-over-year
    st.markdown('<div class="section-title">📅 Year-over-Year Comparison</div>', unsafe_allow_html=True)
    yoy = df.groupby(["_year","_monthnum"])[amt_col].sum().reset_index()
    fig4 = px.line(yoy, x="_monthnum", y=amt_col, color="_year",
                   color_discrete_sequence=QUAL, markers=True,
                   title="Year-over-Year Monthly Spend",
                   labels={"_monthnum":"Month","_year":"Year"})
    fig4.update_xaxes(tickvals=list(range(1,13)),
                      ticktext=["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"])
    st.plotly_chart(plotly_defaults(fig4, 370), use_container_width=True)

    # Weekly heatmap
    st.markdown('<div class="section-title">📆 Week × Month Spend Heatmap</div>', unsafe_allow_html=True)
    wk_mon = (df.groupby(["_week","_month"])[amt_col].sum()
              .reset_index().pivot(index="_week", columns="_month", values=amt_col).fillna(0))
    if not wk_mon.empty:
        fig5 = px.imshow(wk_mon, color_continuous_scale=GREENS, aspect="auto",
                         title="Weekly Spend Calendar Heatmap")
        fig5.update_xaxes(tickangle=45)
        st.plotly_chart(plotly_defaults(fig5, 420), use_container_width=True)

# ═══════════════════════════════════════════════════════════════
# TAB 7 — VENDOR ANALYSIS
# ═══════════════════════════════════════════════════════════════
with tabs[6]:
    st.markdown('<div class="section-title">🏪 Vendor Spending Analysis</div>', unsafe_allow_html=True)

    v_grp = (df.groupby(vendor_col)[amt_col].agg(["sum","count","mean"])
             .reset_index().sort_values("sum", ascending=False))
    v_grp.columns = ["Vendor","Total","Transactions","Avg Transaction"]
    v_grp["% Share"] = (v_grp["Total"]/v_grp["Total"].sum()*100).round(2)

    top3 = v_grp.head(3)
    c1,c2,c3 = st.columns(3)
    for i, col in enumerate([c1,c2,c3]):
        row = top3.iloc[i]
        col.markdown(kpi(f"{'🥇🥈🥉'[i]}",f"#{i+1} Vendor", row["Vendor"],
                        fmt_inr(row["Total"])), unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(v_grp.head(15), x="Total", y="Vendor", orientation="h",
                     color="Total", color_continuous_scale=GREENS,
                     title="Top 15 Vendors by Total Spend")
        fig.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(plotly_defaults(fig, 480), use_container_width=True)

    with c2:
        fig2 = px.treemap(v_grp.head(20), path=["Vendor"], values="Total",
                          color="Total", color_continuous_scale=GREENS,
                          title="Top 20 Vendors Treemap")
        st.plotly_chart(plotly_defaults(fig2, 480), use_container_width=True)

    # Vendor match quality
    st.markdown('<div class="section-title">🔍 Vendor Matching Quality</div>', unsafe_allow_html=True)
    match_grp = df.groupby("vendor_match_type")[amt_col].agg(["sum","count"]).reset_index()
    match_grp.columns = ["Match Type","Amount","Count"]
    c1, c2 = st.columns(2)
    with c1:
        fig3 = px.pie(match_grp, names="Match Type", values="Count",
                      color_discrete_sequence=QUAL,
                      title="Transactions by Match Type", hole=0.4)
        st.plotly_chart(plotly_defaults(fig3), use_container_width=True)
    with c2:
        fig4 = px.bar(match_grp, x="Match Type", y="Amount",
                      color="Match Type", color_discrete_sequence=QUAL,
                      title="Spend by Match Type")
        st.plotly_chart(plotly_defaults(fig4), use_container_width=True)

    # Top vendor table
    st.markdown('<div class="section-title">📋 Vendor Summary Table</div>', unsafe_allow_html=True)
    vtable = v_grp.head(20).copy()
    vtable["Total"] = vtable["Total"].apply(fmt_inr)
    vtable["Avg Transaction"] = vtable["Avg Transaction"].apply(fmt_inr)
    st.dataframe(vtable, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════
# TAB 8 — ANOMALY DETECTION
# ═══════════════════════════════════════════════════════════════
with tabs[7]:
    st.markdown('<div class="section-title">🚨 Anomaly & Fraud Detection</div>', unsafe_allow_html=True)

    flagged_col = COLS.get("flagged","is_flagged")
    flagged_df = df[df[flagged_col]==True]
    n_flag = len(flagged_df)

    c1,c2,c3,c4 = st.columns(4)
    c1.markdown(kpi("🚩","Flagged Records", fmt_num(n_flag), pct(n_flag,len(df)),"red"), unsafe_allow_html=True)
    c2.markdown(kpi("💸","Flagged Amount",  fmt_inr(flagged_df[amt_col].sum()), "At risk","red"), unsafe_allow_html=True)
    c3.markdown(kpi("👤","Personal Expenses", fmt_num((df["is_personal"]==True).sum()), "Requires review","amber"), unsafe_allow_html=True)
    c4.markdown(kpi("🔍","No Receipt",
                    fmt_num((df["receipt_attached"]==False).sum()),
                    pct((df["receipt_attached"]==False).sum(), len(df)),"amber"), unsafe_allow_html=True)

    # IQR-based outlier detection
    Q1, Q3 = df[amt_col].quantile(0.25), df[amt_col].quantile(0.75)
    IQR = Q3 - Q1
    outliers = df[(df[amt_col] > Q3 + 3*IQR) | (df[amt_col] < Q1 - 1.5*IQR)]

    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(df, y=amt_col, points="outliers",
                     color_discrete_sequence=[GREEN],
                     title=f"Expense Distribution & Outliers (IQR Method)")
        fig.update_yaxes(title="Amount (INR)")
        st.plotly_chart(plotly_defaults(fig), use_container_width=True)

    with c2:
        # Flag reasons
        if "flag_reason" in df.columns:
            fr = df[df["flag_reason"].notna()]["flag_reason"].value_counts().head(10).reset_index()
            fr.columns = ["Flag Reason","Count"]
            fig2 = px.bar(fr, x="Count", y="Flag Reason", orientation="h",
                          color="Count", color_continuous_scale=px.colors.sequential.Reds,
                          title="Top Flag Reasons")
            fig2.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
            st.plotly_chart(plotly_defaults(fig2), use_container_width=True)

    # Scatter: amount vs personal_risk_score
    st.markdown('<div class="section-title">⚠️ Amount vs Personal Risk Score</div>', unsafe_allow_html=True)
    fig3 = px.scatter(df.sample(min(3000, len(df))), x="personal_risk_score", y=amt_col,
                      color=flagged_col,
                      color_discrete_map={True:"#dc3545",False:GREEN},
                      hover_data=[emp_col, vendor_col],
                      title="Transaction Amount vs Personal Risk Score")
    fig3.update_yaxes(title="Amount (INR)")
    st.plotly_chart(plotly_defaults(fig3, 380), use_container_width=True)

    # Outlier table
    st.markdown('<div class="section-title">🔍 High-Value Outlier Transactions</div>', unsafe_allow_html=True)
    if len(outliers) > 0:
        show_cols = [c for c in ["txn_id", date_col, emp_col, dept_col, vendor_col, amt_col, flagged_col, "flag_reason"] if c in df.columns]
        out_disp = outliers[show_cols].sort_values(amt_col, ascending=False).head(30).copy()
        out_disp[amt_col] = out_disp[amt_col].apply(fmt_inr)
        st.dataframe(out_disp, use_container_width=True, hide_index=True)
    else:
        st.info("No statistical outliers detected in the current filtered dataset.")

    # No-receipt flagged
    st.markdown('<div class="section-title">🧾 High-Value Transactions Without Receipt</div>', unsafe_allow_html=True)
    no_receipt = df[df["receipt_attached"]==False].sort_values(amt_col, ascending=False).head(20)
    if len(no_receipt) > 0:
        nr_cols = [c for c in ["txn_id", date_col, emp_col, dept_col, vendor_col, amt_col] if c in df.columns]
        nr_disp = no_receipt[nr_cols].copy()
        nr_disp[amt_col] = nr_disp[amt_col].apply(fmt_inr)
        st.dataframe(nr_disp, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════
# TAB 9 — DATA QUALITY
# ═══════════════════════════════════════════════════════════════
with tabs[8]:
    st.markdown('<div class="section-title">🔬 Data Quality Analysis</div>', unsafe_allow_html=True)

    null_counts = df_raw.isnull().sum()
    null_pct    = (null_counts / len(df_raw) * 100).round(2)
    dq = pd.DataFrame({"Column":null_counts.index,"Null Count":null_counts.values,"Null %":null_pct.values})
    dq = dq[dq["Null Count"]>0].sort_values("Null %", ascending=False)

    n_dup = df_raw["is_duplicate"].sum()
    total_nulls = null_counts.sum()
    overall_dq = max(0, 100 - null_pct.mean() - (n_dup/len(df_raw)*10))

    c1,c2,c3,c4 = st.columns(4)
    c1.markdown(kpi("🌡️","Data Quality Score", f"{overall_dq:.1f}/100",
                    "Higher is better", "" if overall_dq>=80 else "amber"), unsafe_allow_html=True)
    c2.markdown(kpi("⬛","Total Null Cells", fmt_num(total_nulls),
                    f"Across {df_raw.shape[1]} columns","amber"), unsafe_allow_html=True)
    c3.markdown(kpi("🔁","Duplicate Records", fmt_num(n_dup),
                    pct(n_dup, len(df_raw)),"red" if n_dup>0 else ""), unsafe_allow_html=True)
    c4.markdown(kpi("📋","Total Records", fmt_num(len(df_raw)),
                    f"{df_raw.shape[1]} columns"), unsafe_allow_html=True)

    # DQ Score Gauge
    c1, c2 = st.columns(2)
    with c1:
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=overall_dq,
            title={"text": "Data Quality Score"},
            delta={"reference": 80, "valueformat": ".1f"},
            gauge={
                "axis":{"range":[0,100]},
                "bar":{"color": GREEN},
                "steps":[
                    {"range":[0,60],"color":"#ffcccc"},
                    {"range":[60,80],"color":"#fff3cd"},
                    {"range":[80,100],"color":"#d4edda"},
                ],
                "threshold":{"line":{"color":"#155724","width":3},"thickness":.75,"value":80},
            }
        ))
        fig.update_layout(height=320, margin=dict(l=20,r=20,t=40,b=10),
                          paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        if len(dq) > 0:
            fig2 = px.bar(dq, x="Null %", y="Column", orientation="h",
                          color="Null %", color_continuous_scale=px.colors.sequential.Reds,
                          title="Null % by Column")
            fig2.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
            st.plotly_chart(plotly_defaults(fig2), use_container_width=True)
        else:
            st.success("✅ No null values found in this dataset!")

    # Null heatmap
    if len(dq) > 0:
        st.markdown('<div class="section-title">🗺️ Null Value Heatmap</div>', unsafe_allow_html=True)
        null_cols = dq["Column"].tolist()
        sample = df_raw[null_cols].head(200).isnull().astype(int)
        fig3 = px.imshow(sample.T, color_continuous_scale=["#d4edda","#dc3545"],
                         title="Null Map (sample 200 rows, red=missing)",
                         aspect="auto")
        fig3.update_layout(height=350, margin=dict(l=10,r=10,t=40,b=10),
                           paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig3, use_container_width=True)

    # Column summary table
    st.markdown('<div class="section-title">📋 Full Column Quality Report</div>', unsafe_allow_html=True)
    full_dq = pd.DataFrame({
        "Column": df_raw.columns,
        "Dtype": df_raw.dtypes.astype(str).values,
        "Non-Null": df_raw.count().values,
        "Null Count": df_raw.isnull().sum().values,
        "Null %": (df_raw.isnull().sum()/len(df_raw)*100).round(2).values,
        "Unique": df_raw.nunique().values,
    })
    st.dataframe(full_dq, use_container_width=True, hide_index=True)

# ═══════════════════════════════════════════════════════════════
# TAB 10 — AI INSIGHTS
# ═══════════════════════════════════════════════════════════════
with tabs[9]:
    st.markdown('<div class="section-title">🤖 AI-Generated Business Insights</div>', unsafe_allow_html=True)
    st.caption("Automatically derived observations from your expense dataset")

    # Compute insight data
    top_vendor     = df.groupby(vendor_col)[amt_col].sum().idxmax()
    top_vendor_amt = df.groupby(vendor_col)[amt_col].sum().max()
    top_dept       = df.groupby(dept_col)[amt_col].sum().idxmax()
    top_dept_amt   = df.groupby(dept_col)[amt_col].sum().max()
    top_emp        = df.groupby(emp_col)[amt_col].sum().idxmax() if emp_col in df.columns and df[emp_col].notna().any() else "N/A"
    top_emp_amt    = df.groupby(emp_col)[amt_col].sum().max() if emp_col in df.columns and df[emp_col].notna().any() else 0
    top_month      = df.groupby("_month")[amt_col].sum().idxmax()
    top_month_amt  = df.groupby("_month")[amt_col].sum().max()
    top_quarter    = df.groupby("_quarter")[amt_col].sum().idxmax()
    pct_pers       = df["is_personal"].mean()*100
    pct_flag       = df["is_flagged"].mean()*100
    pct_no_receipt = (df["receipt_attached"]==False).mean()*100
    avg_tx         = df[amt_col].mean()
    n_currencies   = df[cur_col].nunique() if cur_col in df.columns else 1
    dup_pct        = df_raw["is_duplicate"].mean()*100

    # Month-over-month growth
    mon_series = df.groupby("_month")[amt_col].sum().sort_index()
    if len(mon_series) >= 2:
        last_m, prev_m = mon_series.iloc[-1], mon_series.iloc[-2]
        mom_growth = (last_m - prev_m) / prev_m * 100 if prev_m else 0
    else:
        mom_growth = 0

    # Top day of week
    top_dow = df.groupby("_dow")[amt_col].sum().idxmax()

    # Receipt compliance by dept
    receipt_dept = df.groupby(dept_col)["receipt_attached"].mean().sort_values()
    worst_receipt_dept = receipt_dept.index[0]
    worst_receipt_pct  = receipt_dept.iloc[0]*100

    # Vendor concentration
    top5_vendors_pct = df.groupby(vendor_col)[amt_col].sum().nlargest(5).sum() / df[amt_col].sum() * 100

    # Insights list
    insights = [
        ("💰", "Top Spending Vendor",
         f"<b>{top_vendor}</b> is the highest-paid vendor with <b>{fmt_inr(top_vendor_amt)}</b> total spend. Consider negotiating enterprise pricing or bulk contracts."),
        ("🏢", "Costliest Department",
         f"<b>{top_dept}</b> accounts for the highest department spend at <b>{fmt_inr(top_dept_amt)}</b>. A budget review is recommended."),
        ("👤", "Top Spending Employee",
         f"<b>{top_emp}</b> has the highest individual expense total of <b>{fmt_inr(top_emp_amt)}</b>. Consider an expense policy review for high-volume spenders."),
        ("📅", "Peak Spending Month",
         f"<b>{top_month}</b> saw the highest monthly spend at <b>{fmt_inr(top_month_amt)}</b>. Identify seasonality drivers for budget planning."),
        ("📆", "Busiest Quarter",
         f"<b>{top_quarter}</b> was the peak spending quarter. Align budget allocations to anticipate future quarter surges."),
        ("📈", "Month-over-Month Growth",
         f"The latest month shows a <b>{'📈 +' if mom_growth>=0 else '📉 '}{mom_growth:.1f}%</b> change vs the previous month. {'Spending is accelerating.' if mom_growth>10 else 'Spending is relatively stable.' if abs(mom_growth)<10 else 'Spending has decreased — monitor if this reflects genuine savings.'}"),
        ("🧾", "Personal Expense Exposure",
         f"<b>{pct_pers:.1f}%</b> of transactions are classified as personal. Strong controls are needed to prevent misuse of company funds."),
        ("🚩", "Flagged Transaction Rate",
         f"<b>{pct_flag:.1f}%</b> of all transactions are flagged for review. This is {'above normal levels — immediate audit advised.' if pct_flag>20 else 'within an acceptable range, though continuous monitoring is recommended.'}"),
        ("🧾", "Receipt Compliance Gap",
         f"<b>{pct_no_receipt:.1f}%</b> of transactions lack a receipt. Implement mandatory receipt upload to close this compliance gap."),
        ("⚠️", "Worst Receipt Compliance Department",
         f"<b>{worst_receipt_dept}</b> has the lowest receipt attachment rate at <b>{worst_receipt_pct:.1f}%</b>. Target this department for compliance training."),
        ("💱", "Multi-Currency Exposure",
         f"Expenses are recorded in <b>{n_currencies}</b> currencies. Ensure exchange rate risk is hedged and all conversions are at board-approved rates."),
        ("📊", "Average Transaction Size",
         f"The average expense per transaction is <b>{fmt_inr(avg_tx)}</b>. Transactions significantly above this should be pre-approved via a formal PO process."),
        ("🏪", "Vendor Concentration Risk",
         f"Top 5 vendors account for <b>{top5_vendors_pct:.1f}%</b> of total spend. {'Highly concentrated — diversify suppliers to reduce dependency risk.' if top5_vendors_pct>50 else 'Concentration is manageable but worth monitoring.'}"),
        ("📆", "Peak Spending Day",
         f"<b>{top_dow}</b> consistently records the highest average spend. Consider approval-day policies to manage end-of-week expense spikes."),
        ("🔁", "Duplicate Transactions",
         f"<b>{df_raw['is_duplicate'].sum()}</b> duplicate records were detected ({dup_pct:.2f}% of total). Implement automated deduplication at point of entry."),
        ("🔍", "Unknown Vendor Volume",
         f"{(df[vendor_col]=='UNKNOWN').sum()} transactions ({pct((df[vendor_col]=='UNKNOWN').sum(), len(df))}) have unidentified vendors. Strengthen vendor master data management."),
        ("🏗️", "Cost Center Mismatches",
         f"{df_raw['cc_dept_mismatch'].sum()} transactions have a cost center–department mismatch. Clean up GL mapping to ensure accurate financial reporting."),
        ("💡", "Cost Optimisation — Software Subscriptions",
         f"Multiple SaaS vendors (Slack, Notion, Zoom, Adobe, Salesforce) appear in top spend. Consolidate licenses and negotiate volume discounts to reduce software spend by an estimated 15–25%."),
        ("✈️", "Travel Spend Consolidation",
         f"IndiGo and other travel vendors appear frequently. Implement a corporate travel policy with preferred vendors and advance booking requirements to reduce ad-hoc costs."),
        ("📋", "Policy Recommendation",
         f"With {pct_flag:.0f}% flagged transactions and {pct_no_receipt:.0f}% missing receipts, a mandatory pre-approval workflow for expenses above {fmt_inr(df[amt_col].quantile(0.90))} (90th percentile) would improve governance significantly."),
    ]

    for icon, title, text in insights:
        st.markdown(f"""
        <div class="insight-box">
          <div class="insight-icon">{icon}</div>
          <div class="insight-text"><b>{title}:</b> {text}</div>
        </div>""", unsafe_allow_html=True)

    # Download insights report
    st.markdown("---")
    report_lines = ["EXPENSE ANALYTICS — AI INSIGHTS REPORT", "="*60, ""]
    for icon, title, text in insights:
        import re
        clean_text = re.sub(r"<[^>]+>", "", text)
        report_lines.append(f"{icon} {title}")
        report_lines.append(clean_text)
        report_lines.append("")
    report_text = "\n".join(report_lines)
    st.download_button("📥 Download Insights Report (.txt)", report_text,
                       file_name="expense_insights_report.txt", mime="text/plain",
                       use_container_width=True)

# ═══════════════════════════════════════════════════════════════
# TAB 11 — ADVANCED INSIGHTS ENGINE
# ═══════════════════════════════════════════════════════════════
with tabs[10]:
    from scipy import stats as scipy_stats
    from sklearn.preprocessing import StandardScaler
    from sklearn.cluster import KMeans

    # ── Shared pre-computations ──────────────────────────────────
    dfa = df[df[amt_col] > 0].copy()   # positive amounts only
    dfa["_dom"]     = dfa[date_col].dt.day
    dfa["_dow"]     = dfa[date_col].dt.day_name()
    dfa["_month"]   = dfa[date_col].dt.to_period("M").astype(str)
    dfa["_quarter"] = dfa[date_col].dt.to_period("Q").astype(str)
    dfa["_year"]    = dfa[date_col].dt.year
    dfa["_monthnum"]= dfa[date_col].dt.month
    dfa["_week"]    = dfa[date_col].dt.isocalendar().week.astype("Int64").astype("float64")

    TOTAL = dfa[amt_col].sum()

    # ── Sub-tabs ─────────────────────────────────────────────────
    adv = st.tabs([
        "🏆 Top 10 Findings",
        "👥 Spending Behaviour",
        "🎯 Concentration & Pareto",
        "📅 Seasonality & Trends",
        "🔎 Outlier Detection",
        "⚡ Efficiency Analysis",
        "🔗 Correlation Analysis",
        "⚠️ Risk Analysis",
        "🧩 Cluster Analysis",
        "🔮 Predictive Insights",
        "📜 Full Insight Report",
    ])

    # ════════════════════════════════════════════
    # Helper: ranked insight accumulator
    # ════════════════════════════════════════════
    ALL_INSIGHTS = []   # list of dicts: {rank, icon, title, text, impact, financial, risk, stat_sig}

    def add_insight(title, text, icon="💡", impact=3, financial=3, risk=2, stat_sig=3):
        ALL_INSIGHTS.append(dict(title=title, text=text, icon=icon,
                                 impact=impact, financial=financial,
                                 risk=risk, stat_sig=stat_sig))

    def render_insight(d, n=None):
        badge = f"<span style='background:#28a745;color:white;border-radius:4px;padding:1px 7px;font-size:.7rem;font-weight:700;margin-right:6px;'>#{n}</span>" if n else ""
        imp   = "🔴" * d["impact"]   + "⚪" * (5 - d["impact"])
        fin   = "💰" * d["financial"] + "⚪" * (5 - d["financial"])
        risk  = "⚠️" * d["risk"]     + "⚪" * (5 - d["risk"])
        return f"""
        <div class="insight-box" style="border-left:4px solid {'#dc3545' if d['risk']>=4 else '#ffc107' if d['risk']>=3 else '#28a745'};">
          <div class="insight-icon">{d['icon']}</div>
          <div class="insight-text">
            {badge}<b>{d['title']}</b><br>
            {d['text']}<br>
            <span style="font-size:.7rem;color:#6c757d;">
              Business Impact: {imp} &nbsp;|&nbsp;
              Financial Impact: {fin} &nbsp;|&nbsp;
              Risk: {risk}
            </span>
          </div>
        </div>"""

    # ════════════════════════════════════════════════════════════
    # COMPUTE ALL METRICS (shared across sub-tabs)
    # ════════════════════════════════════════════════════════════

    # ── Employee aggregates ──────────────────────────────────────
    emp_stats = dfa.groupby(emp_col).agg(
        total   =(amt_col, "sum"),
        count   =(amt_col, "count"),
        avg     =(amt_col, "mean"),
        std     =(amt_col, "std"),
        median  =(amt_col, "median"),
        pers_pct=("is_personal", "mean"),
        flag_pct=("is_flagged",  "mean"),
    ).fillna(0)

    # ── Dept averages & per-employee ratio ───────────────────────
    dept_avg_map = dfa.groupby(dept_col)[amt_col].mean()
    emp_dept_df  = dfa.groupby([emp_col, dept_col])[amt_col].mean().reset_index()
    emp_dept_df["dept_avg"] = emp_dept_df[dept_col].map(dept_avg_map)
    emp_dept_df["ratio"]    = emp_dept_df[amt_col] / emp_dept_df["dept_avg"]

    # ── Dept variance ────────────────────────────────────────────
    dept_var = dfa.groupby(dept_col)[amt_col].std().sort_values(ascending=False)
    dept_cv  = (dfa.groupby(dept_col)[amt_col].std() /
                dfa.groupby(dept_col)[amt_col].mean()).sort_values(ascending=False)

    # ── MoM per employee ─────────────────────────────────────────
    emp_mon_pivot = dfa.groupby([emp_col, "_month"])[amt_col].sum().unstack(fill_value=0)
    mon_cols = sorted(emp_mon_pivot.columns)
    if len(mon_cols) >= 2:
        last_m, prev_m = mon_cols[-1], mon_cols[-2]
        mom_chg = ((emp_mon_pivot[last_m] - emp_mon_pivot[prev_m])
                   / emp_mon_pivot[prev_m].replace(0, np.nan) * 100).dropna()
        top_riser   = mom_chg.idxmax()
        top_riser_v = mom_chg.max()
        top_dropper = mom_chg.idxmin()
        top_dropper_v = mom_chg.min()
    else:
        top_riser = top_dropper = "N/A"
        top_riser_v = top_dropper_v = 0
        mom_chg = pd.Series(dtype=float)

    # ── Pareto / Concentration ───────────────────────────────────
    emp_total_sorted = emp_stats["total"].sort_values(ascending=False)
    n_emp_total = len(emp_total_sorted)
    top10pct_n   = max(1, int(n_emp_total * 0.10))
    top10pct_amt = emp_total_sorted.head(top10pct_n).sum() / TOTAL * 100

    # 80/20 rule on transactions
    txn_sorted    = dfa[amt_col].sort_values(ascending=False)
    cum_pct       = txn_sorted.cumsum() / TOTAL
    pct_txns_for80 = (cum_pct <= 0.80).mean() * 100

    vendor_total = dfa.groupby(vendor_col)[amt_col].sum().sort_values(ascending=False)
    top3v_pct  = vendor_total.head(3).sum()  / TOTAL * 100
    top10v_pct = vendor_total.head(10).sum() / TOTAL * 100

    # ── Seasonality ──────────────────────────────────────────────
    mon_series = dfa.groupby("_month")[amt_col].sum().sort_index()
    m_mean, m_std = mon_series.mean(), mon_series.std()
    spike_months  = mon_series[mon_series > m_mean + 1.5 * m_std]
    low_months    = mon_series[mon_series < m_mean - 1.5 * m_std]
    eom_pct = dfa[dfa["_dom"] >= 25][amt_col].sum() / TOTAL * 100
    bom_pct = dfa[dfa["_dom"] <= 5][amt_col].sum()  / TOTAL * 100
    dow_avg = dfa.groupby("_dow")[amt_col].mean()
    peak_dow = dow_avg.idxmax()

    # QoQ growth
    qtr = dfa.groupby("_quarter")[amt_col].sum().sort_index()
    qoq = qtr.pct_change() * 100

    # ── Outliers ─────────────────────────────────────────────────
    Q1, Q3  = dfa[amt_col].quantile(0.25), dfa[amt_col].quantile(0.75)
    IQR_val = Q3 - Q1
    dfa["z_score"] = np.abs(scipy_stats.zscore(dfa[amt_col]))
    iqr_out = dfa[(dfa[amt_col] > Q3 + 3 * IQR_val) | (dfa[amt_col] < Q1 - 1.5 * IQR_val)]
    z_out = dfa[dfa["z_score"] > 3]

    # Rounded amounts (suspicious)
    dfa["is_round_1k"]  = (dfa[amt_col] % 1000  == 0)
    dfa["is_round_5k"]  = (dfa[amt_col] % 5000  == 0)
    dfa["is_round_10k"] = (dfa[amt_col] % 10000 == 0)
    round10k_pct = dfa["is_round_10k"].mean() * 100

    # ── Efficiency ───────────────────────────────────────────────
    dept_avg_txn   = dfa.groupby(dept_col)[amt_col].mean().sort_values(ascending=False)
    dept_txn_count = dfa.groupby(dept_col)[amt_col].count().sort_values(ascending=False)
    many_small = emp_stats[emp_stats["avg"] < emp_stats["avg"].quantile(0.25)].sort_values("count", ascending=False).head(5)
    few_large  = emp_stats[emp_stats["avg"] > emp_stats["avg"].quantile(0.75)].sort_values("avg", ascending=False).head(5)

    # ── Vendor growth YoY ────────────────────────────────────────
    v2024 = dfa[dfa["_year"]==2024].groupby(vendor_col)[amt_col].sum()
    v2025 = dfa[dfa["_year"]==2025].groupby(vendor_col)[amt_col].sum()
    v_common = v2024.index.intersection(v2025.index)
    v_growth_yoy = ((v2025[v_common] - v2024[v_common]) / v2024[v_common] * 100).sort_values(ascending=False)

    # ── Forecast (simple linear trend) ───────────────────────────
    mon_df = mon_series.reset_index()
    mon_df.columns = ["month","amount"]
    mon_df["t"] = np.arange(len(mon_df))
    slope, intercept, r, p, se = scipy_stats.linregress(mon_df["t"], mon_df["amount"])
    next_t  = mon_df["t"].max() + 1
    next2_t = mon_df["t"].max() + 2
    forecast_next  = intercept + slope * next_t
    forecast_next2 = intercept + slope * next2_t

    # ── Cluster employees ────────────────────────────────────────
    cluster_features = emp_stats[["total","avg","count","pers_pct","flag_pct"]].copy()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(cluster_features)
    km = KMeans(n_clusters=4, random_state=42, n_init=10)
    emp_stats["cluster"] = km.fit_predict(X_scaled)
    cluster_means = emp_stats.groupby("cluster")[["total","avg","flag_pct","pers_pct"]].mean()
    cluster_means_sorted = cluster_means.sort_values("avg")
    label_map = {}
    labels = ["💚 Cost Conscious", "🟡 Average Spender", "🟠 Heavy Spender", "🔴 High Risk / VIP"]
    for i, idx in enumerate(cluster_means_sorted.index):
        label_map[idx] = labels[i]
    emp_stats["cluster_label"] = emp_stats["cluster"].map(label_map)

    # ═════════════════════════════════════════
    # GENERATE ALL INSIGHTS
    # ═════════════════════════════════════════

    # — Concentration —
    add_insight(
        "Spending Concentration: Top 10% of Employees",
        f"The top {top10pct_n} employee(s) ({10:.0f}% of workforce) account for "
        f"<b>{top10pct_amt:.1f}%</b> of total spend. "
        f"{'This concentration is extreme — implement spend caps.' if top10pct_amt > 40 else 'Moderate concentration; monitor for trend changes.'}",
        "🎯", impact=5, financial=5, risk=4, stat_sig=5)

    add_insight(
        "80/20 Pareto Rule — Transaction Analysis",
        f"<b>{pct_txns_for80:.1f}%</b> of transactions (by volume) drive 80% of total spend. "
        "Focusing expense controls on this minority cohort will yield maximum policy ROI.",
        "📊", impact=5, financial=5, risk=3, stat_sig=5)

    add_insight(
        "Vendor Concentration Risk",
        f"Top 3 vendors account for <b>{top3v_pct:.1f}%</b> of spend; "
        f"top 10 account for <b>{top10v_pct:.1f}%</b>. "
        f"{'Healthy diversification — low single-vendor dependency.' if top3v_pct < 20 else 'Moderate concentration. Negotiate volume contracts and dual-source critical services.'}",
        "🏪", impact=4, financial=4, risk=3 if top3v_pct < 30 else 5, stat_sig=4)

    # — Behaviour —
    top_ratio_row = emp_dept_df.loc[emp_dept_df["ratio"].idxmax()]
    add_insight(
        "Employee Spending Most Above Department Average",
        f"<b>{top_ratio_row[emp_col]}</b> ({top_ratio_row[dept_col]}) spends "
        f"<b>{top_ratio_row['ratio']:.1f}×</b> the department average per transaction. "
        "Flag for immediate expense review.",
        "👤", impact=4, financial=4, risk=5, stat_sig=4)

    add_insight(
        "Fastest Month-over-Month Spending Surge",
        f"<b>{top_riser}</b> showed a <b>+{top_riser_v:,.0f}%</b> spend increase "
        f"({prev_m} → {last_m}). Verify legitimacy of new large transactions.",
        "📈", impact=4, financial=4, risk=5, stat_sig=3)

    add_insight(
        "Sudden Spending Drop — Possible Data Gap",
        f"<b>{top_dropper}</b> had a <b>{top_dropper_v:,.0f}%</b> change in spend "
        f"({prev_m} → {last_m}). Could indicate unreported expenses or data latency.",
        "📉", impact=3, financial=3, risk=3, stat_sig=3)

    add_insight(
        "High Spending Variance Departments",
        f"<b>{dept_var.index[0]}</b> has the highest intra-department spend variance "
        f"(σ = {fmt_inr(dept_var.iloc[0])}). High variance often signals poor expense standardisation.",
        "📐", impact=4, financial=3, risk=3, stat_sig=4)

    add_insight(
        "Most Cost-Efficient Department",
        f"<b>{dept_cv.index[-1]}</b> has the lowest coefficient of variation "
        f"({dept_cv.iloc[-1]:.2f}), meaning consistent and predictable spending — a model for other departments.",
        "✅", impact=3, financial=3, risk=1, stat_sig=4)

    # — Seasonality —
    if len(spike_months):
        sm_list = ", ".join(spike_months.index.tolist())
        add_insight(
            "Abnormal Spending Spike Months Detected",
            f"Months <b>{sm_list}</b> show spend >1.5σ above the monthly mean. "
            "Investigate budget releases, events, or policy exploits in these periods.",
            "🌋", impact=5, financial=5, risk=4, stat_sig=5)

    add_insight(
        "End-of-Month Expense Surge",
        f"<b>{eom_pct:.1f}%</b> of all spend is submitted in the final week of each month (day ≥ 25). "
        "This classic 'use it or lose it' pattern suggests budget-flushing behavior.",
        "📅", impact=4, financial=4, risk=4, stat_sig=4)

    add_insight(
        "Beginning-of-Month Spending Behavior",
        f"<b>{bom_pct:.1f}%</b> of spend occurs in the first 5 days. "
        f"{'Low — suggests no front-loading pattern.' if bom_pct < 15 else 'Notable — investigate recurring large purchases at month start.'}",
        "📆", impact=3, financial=3, risk=2, stat_sig=3)

    add_insight(
        "Peak Spending Day of Week",
        f"<b>{peak_dow}</b> has the highest average transaction value. "
        "Consider requiring manager pre-approval for transactions submitted on this day above a threshold.",
        "📆", impact=2, financial=2, risk=2, stat_sig=3)

    # — Outliers —
    add_insight(
        "IQR Statistical Outliers",
        f"<b>{len(iqr_out):,}</b> transactions ({len(iqr_out)/len(dfa)*100:.1f}%) fall outside "
        f"3× IQR bounds. These represent the highest-priority audit targets.",
        "🔎", impact=5, financial=5, risk=5, stat_sig=5)

    add_insight(
        "Z-Score Outliers (|Z| > 3)",
        f"<b>{len(z_out):,}</b> transactions have a Z-score above 3 — statistically extreme values "
        f"representing <b>{z_out[amt_col].sum()/TOTAL*100:.1f}%</b> of total spend.",
        "📐", impact=5, financial=5, risk=5, stat_sig=5)

    add_insight(
        "Suspiciously Rounded Transactions",
        f"<b>{dfa['is_round_10k'].sum():,}</b> transactions ({round10k_pct:.1f}%) are exact multiples of ₹10,000 — "
        "a common indicator of estimated or fabricated amounts. Cross-check receipts.",
        "🔴", impact=4, financial=4, risk=5, stat_sig=4)

    # — Risk —
    high_pers = emp_stats["pers_pct"].sort_values(ascending=False)
    add_insight(
        "Reimbursement Abuse Risk — High Personal Expense %",
        f"<b>{high_pers.index[0]}</b> has <b>{high_pers.iloc[0]*100:.1f}%</b> personal expenses — "
        "highest among all employees. Conduct a detailed reimbursement audit.",
        "🚨", impact=5, financial=4, risk=5, stat_sig=4)

    high_flag = emp_stats["flag_pct"].sort_values(ascending=False)
    add_insight(
        "Highest Flagged Transaction Rate — Employee",
        f"<b>{high_flag.index[0]}</b> has <b>{high_flag.iloc[0]*100:.1f}%</b> of their transactions flagged — "
        "significantly above the company average. Immediate manager review recommended.",
        "🚩", impact=5, financial=4, risk=5, stat_sig=4)

    add_insight(
        "Vendor Dependency Risk — Single-Source Services",
        f"If top vendor <b>{vendor_total.index[0]}</b> ({fmt_inr(vendor_total.iloc[0])}) becomes "
        "unavailable, operations could be disrupted. Identify backup vendors for business-critical services.",
        "⚠️", impact=4, financial=4, risk=4, stat_sig=3)

    # — Growth —
    if len(v_growth_yoy):
        add_insight(
            "Fastest Growing Vendor 2024→2025",
            f"<b>{v_growth_yoy.index[0]}</b> grew spend by <b>{v_growth_yoy.iloc[0]:,.0f}%</b> year-over-year. "
            "Validate whether this aligns with approved contracts.",
            "📈", impact=4, financial=4, risk=3, stat_sig=3)

        add_insight(
            "Fastest Declining Vendor 2024→2025",
            f"<b>{v_growth_yoy.index[-1]}</b> saw a <b>{v_growth_yoy.iloc[-1]:.0f}%</b> decline in spend. "
            "Confirm this is intentional (contract termination, consolidation) not accidental data loss.",
            "📉", impact=3, financial=3, risk=2, stat_sig=3)

    # — Efficiency —
    add_insight(
        "Highest Average Transaction Value — Department",
        f"<b>{dept_avg_txn.index[0]}</b> has the highest average transaction size "
        f"({fmt_inr(dept_avg_txn.iloc[0])}). Large average transactions require stronger pre-approval workflows.",
        "💼", impact=3, financial=4, risk=3, stat_sig=4)

    add_insight(
        "Employees Generating Many Small Expenses",
        f"<b>{many_small.index[0] if len(many_small) else 'N/A'}</b> submits the most low-value transactions "
        "(below 25th percentile avg). Consider expense consolidation policies to reduce admin overhead.",
        "🧾", impact=2, financial=2, risk=2, stat_sig=3)

    add_insight(
        "Employees Generating Few But Very Large Expenses",
        f"<b>{few_large.index[0] if len(few_large) else 'N/A'}</b> has the highest average per-transaction value. "
        "These high-value, low-frequency spenders need dedicated approval chains.",
        "💎", impact=3, financial=5, stat_sig=4, risk=3)

    # — Predictive —
    trend_dir = "upward 📈" if slope > 0 else "downward 📉"
    add_insight(
        "Spending Trend Forecast — Next Month",
        f"Linear regression (R={r:.2f}) projects next month spend at "
        f"<b>{fmt_inr(max(0, forecast_next))}</b>. Overall trend is <b>{trend_dir}</b>.",
        "🔮", impact=4, financial=5, risk=3, stat_sig=4 if abs(r) > 0.5 else 2)

    add_insight(
        "Receipt Compliance — Company-Wide Gap",
        f"<b>{(dfa['receipt_attached']==False).mean()*100:.1f}%</b> of transactions lack a receipt attachment. "
        "Without receipts, expense validation is impossible — implement hard enforcement at submission.",
        "🧾", impact=4, financial=3, risk=4, stat_sig=5)

    add_insight(
        "Cost Centre–Department Mismatch Risk",
        f"<b>{df_raw['cc_dept_mismatch'].sum():,}</b> transactions have a cost centre mismatched to their department. "
        "This distorts P&L attribution and could mask budget overruns.",
        "📋", impact=4, financial=4, risk=3, stat_sig=5)

    # — Cluster —
    cluster_sizes = emp_stats["cluster_label"].value_counts()
    add_insight(
        "Employee Spending Clusters Identified",
        f"K-Means clustering (k=4) reveals: "
        + ", ".join([f"<b>{k}</b>: {v} employees" for k,v in cluster_sizes.items()]) + ". "
        "Target 'High Risk / VIP' cluster for immediate policy review.",
        "🧩", impact=4, financial=4, risk=4, stat_sig=3)

    # Sort all insights by composite score
    for ins in ALL_INSIGHTS:
        ins["score"] = ins["impact"] * 2 + ins["financial"] * 1.5 + ins["risk"] * 1.5 + ins["stat_sig"]
    ALL_INSIGHTS.sort(key=lambda x: x["score"], reverse=True)

    # ════════════════════════════════════════════
    # SUB-TAB 1 — TOP 10 FINDINGS
    # ════════════════════════════════════════════
    with adv[0]:
        st.markdown('<div class="section-title">🏆 Top 10 Most Important Findings</div>', unsafe_allow_html=True)
        st.caption("Ranked by combined Business Impact × Financial Impact × Risk × Statistical Significance")
        for i, ins in enumerate(ALL_INSIGHTS[:10], 1):
            st.markdown(render_insight(ins, n=i), unsafe_allow_html=True)

    # ════════════════════════════════════════════
    # SUB-TAB 2 — SPENDING BEHAVIOUR
    # ════════════════════════════════════════════
    with adv[1]:
        st.markdown('<div class="section-title">👥 Employee Spending Behaviour</div>', unsafe_allow_html=True)

        # Above-dept-average employees
        above_avg = emp_dept_df[emp_dept_df["ratio"] > 1.5].sort_values("ratio", ascending=False).head(15)
        fig = px.bar(above_avg, x="ratio", y=emp_col, orientation="h",
                     color="ratio", color_continuous_scale=px.colors.sequential.Reds,
                     title="Employees Spending >1.5× Their Department Average",
                     labels={"ratio": "Ratio to Dept Avg", emp_col: "Employee"})
        fig.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(plotly_defaults(fig, 420), use_container_width=True)

        # MoM employee changes
        c1, c2 = st.columns(2)
        with c1:
            if len(mom_chg):
                top_risers = mom_chg.nlargest(10).reset_index()
                top_risers.columns = ["Employee", "MoM Change %"]
                fig2 = px.bar(top_risers, x="MoM Change %", y="Employee", orientation="h",
                              color="MoM Change %", color_continuous_scale=GREENS,
                              title=f"Top 10 MoM Spend Risers ({prev_m}→{last_m})")
                fig2.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
                st.plotly_chart(plotly_defaults(fig2), use_container_width=True)
        with c2:
            if len(mom_chg):
                top_drops = mom_chg.nsmallest(10).reset_index()
                top_drops.columns = ["Employee", "MoM Change %"]
                fig3 = px.bar(top_drops, x="MoM Change %", y="Employee", orientation="h",
                              color="MoM Change %", color_continuous_scale=px.colors.sequential.Reds,
                              title=f"Top 10 MoM Spend Drops ({prev_m}→{last_m})")
                fig3.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
                st.plotly_chart(plotly_defaults(fig3), use_container_width=True)

        # Dept variance chart
        st.markdown('<div class="section-title">📐 Department Spending Variance (Coefficient of Variation)</div>', unsafe_allow_html=True)
        dept_cv_df = dept_cv.reset_index()
        dept_cv_df.columns = ["Department","CV"]
        fig4 = px.bar(dept_cv_df, x="Department", y="CV",
                      color="CV", color_continuous_scale=px.colors.sequential.Oranges,
                      title="Coefficient of Variation by Department (higher = more erratic)")
        fig4.update_xaxes(tickangle=45)
        fig4.update_layout(coloraxis_showscale=False)
        st.plotly_chart(plotly_defaults(fig4, 360), use_container_width=True)

    # ════════════════════════════════════════════
    # SUB-TAB 3 — CONCENTRATION & PARETO
    # ════════════════════════════════════════════
    with adv[2]:
        st.markdown('<div class="section-title">🎯 Concentration & Pareto Analysis</div>', unsafe_allow_html=True)

        c1, c2, c3 = st.columns(3)
        c1.markdown(kpi("👥", "Top 10% Employees → % Spend",
                        f"{top10pct_amt:.1f}%", f"({top10pct_n} of {n_emp_total} employees)",
                        "red" if top10pct_amt > 40 else "amber"), unsafe_allow_html=True)
        c2.markdown(kpi("🏪", "Top 3 Vendors → % Spend",
                        f"{top3v_pct:.1f}%", "Vendor concentration",
                        "red" if top3v_pct > 40 else "amber"), unsafe_allow_html=True)
        c3.markdown(kpi("📊", "Txns driving 80% of spend",
                        f"{pct_txns_for80:.1f}%", "Pareto insight"), unsafe_allow_html=True)

        # Employee Lorenz / Pareto
        emp_sorted = emp_total_sorted.sort_values(ascending=True)
        cum_emp    = np.linspace(0, 100, len(emp_sorted)+1)[1:]
        cum_spend  = np.cumsum(emp_sorted) / emp_sorted.sum() * 100
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=cum_emp, y=cum_spend, name="Actual", line=dict(color=GREEN, width=2.5)))
        fig.add_trace(go.Scatter(x=[0,100], y=[0,100], name="Perfect equality",
                                 line=dict(color="#adb5bd", dash="dash")))
        fig.update_layout(title="Lorenz Curve — Employee Spend Concentration",
                          xaxis_title="% of Employees (cumulative)",
                          yaxis_title="% of Total Spend (cumulative)",
                          height=380, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

        # Vendor pareto
        v_df = vendor_total.reset_index()
        v_df.columns = ["Vendor", "Amount"]
        v_df["Cumulative %"] = v_df["Amount"].cumsum() / v_df["Amount"].sum() * 100
        v_df["Rank"] = range(1, len(v_df)+1)
        fig2 = make_subplots(specs=[[{"secondary_y": True}]])
        fig2.add_trace(go.Bar(x=v_df["Vendor"].head(25), y=v_df["Amount"].head(25),
                              name="Vendor Spend", marker_color=GREEN), secondary_y=False)
        fig2.add_trace(go.Scatter(x=v_df["Vendor"].head(25), y=v_df["Cumulative %"].head(25),
                                  name="Cumulative %", line=dict(color="#dc3545", width=2)),
                       secondary_y=True)
        fig2.add_hline(y=80, line_dash="dash", line_color="#ffc107", secondary_y=True)
        fig2.update_layout(height=400, title="Vendor Pareto Analysis (Top 25)",
                           paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           margin=dict(l=10,r=10,t=40,b=80))
        fig2.update_xaxes(tickangle=45)
        st.plotly_chart(fig2, use_container_width=True)

    # ════════════════════════════════════════════
    # SUB-TAB 4 — SEASONALITY & TRENDS
    # ════════════════════════════════════════════
    with adv[3]:
        st.markdown('<div class="section-title">📅 Seasonality & Hidden Trends</div>', unsafe_allow_html=True)

        # Monthly with spike bands
        mon_df2 = mon_series.reset_index()
        mon_df2.columns = ["Month","Amount"]
        fig = go.Figure()
        fig.add_hrect(y0=m_mean+1.5*m_std, y1=mon_df2["Amount"].max()*1.05,
                      fillcolor="rgba(220,53,69,0.1)", line_width=0, annotation_text="Spike Zone")
        fig.add_hrect(y0=0, y1=max(0, m_mean-1.5*m_std),
                      fillcolor="rgba(255,193,7,0.1)", line_width=0, annotation_text="Low Zone")
        fig.add_hline(y=m_mean, line_dash="dash", line_color=GREEN, annotation_text="Mean")
        fig.add_trace(go.Scatter(x=mon_df2["Month"], y=mon_df2["Amount"],
                                 mode="lines+markers", name="Monthly Spend",
                                 line=dict(color=GREEN, width=2.5),
                                 marker=dict(size=7)))
        fig.update_layout(title="Monthly Spend with Spike Detection Bands",
                          xaxis_title="Month", yaxis_title="Amount (INR)",
                          height=400, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          margin=dict(l=10,r=10,t=40,b=80))
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            # Day-of-month heatmap
            dom_mon = dfa.groupby(["_dom","_monthnum"])[amt_col].sum().reset_index()
            dom_pivot = dom_mon.pivot(index="_dom", columns="_monthnum", values=amt_col).fillna(0)
            dom_pivot.columns = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][:len(dom_pivot.columns)]
            fig2 = px.imshow(dom_pivot, color_continuous_scale=GREENS, aspect="auto",
                             title="Spend Heatmap: Day of Month × Calendar Month")
            fig2.update_xaxes(title="Month")
            fig2.update_yaxes(title="Day of Month")
            st.plotly_chart(plotly_defaults(fig2, 420), use_container_width=True)

        with c2:
            # QoQ bar
            qoq_df = qoq.dropna().reset_index()
            qoq_df.columns = ["Quarter","QoQ Growth %"]
            qoq_df["Color"] = qoq_df["QoQ Growth %"].apply(lambda x: "#28a745" if x >= 0 else "#dc3545")
            fig3 = go.Figure(go.Bar(x=qoq_df["Quarter"], y=qoq_df["QoQ Growth %"],
                                    marker_color=qoq_df["Color"]))
            fig3.update_layout(title="Quarter-over-Quarter Growth %",
                               xaxis_title="Quarter", yaxis_title="QoQ %",
                               height=420, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                               margin=dict(l=10,r=10,t=40,b=60))
            fig3.update_xaxes(tickangle=45)
            fig3.add_hline(y=0, line_dash="solid", line_color="#6c757d")
            st.plotly_chart(fig3, use_container_width=True)

        # EOM / BOM KPIs
        c1, c2, c3 = st.columns(3)
        c1.markdown(kpi("🗓️","End-of-Month Spend %", f"{eom_pct:.1f}%",
                        "Day 25–31 of month", "red" if eom_pct > 25 else "amber"), unsafe_allow_html=True)
        c2.markdown(kpi("🌅","Start-of-Month Spend %", f"{bom_pct:.1f}%",
                        "Day 1–5 of month"), unsafe_allow_html=True)
        c3.markdown(kpi("📆","Peak Day of Week", peak_dow,
                        "Highest avg transaction"), unsafe_allow_html=True)

    # ════════════════════════════════════════════
    # SUB-TAB 5 — OUTLIER DETECTION
    # ════════════════════════════════════════════
    with adv[4]:
        st.markdown('<div class="section-title">🔎 Advanced Outlier Detection</div>', unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(kpi("📐","IQR Outliers", fmt_num(len(iqr_out)),
                        f"{len(iqr_out)/len(dfa)*100:.1f}% of txns","red"), unsafe_allow_html=True)
        c2.markdown(kpi("📊","Z-Score Outliers (|z|>3)", fmt_num(len(z_out)),
                        f"{z_out[amt_col].sum()/TOTAL*100:.1f}% of spend","red"), unsafe_allow_html=True)
        c3.markdown(kpi("🔴","Round ₹10k Multiples", fmt_num(dfa["is_round_10k"].sum()),
                        f"{round10k_pct:.1f}%","amber"), unsafe_allow_html=True)
        c4.markdown(kpi("🔵","Round ₹5k Multiples", fmt_num(dfa["is_round_5k"].sum()),
                        f"{dfa['is_round_5k'].mean()*100:.1f}%","amber"), unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            fig = px.box(dfa, y=amt_col, points="outliers",
                         color_discrete_sequence=[GREEN],
                         title="IQR Outlier Detection (Boxplot)")
            fig.update_yaxes(title="Amount (INR)")
            st.plotly_chart(plotly_defaults(fig, 400), use_container_width=True)

        with c2:
            fig2 = px.scatter(dfa.sample(min(4000, len(dfa))), x=dfa.sample(min(4000, len(dfa))).index,
                              y=amt_col, color="z_score",
                              color_continuous_scale=px.colors.sequential.Reds,
                              title="Z-Score Distribution (color = |z|)",
                              hover_data=[emp_col, vendor_col])
            fig2.add_hline(y=dfa[amt_col].mean() + 3*dfa[amt_col].std(),
                           line_dash="dash", line_color="#dc3545",
                           annotation_text="Mean + 3σ")
            fig2.update_layout(coloraxis_showscale=True)
            st.plotly_chart(plotly_defaults(fig2, 400), use_container_width=True)

        # Rounded amounts distribution
        st.markdown('<div class="section-title">🔴 Suspiciously Rounded Amounts</div>', unsafe_allow_html=True)
        round_df = dfa[dfa["is_round_10k"]].copy()
        if len(round_df):
            rnd_grp = round_df.groupby(emp_col)[amt_col].agg(["sum","count"]).reset_index().sort_values("sum",ascending=False).head(15)
            rnd_grp.columns=["Employee","Total Rounded","Count"]
            fig3 = px.bar(rnd_grp, x="Total Rounded", y="Employee", orientation="h",
                          color="Count", color_continuous_scale=px.colors.sequential.Reds,
                          title="Employees with Most Round-Number Transactions (₹10k multiples)")
            fig3.update_layout(yaxis=dict(autorange="reversed"))
            st.plotly_chart(plotly_defaults(fig3, 400), use_container_width=True)

        # High-value outlier table
        st.markdown('<div class="section-title">📋 Top IQR Outlier Transactions</div>', unsafe_allow_html=True)
        show_cols = [c for c in ["txn_id", date_col, emp_col, dept_col, vendor_col, amt_col, "z_score", "is_flagged"] if c in dfa.columns]
        out_tbl = iqr_out[show_cols].sort_values(amt_col, ascending=False).head(20).copy()
        out_tbl[amt_col] = out_tbl[amt_col].apply(fmt_inr)
        out_tbl["z_score"] = out_tbl["z_score"].round(2)
        st.dataframe(out_tbl, use_container_width=True, hide_index=True)

    # ════════════════════════════════════════════
    # SUB-TAB 6 — EFFICIENCY
    # ════════════════════════════════════════════
    with adv[5]:
        st.markdown('<div class="section-title">⚡ Department & Employee Efficiency</div>', unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            dept_eff = pd.DataFrame({
                "Department": dept_avg_txn.index,
                "Avg Transaction (INR)": dept_avg_txn.values,
                "Txn Count": dfa.groupby(dept_col)[amt_col].count().reindex(dept_avg_txn.index).values,
            })
            fig = px.scatter(dept_eff, x="Txn Count", y="Avg Transaction (INR)",
                             size="Avg Transaction (INR)", color="Department",
                             color_discrete_sequence=QUAL,
                             hover_name="Department",
                             title="Dept Efficiency: Volume vs Average Transaction Size")
            st.plotly_chart(plotly_defaults(fig, 420), use_container_width=True)

        with c2:
            emp_eff = emp_stats.reset_index()[["submitted_by","avg","count"]].copy()
            emp_eff.columns = ["Employee","Avg Transaction","Txn Count"]
            fig2 = px.scatter(emp_eff, x="Txn Count", y="Avg Transaction",
                              hover_name="Employee",
                              color="Avg Transaction", color_continuous_scale=GREENS,
                              title="Employee: Frequency vs Average Transaction",
                              size="Avg Transaction")
            q_low  = emp_eff["Avg Transaction"].quantile(0.25)
            q_high = emp_eff["Avg Transaction"].quantile(0.75)
            fig2.add_hline(y=q_low,  line_dash="dash", line_color="#ffc107", annotation_text="Q1")
            fig2.add_hline(y=q_high, line_dash="dash", line_color="#dc3545", annotation_text="Q3")
            fig2.update_layout(coloraxis_showscale=False)
            st.plotly_chart(plotly_defaults(fig2, 420), use_container_width=True)

        # Many-small vs few-large tables
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**🧾 Many Small Expenses Employees**")
            ms = emp_stats[emp_stats["avg"] < emp_stats["avg"].quantile(0.25)].sort_values("count", ascending=False).head(8).reset_index()
            ms["avg"] = ms["avg"].apply(fmt_inr)
            ms["total"] = ms["total"].apply(fmt_inr)
            st.dataframe(ms[["submitted_by","count","avg","total"]], use_container_width=True, hide_index=True)
        with c2:
            st.markdown("**💎 Few But Very Large Expenses Employees**")
            fl = emp_stats[emp_stats["avg"] > emp_stats["avg"].quantile(0.75)].sort_values("avg", ascending=False).head(8).reset_index()
            fl["avg"] = fl["avg"].apply(fmt_inr)
            fl["total"] = fl["total"].apply(fmt_inr)
            st.dataframe(fl[["submitted_by","count","avg","total"]], use_container_width=True, hide_index=True)

    # ════════════════════════════════════════════
    # SUB-TAB 7 — CORRELATION
    # ════════════════════════════════════════════
    with adv[6]:
        st.markdown('<div class="section-title">🔗 Correlation Analysis</div>', unsafe_allow_html=True)

        # Numeric correlation heatmap
        num_cols = dfa.select_dtypes("number").columns.tolist()
        safe_num = [c for c in num_cols if dfa[c].std() > 0 and c not in ["_week"]][:12]
        corr_mat = dfa[safe_num].corr()
        fig = px.imshow(corr_mat, color_continuous_scale="RdYlGn", zmin=-1, zmax=1,
                        title="Numeric Variable Correlation Heatmap", aspect="auto",
                        text_auto=".2f")
        fig.update_layout(height=450, paper_bgcolor="rgba(0,0,0,0)",
                          margin=dict(l=10,r=10,t=40,b=10))
        st.plotly_chart(fig, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            # Dept × Vendor spend matrix (top depts & vendors)
            top_d = dfa[dept_col].value_counts().head(8).index.tolist()
            top_v = dfa[vendor_col].value_counts().head(10).index.tolist()
            dv_matrix = (dfa[dfa[dept_col].isin(top_d) & dfa[vendor_col].isin(top_v)]
                         .groupby([dept_col, vendor_col])[amt_col].sum()
                         .unstack(fill_value=0))
            fig2 = px.imshow(dv_matrix, color_continuous_scale=GREENS, aspect="auto",
                             title="Dept × Vendor Spend Matrix")
            fig2.update_xaxes(tickangle=45)
            st.plotly_chart(plotly_defaults(fig2, 420), use_container_width=True)

        with c2:
            # Amount vs time (rolling avg)
            dfa_sorted = dfa.sort_values(date_col).copy()
            dfa_sorted["rolling_30d"] = (dfa_sorted.set_index(date_col)[amt_col]
                                         .rolling("30D").mean().values)
            sample_ts = dfa_sorted.dropna(subset=["rolling_30d"]).sample(min(3000, len(dfa_sorted)))
            fig3 = px.scatter(sample_ts, x=date_col, y=amt_col,
                              trendline="lowess",
                              color_discrete_sequence=[GREEN],
                              title="Expense Amount vs Time (with trend)",
                              opacity=0.3)
            fig3.update_traces(selector=dict(mode="lines"), line_color="#dc3545", line_width=2.5)
            st.plotly_chart(plotly_defaults(fig3, 420), use_container_width=True)

    # ════════════════════════════════════════════
    # SUB-TAB 8 — RISK ANALYSIS
    # ════════════════════════════════════════════
    with adv[7]:
        st.markdown('<div class="section-title">⚠️ Comprehensive Risk Analysis</div>', unsafe_allow_html=True)

        # Risk score per employee
        emp_risk = emp_stats.copy().reset_index()
        emp_risk["risk_score"] = (
            emp_risk["pers_pct"] * 40 +
            emp_risk["flag_pct"] * 40 +
            (emp_risk["avg"] / emp_risk["avg"].max()) * 20
        )
        emp_risk = emp_risk.sort_values("risk_score", ascending=False)

        c1, c2 = st.columns(2)
        with c1:
            fig = px.bar(emp_risk.head(15), x="risk_score", y=emp_col, orientation="h",
                         color="risk_score", color_continuous_scale=px.colors.sequential.Reds,
                         title="Employee Composite Risk Score (higher = more risk)")
            fig.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
            st.plotly_chart(plotly_defaults(fig, 420), use_container_width=True)

        with c2:
            fig2 = px.scatter(emp_risk, x="pers_pct", y="flag_pct",
                              size="total", color="risk_score",
                              hover_name=emp_col,
                              color_continuous_scale=px.colors.sequential.Reds,
                              title="Personal % vs Flagged % (bubble = total spend)",
                              labels={"pers_pct":"Personal Expense %","flag_pct":"Flagged %"})
            fig2.update_xaxes(tickformat=".0%")
            fig2.update_yaxes(tickformat=".0%")
            st.plotly_chart(plotly_defaults(fig2, 420), use_container_width=True)

        # Vendor risk
        st.markdown('<div class="section-title">🏪 Vendor Dependency Risk Heatmap</div>', unsafe_allow_html=True)
        vendor_risk = vendor_total.head(20).reset_index()
        vendor_risk.columns = ["Vendor","Amount"]
        vendor_risk["% of Total"] = vendor_risk["Amount"]/TOTAL*100
        vendor_risk["Dependency Risk"] = pd.cut(vendor_risk["% of Total"],
                                                 bins=[0,2,5,10,100],
                                                 labels=["Low","Medium","High","Critical"])
        fig3 = px.bar(vendor_risk, x="% of Total", y="Vendor", orientation="h",
                      color="Dependency Risk",
                      color_discrete_map={"Low":GREEN,"Medium":"#ffc107","High":"#fd7e14","Critical":"#dc3545"},
                      title="Vendor Dependency Risk (Top 20)")
        fig3.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(plotly_defaults(fig3, 480), use_container_width=True)

        # Repeated large transactions
        st.markdown('<div class="section-title">🔁 Repeated High-Value Transactions (Same Employee + Vendor)</div>', unsafe_allow_html=True)
        repeat = (dfa.groupby([emp_col, vendor_col])
                  .agg(count=(amt_col,"count"), total=(amt_col,"sum"))
                  .reset_index()
                  .query("count >= 3")
                  .sort_values("total", ascending=False).head(15))
        repeat["total"] = repeat["total"].apply(fmt_inr)
        if len(repeat):
            st.dataframe(repeat, use_container_width=True, hide_index=True)
        else:
            st.info("No repeated high-value employee–vendor combinations found.")

    # ════════════════════════════════════════════
    # SUB-TAB 9 — CLUSTER ANALYSIS
    # ════════════════════════════════════════════
    with adv[8]:
        st.markdown('<div class="section-title">🧩 Employee Spending Cluster Analysis (K-Means, k=4)</div>', unsafe_allow_html=True)

        cluster_display = emp_stats.reset_index()[["submitted_by","cluster_label","total","avg","count","pers_pct","flag_pct"]].copy()
        cluster_display.columns = ["Employee","Cluster","Total Spend","Avg/Txn","# Txns","Personal %","Flagged %"]

        # Summary per cluster
        cl_sum = emp_stats.groupby("cluster_label").agg(
            Employees=("total","count"),
            Total_Spend=("total","sum"),
            Avg_Transaction=("avg","mean"),
            Avg_Flagged_Pct=("flag_pct","mean"),
            Avg_Personal_Pct=("pers_pct","mean"),
        ).reset_index()
        cl_sum["Total_Spend_fmt"]       = cl_sum["Total_Spend"].apply(fmt_inr)
        cl_sum["Avg_Transaction_fmt"]   = cl_sum["Avg_Transaction"].apply(fmt_inr)
        cl_sum["Avg_Flagged_Pct_fmt"]   = (cl_sum["Avg_Flagged_Pct"]*100).round(1).astype(str) + "%"
        cl_sum["Avg_Personal_Pct_fmt"]  = (cl_sum["Avg_Personal_Pct"]*100).round(1).astype(str) + "%"

        c1, c2 = st.columns(2)
        with c1:
            fig = px.scatter(cluster_display, x="# Txns", y="Avg/Txn",
                             color="Cluster", hover_name="Employee",
                             size="Total Spend",
                             color_discrete_sequence=["#28a745","#ffc107","#fd7e14","#dc3545"],
                             title="Employee Clusters: Frequency vs Average Spend")
            st.plotly_chart(plotly_defaults(fig, 420), use_container_width=True)

        with c2:
            fig2 = px.scatter(cluster_display, x="Personal %", y="Flagged %",
                              color="Cluster", hover_name="Employee",
                              size="Total Spend",
                              color_discrete_sequence=["#28a745","#ffc107","#fd7e14","#dc3545"],
                              title="Clusters: Personal % vs Flagged %")
            st.plotly_chart(plotly_defaults(fig2, 420), use_container_width=True)

        st.markdown("**Cluster Summary**")
        st.dataframe(cl_sum[["cluster_label","Employees","Total_Spend_fmt","Avg_Transaction_fmt",
                              "Avg_Flagged_Pct_fmt","Avg_Personal_Pct_fmt"]]
                     .rename(columns={"cluster_label":"Cluster","Total_Spend_fmt":"Total Spend",
                                      "Avg_Transaction_fmt":"Avg/Txn","Avg_Flagged_Pct_fmt":"Flagged %",
                                      "Avg_Personal_Pct_fmt":"Personal %"}),
                     use_container_width=True, hide_index=True)

        st.markdown("**Full Employee Cluster Assignment**")
        disp2 = cluster_display.copy()
        disp2["Total Spend"] = disp2["Total Spend"].apply(fmt_inr)
        disp2["Avg/Txn"]     = disp2["Avg/Txn"].apply(fmt_inr)
        disp2["Personal %"]  = (disp2["Personal %"]*100).round(1).astype(str) + "%"
        disp2["Flagged %"]   = (disp2["Flagged %"]*100).round(1).astype(str) + "%"
        st.dataframe(disp2, use_container_width=True, hide_index=True)

    # ════════════════════════════════════════════
    # SUB-TAB 10 — PREDICTIVE INSIGHTS
    # ════════════════════════════════════════════
    with adv[9]:
        st.markdown('<div class="section-title">🔮 Predictive Spend Forecasting</div>', unsafe_allow_html=True)

        # Linear trend
        mon_df3 = mon_series.reset_index()
        mon_df3.columns = ["Month","Actual"]
        mon_df3["t"] = np.arange(len(mon_df3))
        mon_df3["Trend"] = intercept + slope * mon_df3["t"]

        # Extend forecast 6 months
        last_idx = mon_df3["t"].max()
        future_t = np.arange(last_idx+1, last_idx+7)
        future_months = pd.period_range(
            start=pd.Period(mon_df3["Month"].iloc[-1]) + 1,
            periods=6, freq="M"
        ).astype(str)
        forecast_vals = intercept + slope * future_t
        forecast_df = pd.DataFrame({"Month": future_months, "Actual": np.nan,
                                    "t": future_t, "Trend": forecast_vals})
        full_df = pd.concat([mon_df3, forecast_df], ignore_index=True)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=full_df["Month"], y=full_df["Actual"],
                                 name="Actual Spend", mode="lines+markers",
                                 line=dict(color=GREEN, width=2.5), marker=dict(size=6)))
        fig.add_trace(go.Scatter(x=full_df["Month"], y=full_df["Trend"],
                                 name="Linear Trend / Forecast", mode="lines",
                                 line=dict(color="#dc3545", width=2, dash="dot")))
        fig.add_vrect(x0=mon_df3["Month"].iloc[-1], x1=future_months[-1],
                      fillcolor="rgba(220,53,69,0.06)", line_width=0,
                      annotation_text="Forecast Zone", annotation_position="top left")
        fig.update_layout(title=f"6-Month Spend Forecast (R={r:.2f}, trend: {'+' if slope>0 else ''}{slope/1e6:.2f}M INR/month)",
                          xaxis_title="Month", yaxis_title="Amount (INR)",
                          height=430, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          margin=dict(l=10,r=10,t=50,b=80))
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)

        # KPIs
        c1, c2, c3 = st.columns(3)
        c1.markdown(kpi("📅","Forecast: Next Month", fmt_inr(max(0,forecast_next)),
                        f"R² = {r**2:.2f}"), unsafe_allow_html=True)
        c2.markdown(kpi("📆","Forecast: Month +2", fmt_inr(max(0,forecast_next2)),
                        "Linear extrapolation"), unsafe_allow_html=True)
        c3.markdown(kpi("📈","Monthly Trend", f"{'+'  if slope>=0 else ''}{slope/1e6:.2f}M INR/mo",
                        "Avg change per month", "red" if slope > 0 else "blue"), unsafe_allow_html=True)

        # Top dept forecast based on historical share
        st.markdown('<div class="section-title">🏢 Department Budget Requirement Forecast</div>', unsafe_allow_html=True)
        dept_share = dfa.groupby(dept_col)[amt_col].sum() / TOTAL
        dept_forecast = (dept_share * max(0, forecast_next)).reset_index()
        dept_forecast.columns = ["Department","Forecasted Budget"]
        dept_forecast = dept_forecast.sort_values("Forecasted Budget", ascending=False)
        fig2 = px.bar(dept_forecast, x="Forecasted Budget", y="Department", orientation="h",
                      color="Forecasted Budget", color_continuous_scale=GREENS,
                      title="Forecasted Budget Requirement by Department (Next Month)")
        fig2.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
        st.plotly_chart(plotly_defaults(fig2, 420), use_container_width=True)

    # ════════════════════════════════════════════
    # SUB-TAB 11 — FULL INSIGHT REPORT
    # ════════════════════════════════════════════
    with adv[10]:
        st.markdown('<div class="section-title">📜 Complete AI Insight Report — All Findings</div>', unsafe_allow_html=True)
        st.caption(f"Total insights generated: **{len(ALL_INSIGHTS)}** | Ranked by composite score")

        for i, ins in enumerate(ALL_INSIGHTS, 1):
            st.markdown(render_insight(ins, n=i), unsafe_allow_html=True)

        # Download button
        import re
        report_lines = [
            "═"*70,
            "  ADVANCED EXPENSE ANALYTICS — FULL INSIGHT REPORT",
            f"  Generated: {datetime.now().strftime('%d %b %Y %H:%M')}",
            f"  Records analysed: {len(dfa):,} | Total spend: {fmt_inr(TOTAL)}",
            "═"*70, ""
        ]
        for i, ins in enumerate(ALL_INSIGHTS, 1):
            clean = re.sub(r"<[^>]+>", "", ins["text"])
            report_lines += [
                f"#{i:02d} [{ins['icon']}] {ins['title']}",
                f"    {clean}",
                f"    Impact:{ins['impact']}/5 | Financial:{ins['financial']}/5 | Risk:{ins['risk']}/5 | Stat:{ins['stat_sig']}/5",
                ""
            ]
        report_text = "\n".join(report_lines)
        st.download_button("📥 Download Full Report (.txt)", report_text,
                           file_name="advanced_expense_insights.txt", mime="text/plain",
                           use_container_width=True)

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<center style='color:#6c757d;font-size:.78rem;'>"
    "💹 FinSight &nbsp;|&nbsp; Built with Streamlit & Plotly &nbsp;|&nbsp; "
    f"Data as of {datetime.now().strftime('%d %b %Y %H:%M')}"
    "</center>",
    unsafe_allow_html=True
)