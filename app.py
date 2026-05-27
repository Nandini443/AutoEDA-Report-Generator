"""
📰 Automated EDA Report Generator
Upload any CSV → Get a full professional analysis report instantly.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import io

# ─── PAGE CONFIG ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AutoEDA — Report Generator",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CUSTOM CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=Epilogue:wght@300;400;500;600&display=swap');

:root {
    --bg:      #0a0f1e;
    --surface: #111827;
    --card:    #141d2e;
    --border:  #1e2d45;
    --accent:  #3b82f6;
    --green:   #22d3ee;
    --amber:   #fbbf24;
    --rose:    #f472b6;
    --text:    #e2e8f0;
    --muted:   #64748b;
}

html, body, [class*="css"] { font-family: 'Epilogue', sans-serif; color: var(--text); }
.stApp { background: var(--bg); }

section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
}

header[data-testid="stHeader"] { background: transparent; }

/* Hero */
.hero {
    background: linear-gradient(135deg, #0d1b35 0%, #0a0f1e 60%, #0d1a2e 100%);
    border: 1px solid var(--border);
    border-top: 3px solid var(--accent);
    border-radius: 0 0 20px 20px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 3rem;
    font-weight: 800;
    color: white;
    letter-spacing: -1px;
    margin: 0;
}
.hero-title span { color: var(--accent); }
.hero-sub { color: var(--muted); font-size: 1rem; margin-top: 0.4rem; font-weight: 300; }

/* Upload zone */
.upload-zone {
    border: 2px dashed var(--border);
    border-radius: 16px;
    padding: 3rem;
    text-align: center;
    background: var(--card);
    transition: border-color 0.3s;
}
.upload-zone:hover { border-color: var(--accent); }

/* Section */
.sec-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    color: white;
    margin: 1.5rem 0 1rem 0;
    padding-left: 0.8rem;
    border-left: 3px solid var(--accent);
}

/* KPI Cards */
.kpi-row { display: flex; gap: 1rem; flex-wrap: wrap; margin-bottom: 1.5rem; }
.kpi {
    flex: 1; min-width: 130px;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1rem 1.2rem;
}
.kpi-label { font-size: 0.7rem; color: var(--muted); text-transform: uppercase; letter-spacing: 1px; }
.kpi-value { font-family: 'Syne', sans-serif; font-size: 1.8rem; font-weight: 700; color: white; }
.kpi-sub { font-size: 0.72rem; color: var(--muted); margin-top: 0.1rem; }

/* Insight cards */
.insight {
    background: var(--card);
    border: 1px solid var(--border);
    border-left: 3px solid var(--amber);
    border-radius: 0 10px 10px 0;
    padding: 0.8rem 1rem;
    margin: 0.4rem 0;
    font-size: 0.88rem;
    color: var(--muted);
}
.insight strong { color: white; }

/* Warning card */
.warn {
    background: rgba(251,191,36,0.05);
    border: 1px solid rgba(251,191,36,0.3);
    border-radius: 10px;
    padding: 0.7rem 1rem;
    margin: 0.3rem 0;
    font-size: 0.85rem;
    color: #fbbf24;
}

/* Good card */
.good {
    background: rgba(34,211,238,0.05);
    border: 1px solid rgba(34,211,238,0.2);
    border-radius: 10px;
    padding: 0.7rem 1rem;
    margin: 0.3rem 0;
    font-size: 0.85rem;
    color: var(--green);
}

/* Column type badge */
.badge {
    display: inline-block;
    padding: 0.15rem 0.6rem;
    border-radius: 99px;
    font-size: 0.7rem;
    font-weight: 600;
    margin-left: 0.4rem;
}
.badge-num  { background: rgba(59,130,246,0.2); color: #93c5fd; }
.badge-cat  { background: rgba(244,114,182,0.2); color: #f9a8d4; }
.badge-date { background: rgba(34,211,238,0.2); color: #67e8f9; }
.badge-bool { background: rgba(251,191,36,0.2); color: #fcd34d; }

/* Footer */
.footer {
    text-align: center;
    color: var(--muted);
    font-size: 0.75rem;
    padding: 2rem;
    margin-top: 2rem;
    border-top: 1px solid var(--border);
}

::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ─── CHART THEME ────────────────────────────────────────────────────────────
LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(10,15,30,0.6)",
    font=dict(family="Epilogue", color="#64748b"),
    title_font=dict(family="Syne", color="white", size=14),
    margin=dict(l=10, r=10, t=40, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#1e2d45", borderwidth=1),
)
COLORS = ["#3b82f6","#22d3ee","#fbbf24","#f472b6","#a78bfa","#34d399","#fb923c","#f87171"]

def sc(fig, h=380):
    fig.update_layout(**LAYOUT, height=h)
    fig.update_xaxes(gridcolor="#1e2d45", zerolinecolor="#1e2d45")
    fig.update_yaxes(gridcolor="#1e2d45", zerolinecolor="#1e2d45")
    return fig

# ─── HELPERS ────────────────────────────────────────────────────────────────
def classify_columns(df):
    num_cols  = df.select_dtypes(include=np.number).columns.tolist()
    cat_cols  = df.select_dtypes(include=["object","category"]).columns.tolist()
    date_cols = df.select_dtypes(include=["datetime"]).columns.tolist()
    bool_cols = df.select_dtypes(include=["bool"]).columns.tolist()
    return num_cols, cat_cols, date_cols, bool_cols

def missing_info(df):
    miss = df.isnull().sum()
    miss_pct = (miss / len(df) * 100).round(2)
    return pd.DataFrame({"Missing Count": miss, "Missing %": miss_pct}).sort_values("Missing %", ascending=False)

def detect_outliers_iqr(series):
    Q1, Q3 = series.quantile(0.25), series.quantile(0.75)
    IQR = Q3 - Q1
    return ((series < Q1 - 1.5*IQR) | (series > Q3 + 1.5*IQR)).sum()

# ─── SIDEBAR ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 AutoEDA")
    st.markdown("---")
    st.markdown("### Navigation")
    sections = st.radio("Go to", [
        "📋 Overview",
        "🔢 Numeric Analysis",
        "🏷️ Categorical Analysis",
        "❓ Missing Values",
        "🔗 Correlations",
        "⚠️ Outliers",
        "💡 Smart Insights",
    ], label_visibility="collapsed")

    st.markdown("---")
    st.markdown("### ⚙️ Settings")
    max_cat_unique = st.slider("Max categories to show", 5, 20, 10)
    chart_height   = st.slider("Chart height", 300, 600, 380)
    show_raw       = st.checkbox("Show raw data preview", True)

# ─── HERO ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-title">Auto<span>EDA</span> Report Generator</div>
    <div class="hero-sub">Upload any CSV file → Get a full professional exploratory data analysis report instantly</div>
</div>
""", unsafe_allow_html=True)

# ─── FILE UPLOAD ────────────────────────────────────────────────────────────
uploaded = st.file_uploader(
    "Drop your CSV file here",
    type=["csv"],
    help="Upload any CSV file to generate an automated EDA report"
)

if uploaded is None:
    st.markdown("""
    <div class="upload-zone">
        <h2 style="color:#3b82f6;font-family:'Syne',sans-serif;">📂 Upload a CSV File</h2>
        <p style="color:#64748b;">Drag & drop or click Browse to upload your dataset</p>
        <p style="color:#334155;font-size:0.8rem;">Supports any CSV file · Auto-detects column types · Instant analysis</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📌 What this tool generates:")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
        **📋 Dataset Overview**
        - Shape, size, memory
        - Column types
        - Data quality score
        """)
    with c2:
        st.markdown("""
        **📈 Visual Analysis**
        - Distributions & histograms
        - Bar charts for categories
        - Correlation heatmap
        """)
    with c3:
        st.markdown("""
        **💡 Smart Insights**
        - Missing value warnings
        - Outlier detection
        - Automated recommendations
        """)
    st.stop()

# ─── LOAD DATA ──────────────────────────────────────────────────────────────
@st.cache_data
def load_csv(file):
    df = pd.read_csv(file)
    # Try to parse datetime columns
    for col in df.columns:
        if df[col].dtype == object:
            try:
                df[col] = pd.to_datetime(df[col])
            except:
                pass
    return df

df = load_csv(uploaded)
num_cols, cat_cols, date_cols, bool_cols = classify_columns(df)

# ════════════════════════════════════════════════════════════════════════════
#  SECTION: OVERVIEW
# ════════════════════════════════════════════════════════════════════════════
if sections == "📋 Overview":
    st.markdown('<div class="sec-title">📋 Dataset Overview</div>', unsafe_allow_html=True)

    # KPIs
    total_missing = df.isnull().sum().sum()
    missing_pct   = round(total_missing / df.size * 100, 1)
    dup_rows      = df.duplicated().sum()
    mem_kb        = round(df.memory_usage(deep=True).sum() / 1024, 1)

    quality_score = 100
    quality_score -= min(40, missing_pct * 2)
    quality_score -= min(20, dup_rows / len(df) * 100)
    quality_score = max(0, round(quality_score))

    st.markdown(f"""
    <div class="kpi-row">
        <div class="kpi"><div class="kpi-label">Rows</div><div class="kpi-value">{len(df):,}</div><div class="kpi-sub">total records</div></div>
        <div class="kpi"><div class="kpi-label">Columns</div><div class="kpi-value">{len(df.columns)}</div><div class="kpi-sub">features</div></div>
        <div class="kpi"><div class="kpi-label">Numeric</div><div class="kpi-value">{len(num_cols)}</div><div class="kpi-sub">columns</div></div>
        <div class="kpi"><div class="kpi-label">Categorical</div><div class="kpi-value">{len(cat_cols)}</div><div class="kpi-sub">columns</div></div>
        <div class="kpi"><div class="kpi-label">Missing</div><div class="kpi-value">{missing_pct}%</div><div class="kpi-sub">{total_missing:,} cells</div></div>
        <div class="kpi"><div class="kpi-label">Duplicates</div><div class="kpi-value">{dup_rows}</div><div class="kpi-sub">duplicate rows</div></div>
        <div class="kpi"><div class="kpi-label">Memory</div><div class="kpi-value">{mem_kb}</div><div class="kpi-sub">KB</div></div>
        <div class="kpi"><div class="kpi-label">Quality Score</div><div class="kpi-value" style="color:{'#22d3ee' if quality_score>=80 else '#fbbf24' if quality_score>=60 else '#f472b6'}">{quality_score}</div><div class="kpi-sub">out of 100</div></div>
    </div>
    """, unsafe_allow_html=True)

    # Column types table
    st.markdown('<div class="sec-title">🗂️ Column Details</div>', unsafe_allow_html=True)
    col_info = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        if col in num_cols:   ctype, badge = "Numeric",     "badge-num"
        elif col in cat_cols: ctype, badge = "Categorical", "badge-cat"
        elif col in date_cols:ctype, badge = "DateTime",    "badge-date"
        elif col in bool_cols:ctype, badge = "Boolean",     "badge-bool"
        else:                 ctype, badge = "Other",       "badge-num"

        col_info.append({
            "Column": col,
            "Type": ctype,
            "Dtype": dtype,
            "Non-Null": df[col].notna().sum(),
            "Null %": round(df[col].isnull().mean()*100, 1),
            "Unique": df[col].nunique(),
            "Sample": str(df[col].dropna().iloc[0]) if len(df[col].dropna()) > 0 else "—"
        })

    st.dataframe(pd.DataFrame(col_info), use_container_width=True, hide_index=True)

    # Raw preview
    if show_raw:
        st.markdown('<div class="sec-title">👁️ Data Preview</div>', unsafe_allow_html=True)
        st.dataframe(df.head(10), use_container_width=True)

    # Download summary
    summary_buf = io.StringIO()
    summary_buf.write(f"Dataset: {uploaded.name}\n")
    summary_buf.write(f"Rows: {len(df)}, Columns: {len(df.columns)}\n")
    summary_buf.write(f"Missing: {missing_pct}%, Duplicates: {dup_rows}\n")
    summary_buf.write(f"Quality Score: {quality_score}/100\n\n")
    summary_buf.write(df.describe().to_string())
    st.download_button("⬇️ Download Summary Report", summary_buf.getvalue(),
                       file_name="eda_summary.txt", mime="text/plain")

# ════════════════════════════════════════════════════════════════════════════
#  SECTION: NUMERIC
# ════════════════════════════════════════════════════════════════════════════
elif sections == "🔢 Numeric Analysis":
    st.markdown('<div class="sec-title">🔢 Numeric Column Analysis</div>', unsafe_allow_html=True)

    if not num_cols:
        st.warning("No numeric columns found in this dataset.")
        st.stop()

    # Descriptive stats
    st.markdown('<div class="sec-title">📐 Descriptive Statistics</div>', unsafe_allow_html=True)
    desc = df[num_cols].describe().round(3)
    desc.loc["skewness"] = df[num_cols].skew().round(3)
    desc.loc["kurtosis"] = df[num_cols].kurtosis().round(3)
    st.dataframe(desc, use_container_width=True)

    # Individual column charts
    st.markdown('<div class="sec-title">📊 Distributions</div>', unsafe_allow_html=True)

    sel_col = st.selectbox("Select column", num_cols)

    col_a, col_b = st.columns(2)

    with col_a:
        fig_hist = px.histogram(df, x=sel_col, nbins=40,
                                color_discrete_sequence=["#3b82f6"],
                                marginal="box",
                                title=f"Distribution of {sel_col}")
        st.plotly_chart(sc(fig_hist, chart_height), use_container_width=True)

    with col_b:
        fig_box = px.box(df, y=sel_col, color_discrete_sequence=["#22d3ee"],
                         title=f"Box Plot — {sel_col}", points="outliers")
        st.plotly_chart(sc(fig_box, chart_height), use_container_width=True)

    # All distributions grid
    st.markdown('<div class="sec-title">📈 All Numeric Distributions</div>', unsafe_allow_html=True)
    cols_per_row = 3
    rows = [num_cols[i:i+cols_per_row] for i in range(0, len(num_cols), cols_per_row)]

    for row in rows:
        cols = st.columns(len(row))
        for i, col in enumerate(row):
            with cols[i]:
                fig = px.histogram(df, x=col, nbins=30,
                                   color_discrete_sequence=[COLORS[num_cols.index(col) % len(COLORS)]],
                                   title=col)
                fig.update_layout(**LAYOUT, height=250, margin=dict(l=5,r=5,t=30,b=5),
                                  showlegend=False)
                fig.update_xaxes(gridcolor="#1e2d45")
                fig.update_yaxes(gridcolor="#1e2d45")
                st.plotly_chart(fig, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
#  SECTION: CATEGORICAL
# ════════════════════════════════════════════════════════════════════════════
elif sections == "🏷️ Categorical Analysis":
    st.markdown('<div class="sec-title">🏷️ Categorical Column Analysis</div>', unsafe_allow_html=True)

    if not cat_cols:
        st.warning("No categorical columns found in this dataset.")
        st.stop()

    sel_cat = st.selectbox("Select column", cat_cols)
    vc = df[sel_cat].value_counts().head(max_cat_unique)

    col_a, col_b = st.columns(2)

    with col_a:
        fig_bar = px.bar(vc, x=vc.index, y=vc.values,
                         color=vc.index,
                         color_discrete_sequence=COLORS,
                         title=f"Value Counts — {sel_cat}",
                         labels={"x": sel_cat, "y": "Count"})
        fig_bar.update_layout(**LAYOUT, height=chart_height, showlegend=False)
        fig_bar.update_xaxes(gridcolor="#1e2d45")
        fig_bar.update_yaxes(gridcolor="#1e2d45")
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_b:
        fig_pie = px.pie(values=vc.values, names=vc.index,
                         color_discrete_sequence=COLORS,
                         title=f"Distribution — {sel_cat}",
                         hole=0.45)
        fig_pie.update_traces(textposition="outside", textinfo="label+percent",
                              marker=dict(line=dict(color="#0a0f1e", width=2)))
        fig_pie.update_layout(**LAYOUT, height=chart_height)
        st.plotly_chart(fig_pie, use_container_width=True)

    # All categorical summaries
    st.markdown('<div class="sec-title">📋 All Categorical Columns Summary</div>', unsafe_allow_html=True)
    cat_summary = []
    for col in cat_cols:
        top_val = df[col].value_counts().index[0] if len(df[col].dropna()) > 0 else "—"
        top_pct  = round(df[col].value_counts().iloc[0] / len(df) * 100, 1) if len(df[col].dropna()) > 0 else 0
        cat_summary.append({
            "Column": col,
            "Unique Values": df[col].nunique(),
            "Top Value": str(top_val),
            "Top Value %": f"{top_pct}%",
            "Missing %": f"{round(df[col].isnull().mean()*100, 1)}%"
        })
    st.dataframe(pd.DataFrame(cat_summary), use_container_width=True, hide_index=True)

# ════════════════════════════════════════════════════════════════════════════
#  SECTION: MISSING VALUES
# ════════════════════════════════════════════════════════════════════════════
elif sections == "❓ Missing Values":
    st.markdown('<div class="sec-title">❓ Missing Value Analysis</div>', unsafe_allow_html=True)

    miss_df = missing_info(df)
    miss_df = miss_df[miss_df["Missing Count"] > 0]

    if miss_df.empty:
        st.markdown('<div class="good">✅ No missing values found! Your dataset is complete.</div>', unsafe_allow_html=True)
    else:
        total_miss = miss_df["Missing Count"].sum()
        st.markdown(f'<div class="warn">⚠️ Found {total_miss:,} missing values across {len(miss_df)} columns</div>', unsafe_allow_html=True)

        col_a, col_b = st.columns(2)

        with col_a:
            fig_miss = px.bar(
                miss_df.reset_index(), x="index", y="Missing %",
                color="Missing %",
                color_continuous_scale=[[0,"#3b82f6"],[0.5,"#fbbf24"],[1,"#f472b6"]],
                title="Missing % per Column",
                labels={"index": "Column"}
            )
            fig_miss.update_layout(**LAYOUT, height=chart_height, showlegend=False)
            fig_miss.update_xaxes(gridcolor="#1e2d45", tickangle=45)
            fig_miss.update_yaxes(gridcolor="#1e2d45")
            st.plotly_chart(fig_miss, use_container_width=True)

        with col_b:
            fig_heat = go.Figure(go.Heatmap(
                z=df.isnull().astype(int).T.values,
                x=list(range(len(df))),
                y=df.columns.tolist(),
                colorscale=[[0,"#0a0f1e"],[1,"#f472b6"]],
                showscale=False,
            ))
            fig_heat.update_layout(**LAYOUT, height=chart_height,
                                   title="Missing Value Map (pink = missing)",
                                   xaxis_title="Row Index")
            st.plotly_chart(fig_heat, use_container_width=True)

        st.markdown('<div class="sec-title">📋 Missing Values Table</div>', unsafe_allow_html=True)
        st.dataframe(miss_df, use_container_width=True)

        # Recommendations
        st.markdown('<div class="sec-title">💡 Recommendations</div>', unsafe_allow_html=True)
        for col in miss_df.index:
            pct = miss_df.loc[col, "Missing %"]
            if pct > 50:
                st.markdown(f'<div class="warn">⚠️ <strong>{col}</strong> has {pct}% missing — consider dropping this column</div>', unsafe_allow_html=True)
            elif pct > 20:
                st.markdown(f'<div class="warn">🔶 <strong>{col}</strong> has {pct}% missing — consider imputation or dropping</div>', unsafe_allow_html=True)
            else:
                dtype = df[col].dtype
                strategy = "median/mean" if np.issubdtype(dtype, np.number) else "mode"
                st.markdown(f'<div class="good">✅ <strong>{col}</strong> has {pct}% missing — fill with {strategy}</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
#  SECTION: CORRELATIONS
# ════════════════════════════════════════════════════════════════════════════
elif sections == "🔗 Correlations":
    st.markdown('<div class="sec-title">🔗 Correlation Analysis</div>', unsafe_allow_html=True)

    if len(num_cols) < 2:
        st.warning("Need at least 2 numeric columns for correlation analysis.")
        st.stop()

    corr = df[num_cols].corr()

    # Heatmap
    fig_heat = go.Figure(go.Heatmap(
        z=corr.values,
        x=corr.columns.tolist(),
        y=corr.columns.tolist(),
        colorscale=[[0,"#f472b6"],[0.5,"#0a0f1e"],[1,"#3b82f6"]],
        zmid=0,
        text=[[f"{v:.2f}" for v in row] for row in corr.values],
        texttemplate="%{text}",
        colorbar=dict(tickfont=dict(color="#64748b")),
    ))
    fig_heat.update_layout(**LAYOUT, height=500,
                           title="Pearson Correlation Matrix")
    st.plotly_chart(fig_heat, use_container_width=True)

    # Strong correlations
    st.markdown('<div class="sec-title">⚡ Strong Correlations</div>', unsafe_allow_html=True)
    strong = []
    for i in range(len(corr.columns)):
        for j in range(i+1, len(corr.columns)):
            val = corr.iloc[i, j]
            if abs(val) >= 0.5:
                strong.append({
                    "Column A": corr.columns[i],
                    "Column B": corr.columns[j],
                    "Correlation": round(val, 3),
                    "Strength": "Strong +" if val > 0.7 else "Moderate +" if val > 0 else "Strong −" if val < -0.7 else "Moderate −"
                })

    if strong:
        st.dataframe(pd.DataFrame(strong).sort_values("Correlation", key=abs, ascending=False),
                     use_container_width=True, hide_index=True)
    else:
        st.markdown('<div class="good">✅ No strong correlations found (|r| ≥ 0.5)</div>', unsafe_allow_html=True)

    # Scatter explorer
    st.markdown('<div class="sec-title">🔭 Scatter Explorer</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1: x_col = st.selectbox("X axis", num_cols, key="cx")
    with c2: y_col = st.selectbox("Y axis", num_cols, index=min(1, len(num_cols)-1), key="cy")

    color_col = None
    if cat_cols:
        color_col = st.selectbox("Color by (optional)", ["None"] + cat_cols)
        if color_col == "None": color_col = None

    fig_sc = px.scatter(
        df, x=x_col, y=y_col,
        color=color_col,
        trendline="ols",
        color_discrete_sequence=COLORS,
        opacity=0.7,
        title=f"{x_col} vs {y_col}",
    )
    fig_sc.update_traces(marker=dict(size=6))
    st.plotly_chart(sc(fig_sc, chart_height), use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
#  SECTION: OUTLIERS
# ════════════════════════════════════════════════════════════════════════════
elif sections == "⚠️ Outliers":
    st.markdown('<div class="sec-title">⚠️ Outlier Detection (IQR Method)</div>', unsafe_allow_html=True)

    if not num_cols:
        st.warning("No numeric columns to analyze.")
        st.stop()

    outlier_data = []
    for col in num_cols:
        n_out = detect_outliers_iqr(df[col].dropna())
        pct = round(n_out / len(df) * 100, 2)
        Q1  = df[col].quantile(0.25)
        Q3  = df[col].quantile(0.75)
        IQR = Q3 - Q1
        outlier_data.append({
            "Column": col,
            "Outliers": int(n_out),
            "Outlier %": pct,
            "Lower Bound": round(Q1 - 1.5*IQR, 3),
            "Upper Bound": round(Q3 + 1.5*IQR, 3),
        })

    out_df = pd.DataFrame(outlier_data).sort_values("Outlier %", ascending=False)
    st.dataframe(out_df, use_container_width=True, hide_index=True)

    # Box plots
    st.markdown('<div class="sec-title">📦 Box Plots — All Numeric Columns</div>', unsafe_allow_html=True)
    fig_box = go.Figure()
    for i, col in enumerate(num_cols):
        fig_box.add_trace(go.Box(
            y=df[col].dropna(), name=col,
            marker_color=COLORS[i % len(COLORS)],
            boxpoints="outliers",
            line=dict(width=1.5),
        ))
    fig_box.update_layout(**LAYOUT, height=450,
                          title="Outlier Visualization — All Numeric Columns")
    st.plotly_chart(fig_box, use_container_width=True)

    # Warnings
    st.markdown('<div class="sec-title">💡 Recommendations</div>', unsafe_allow_html=True)
    for _, row in out_df.iterrows():
        if row["Outlier %"] > 10:
            st.markdown(f'<div class="warn">⚠️ <strong>{row["Column"]}</strong> — {row["Outlier %"]}% outliers. Consider capping or transformation.</div>', unsafe_allow_html=True)
        elif row["Outlier %"] > 2:
            st.markdown(f'<div class="insight">🔶 <strong>{row["Column"]}</strong> — {row["Outlier %"]}% outliers. Review before modeling.</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="good">✅ <strong>{row["Column"]}</strong> — {row["Outlier %"]}% outliers. Looks clean!</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
#  SECTION: SMART INSIGHTS
# ════════════════════════════════════════════════════════════════════════════
elif sections == "💡 Smart Insights":
    st.markdown('<div class="sec-title">💡 Automated Smart Insights</div>', unsafe_allow_html=True)

    insights = []

    # Shape
    insights.append(f"Dataset has <strong>{len(df):,} rows</strong> and <strong>{len(df.columns)} columns</strong>.")

    # Missing
    miss_pct = round(df.isnull().sum().sum() / df.size * 100, 1)
    if miss_pct == 0:
        insights.append("✅ <strong>No missing values</strong> — dataset is complete.")
    elif miss_pct < 5:
        insights.append(f"⚠️ <strong>{miss_pct}% missing values</strong> — minor issue, easy to impute.")
    else:
        insights.append(f"🚨 <strong>{miss_pct}% missing values</strong> — significant issue, requires attention.")

    # Duplicates
    dups = df.duplicated().sum()
    if dups > 0:
        insights.append(f"🔁 Found <strong>{dups} duplicate rows</strong> — consider removing them.")
    else:
        insights.append("✅ <strong>No duplicate rows</strong> found.")

    # Numeric insights
    for col in num_cols:
        skew = df[col].skew()
        if abs(skew) > 2:
            direction = "right (positively)" if skew > 0 else "left (negatively)"
            insights.append(f"📊 <strong>{col}</strong> is heavily skewed {direction} (skew={skew:.2f}) — log transform may help.")
        n_out = detect_outliers_iqr(df[col].dropna())
        if n_out / len(df) > 0.05:
            insights.append(f"⚠️ <strong>{col}</strong> has {n_out} outliers ({round(n_out/len(df)*100,1)}%) — investigate before modeling.")

    # Categorical insights
    for col in cat_cols:
        n_unique = df[col].nunique()
        if n_unique == len(df):
            insights.append(f"🔑 <strong>{col}</strong> has all unique values — likely an ID column, consider dropping for ML.")
        elif n_unique > 50:
            insights.append(f"🏷️ <strong>{col}</strong> has {n_unique} unique values — high cardinality, consider encoding carefully.")
        top_pct = df[col].value_counts().iloc[0] / len(df) * 100
        if top_pct > 80:
            insights.append(f"⚠️ <strong>{col}</strong> is dominated by one value ({top_pct:.1f}%) — low variance, may not be useful.")

    # Correlations
    if len(num_cols) >= 2:
        corr = df[num_cols].corr()
        for i in range(len(corr.columns)):
            for j in range(i+1, len(corr.columns)):
                val = corr.iloc[i,j]
                if abs(val) > 0.85:
                    insights.append(f"🔗 <strong>{corr.columns[i]}</strong> and <strong>{corr.columns[j]}</strong> are highly correlated ({val:.2f}) — consider removing one to avoid multicollinearity.")

    # Memory
    mem = df.memory_usage(deep=True).sum() / 1024
    if mem > 1000:
        insights.append(f"💾 Dataset uses <strong>{mem:.0f} KB</strong> — consider optimizing dtypes for large-scale processing.")

    # Display
    for ins in insights:
        st.markdown(f'<div class="insight">{ins}</div>', unsafe_allow_html=True)

    # Full stats download
    st.markdown('<div class="sec-title">⬇️ Download Full Report</div>', unsafe_allow_html=True)
    buf = io.StringIO()
    buf.write(f"=== AutoEDA Report ===\nFile: {uploaded.name}\n\n")
    buf.write(f"Shape: {df.shape}\n")
    buf.write(f"Missing: {miss_pct}%\nDuplicates: {dups}\n\n")
    buf.write("=== Descriptive Stats ===\n")
    buf.write(df.describe().to_string())
    buf.write("\n\n=== Missing Values ===\n")
    buf.write(missing_info(df).to_string())
    buf.write("\n\n=== Insights ===\n")
    for ins in insights:
        clean = ins.replace("<strong>","").replace("</strong>","")
        buf.write(f"• {clean}\n")

    st.download_button(
        "⬇️ Download Full EDA Report (.txt)",
        data=buf.getvalue(),
        file_name=f"eda_report_{uploaded.name.replace('.csv','')}.txt",
        mime="text/plain"
    )

# ─── FOOTER ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
    📊 AutoEDA Report Generator · Built with Python, Streamlit & Plotly · Upload any CSV for instant analysis
</div>
""", unsafe_allow_html=True)
