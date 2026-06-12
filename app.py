import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random

# ─── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="DataViz Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .main { background-color: #0f1117; }

    .stApp {
        background: linear-gradient(135deg, #0f1117 0%, #1a1d2e 100%);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #151823;
        border-right: 1px solid #2a2d3e;
    }

    section[data-testid="stSidebar"] .stSelectbox label,
    section[data-testid="stSidebar"] .stMultiSelect label,
    section[data-testid="stSidebar"] .stSlider label,
    section[data-testid="stSidebar"] p {
        color: #a0aec0 !important;
        font-size: 0.82rem;
        font-weight: 500;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }

    /* Hero header */
    .hero {
        background: linear-gradient(90deg, #6c63ff 0%, #48cae4 100%);
        border-radius: 16px;
        padding: 28px 36px;
        margin-bottom: 24px;
        display: flex;
        align-items: center;
        gap: 16px;
    }
    .hero h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 700;
        color: #ffffff;
        letter-spacing: -0.02em;
    }
    .hero p {
        margin: 4px 0 0 0;
        color: rgba(255,255,255,0.75);
        font-size: 0.9rem;
    }

    /* Metric cards */
    .metric-row {
        display: flex;
        gap: 16px;
        margin-bottom: 24px;
        flex-wrap: wrap;
    }
    .metric-card {
        background: #1e2130;
        border: 1px solid #2a2d3e;
        border-radius: 12px;
        padding: 20px 24px;
        flex: 1;
        min-width: 160px;
    }
    .metric-card .label {
        color: #6b7280;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }
    .metric-card .value {
        color: #e2e8f0;
        font-size: 1.8rem;
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    .metric-card .accent { color: #6c63ff; }
    .metric-card .accent2 { color: #48cae4; }
    .metric-card .accent3 { color: #f472b6; }
    .metric-card .accent4 { color: #34d399; }

    /* Chart container */
    .chart-box {
        background: #1e2130;
        border: 1px solid #2a2d3e;
        border-radius: 16px;
        padding: 24px;
    }
    .chart-title {
        color: #e2e8f0;
        font-size: 1.05rem;
        font-weight: 600;
        margin-bottom: 4px;
    }
    .chart-sub {
        color: #6b7280;
        font-size: 0.78rem;
        margin-bottom: 16px;
    }

    /* Badge */
    .badge {
        display: inline-block;
        background: rgba(108,99,255,0.15);
        color: #6c63ff;
        border: 1px solid rgba(108,99,255,0.3);
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.04em;
    }

    /* Divider */
    hr { border-color: #2a2d3e; }

    /* Remove default Streamlit padding */
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
</style>
""", unsafe_allow_html=True)


# ─── Dataset Generator ─────────────────────────────────────────────────────────
@st.cache_data
def generate_dataset(n_rows=150, n_cols=25, seed=42):
    np.random.seed(seed)
    random.seed(seed)

    regions = ["Casablanca", "Rabat", "Marrakech", "Fès", "Tanger", "Agadir", "Meknès", "Oujda"]
    categories = ["A", "B", "C", "D", "E"]
    segments = ["PME", "ETI", "Grand Compte", "Startup"]
    statuses = ["Actif", "Inactif", "En attente", "Suspendu"]

    start = datetime(2022, 1, 1)

    data = {
        "Date":         [start + timedelta(days=random.randint(0, 730)) for _ in range(n_rows)],
        "Région":       [random.choice(regions) for _ in range(n_rows)],
        "Catégorie":    [random.choice(categories) for _ in range(n_rows)],
        "Segment":      [random.choice(segments) for _ in range(n_rows)],
        "Statut":       [random.choice(statuses) for _ in range(n_rows)],
        "Chiffre_Affaires": np.random.lognormal(mean=11, sigma=1.2, size=n_rows).round(0),
        "Marge":        np.random.normal(loc=22, scale=8, size=n_rows).clip(0, 60).round(2),
        "Coût":         np.random.lognormal(mean=10, sigma=1.1, size=n_rows).round(0),
        "Quantité":     np.random.randint(1, 500, size=n_rows),
        "Score_Client": np.random.normal(loc=7.2, scale=1.5, size=n_rows).clip(1, 10).round(1),
        "Délai_Livraison": np.random.randint(1, 30, size=n_rows),
        "NPS":          np.random.randint(-100, 100, size=n_rows),
        "Taux_Conversion": np.random.beta(2, 5, size=n_rows).round(4) * 100,
        "Nb_Commandes": np.random.poisson(lam=8, size=n_rows),
        "Croissance_%": np.random.normal(loc=5, scale=15, size=n_rows).round(2),
        "Remise_%":     np.random.uniform(0, 30, size=n_rows).round(1),
        "Retour_%":     np.random.beta(1, 10, size=n_rows).round(4) * 100,
        "CA_N1":        np.random.lognormal(mean=10.8, sigma=1.2, size=n_rows).round(0),
        "Budget":       np.random.lognormal(mean=11.5, sigma=0.8, size=n_rows).round(0),
        "Écart_Budget": np.random.normal(loc=0, scale=20, size=n_rows).round(2),
        "Satisfaction":  np.random.randint(1, 6, size=n_rows),
        "Ancienneté_mois": np.random.randint(1, 120, size=n_rows),
        "Ville":         [random.choice(regions) for _ in range(n_rows)],
        "Trimestre":     [f"T{random.randint(1,4)}-{random.randint(2022,2023)}" for _ in range(n_rows)],
        "Type_Produit":  [random.choice(["Standard", "Premium", "Basique", "Pro"]) for _ in range(n_rows)],
    }

    df = pd.DataFrame(data)
    df["Date"] = pd.to_datetime(df["Date"])
    return df


# ─── Type detection ────────────────────────────────────────────────────────────
def detect_type(series):
    if pd.api.types.is_datetime64_any_dtype(series):
        return "date"
    elif pd.api.types.is_numeric_dtype(series):
        return "quantitative"
    else:
        return "qualitative"

def infer_chart(type_x, type_y=None):
    if type_y is None or type_y == "none":
        if type_x == "quantitative":
            return "Histogramme"
        elif type_x == "qualitative":
            return "Bar chart"
        elif type_x == "date":
            return "Line chart"
    if type_x == "date" or type_y == "date":
        return "Line chart"
    if type_x == "quantitative" and type_y == "quantitative":
        return "Scatter plot"
    if (type_x == "qualitative" and type_y == "quantitative") or \
       (type_x == "quantitative" and type_y == "qualitative"):
        return "Boxplot"
    if type_x == "qualitative" and type_y == "qualitative":
        return "Bar chart"
    return "Bar chart"

CHART_ICONS = {
    "Histogramme": "📊",
    "Bar chart":   "📈",
    "Scatter plot":"✦",
    "Boxplot":     "◫",
    "Line chart":  "〜",
}

PLOTLY_COLORS = ["#6c63ff", "#48cae4", "#f472b6", "#34d399", "#fb923c", "#facc15", "#a78bfa"]
TEMPLATE = "plotly_dark"


# ─── Chart builder ─────────────────────────────────────────────────────────────
def build_chart(df, x_col, y_col, chart_type, color_col=None):
    kwargs = dict(template=TEMPLATE, color_discrete_sequence=PLOTLY_COLORS)

    try:
        if chart_type == "Histogramme":
            fig = px.histogram(df, x=x_col, nbins=30,
                               title=f"Distribution de {x_col}",
                               color_discrete_sequence=[PLOTLY_COLORS[0]], **{k: v for k, v in kwargs.items() if k != "color_discrete_sequence"})
            fig.update_traces(marker_color=PLOTLY_COLORS[0], marker_line_color="#0f1117", marker_line_width=0.5)

        elif chart_type == "Bar chart":
            if y_col and y_col != "none" and detect_type(df[y_col]) == "quantitative":
                agg = df.groupby(x_col)[y_col].sum().reset_index().sort_values(y_col, ascending=False).head(20)
                fig = px.bar(agg, x=x_col, y=y_col,
                             title=f"{y_col} par {x_col}",
                             color=x_col, **kwargs)
            else:
                counts = df[x_col].value_counts().head(20).reset_index()
                counts.columns = [x_col, "Nombre"]
                fig = px.bar(counts, x=x_col, y="Nombre",
                             title=f"Fréquence de {x_col}",
                             color=x_col, **kwargs)

        elif chart_type == "Scatter plot":
            color_arg = color_col if color_col and color_col != "Aucune" else None
            fig = px.scatter(df, x=x_col, y=y_col,
                             color=color_arg,
                             title=f"{y_col} vs {x_col}",
                             opacity=0.7,
                             trendline="ols",
                             **kwargs)

        elif chart_type == "Boxplot":
            qual = x_col if detect_type(df[x_col]) == "qualitative" else y_col
            quant = y_col if detect_type(df[y_col]) == "quantitative" else x_col
            fig = px.box(df, x=qual, y=quant,
                         title=f"Distribution de {quant} par {qual}",
                         color=qual, **kwargs)

        elif chart_type == "Line chart":
            date_col = x_col if detect_type(df[x_col]) == "date" else y_col
            val_col  = y_col if detect_type(df[y_col]) == "quantitative" else x_col
            ts = df.groupby(pd.Grouper(key=date_col, freq="W"))[val_col].sum().reset_index()
            fig = px.line(ts, x=date_col, y=val_col,
                          title=f"Évolution de {val_col} dans le temps",
                          markers=True,
                          color_discrete_sequence=[PLOTLY_COLORS[0]])
            fig.update_traces(line_width=2.5)
        else:
            fig = go.Figure()

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", color="#a0aec0", size=12),
            title_font=dict(color="#e2e8f0", size=15, family="Inter"),
            margin=dict(l=20, r=20, t=50, b=20),
            xaxis=dict(gridcolor="#2a2d3e", zerolinecolor="#2a2d3e"),
            yaxis=dict(gridcolor="#2a2d3e", zerolinecolor="#2a2d3e"),
            legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#2a2d3e"),
        )
        return fig

    except Exception as e:
        fig = go.Figure()
        fig.add_annotation(text=f"⚠ Erreur : {e}", xref="paper", yref="paper",
                           x=0.5, y=0.5, showarrow=False,
                           font=dict(color="#f472b6", size=14))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        return fig


# ─── App ───────────────────────────────────────────────────────────────────────
df_full = generate_dataset()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🎛 Contrôles")
    st.markdown("---")

    # Filter: Région
    regions = ["Toutes"] + sorted(df_full["Région"].unique().tolist())
    selected_region = st.selectbox("Région", regions)

    # Filter: Segment
    segments = ["Tous"] + sorted(df_full["Segment"].unique().tolist())
    selected_segment = st.selectbox("Segment", segments)

    # Filter: Date range
    min_date = df_full["Date"].min().date()
    max_date = df_full["Date"].max().date()
    date_range = st.date_input("Période", value=(min_date, max_date),
                               min_value=min_date, max_value=max_date)

    st.markdown("---")
    st.markdown("### 📐 Visualisation")

    cols = df_full.columns.tolist()
    x_col = st.selectbox("Variable X", cols, index=cols.index("Chiffre_Affaires"))

    y_options = ["none"] + [c for c in cols if c != x_col]
    y_col = st.selectbox("Variable Y (optionnelle)", y_options, index=0)

    type_x = detect_type(df_full[x_col])
    type_y = detect_type(df_full[y_col]) if y_col != "none" else "none"
    suggested = infer_chart(type_x, type_y)

    chart_types = ["Histogramme", "Bar chart", "Scatter plot", "Boxplot", "Line chart"]
    chart_type = st.selectbox("Type de graphique", chart_types,
                              index=chart_types.index(suggested))

    color_col = None
    if chart_type == "Scatter plot":
        qual_cols = [c for c in cols if detect_type(df_full[c]) == "qualitative"]
        color_col = st.selectbox("Couleur par", ["Aucune"] + qual_cols)

    st.markdown("---")
    st.caption("Omar Souissi · DataViz Dashboard")


# ── Apply filters ──────────────────────────────────────────────────────────────
df = df_full.copy()
if selected_region != "Toutes":
    df = df[df["Région"] == selected_region]
if selected_segment != "Tous":
    df = df[df["Segment"] == selected_segment]
if len(date_range) == 2:
    d0, d1 = date_range
    df = df[(df["Date"].dt.date >= d0) & (df["Date"].dt.date <= d1)]

n_rows = len(df)

# ── Hero ───────────────────────────────────────────────────────────────────────
region_label = selected_region if selected_region != "Toutes" else "Toutes régions"
segment_label = selected_segment if selected_segment != "Tous" else "Tous segments"

st.markdown(f"""
<div class="hero">
  <div>
    <h1>📊 DataViz Dashboard</h1>
    <p>{region_label} &nbsp;·&nbsp; {segment_label} &nbsp;·&nbsp; {n_rows} enregistrements filtrés</p>
  </div>
</div>
""", unsafe_allow_html=True)

# ── KPI cards ─────────────────────────────────────────────────────────────────
if n_rows > 0:
    total_ca   = df["Chiffre_Affaires"].sum()
    avg_marge  = df["Marge"].mean()
    avg_score  = df["Score_Client"].mean()
    total_cmd  = df["Nb_Commandes"].sum()

    st.markdown(f"""
    <div class="metric-row">
      <div class="metric-card">
        <div class="label">Chiffre d'Affaires</div>
        <div class="value accent">{total_ca:,.0f} <span style="font-size:1rem">MAD</span></div>
      </div>
      <div class="metric-card">
        <div class="label">Marge Moyenne</div>
        <div class="value accent2">{avg_marge:.1f}<span style="font-size:1rem">%</span></div>
      </div>
      <div class="metric-card">
        <div class="label">Score Client</div>
        <div class="value accent3">{avg_score:.1f}<span style="font-size:1rem">/10</span></div>
      </div>
      <div class="metric-card">
        <div class="label">Nb Commandes</div>
        <div class="value accent4">{total_cmd:,}</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ── Chart type badge + auto-detect info ───────────────────────────────────────
icon = CHART_ICONS.get(chart_type, "📊")
st.markdown(f"""
<div style="margin-bottom:12px;">
  <span class="badge">{icon} {chart_type} détecté automatiquement</span>
  <span style="color:#6b7280; font-size:0.78rem; margin-left:10px;">
    X : <b style="color:#a0aec0">{type_x}</b>
    {"· Y : <b style='color:#a0aec0'>" + type_y + "</b>" if y_col != "none" else ""}
  </span>
</div>
""", unsafe_allow_html=True)

# ── Main chart + data table side by side ─────────────────────────────────────
col_main, col_side = st.columns([3, 1])

with col_main:
    if n_rows == 0:
        st.warning("Aucune donnée pour ce filtre.")
    else:
        fig = build_chart(df, x_col, y_col if y_col != "none" else x_col,
                          chart_type, color_col)
        st.plotly_chart(fig, use_container_width=True)

with col_side:
    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">Données filtrées</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="chart-sub">{n_rows} lignes · {len(df.columns)} colonnes</div>', unsafe_allow_html=True)
    display_cols = [x_col] + ([y_col] if y_col != "none" else []) + ["Région", "Segment"]
    display_cols = list(dict.fromkeys(display_cols))  # deduplicate
    st.dataframe(df[display_cols].head(50), height=350, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Bottom row: 2 secondary charts ────────────────────────────────────────────
st.markdown("---")
st.markdown('<p style="color:#6b7280; font-size:0.78rem; letter-spacing:0.06em; text-transform:uppercase; margin-bottom:12px;">VUE COMPLÉMENTAIRE</p>', unsafe_allow_html=True)

col_b1, col_b2 = st.columns(2)

with col_b1:
    if n_rows > 0:
        fig2 = px.bar(
            df.groupby("Région")["Chiffre_Affaires"].sum().reset_index().sort_values("Chiffre_Affaires", ascending=False),
            x="Région", y="Chiffre_Affaires", color="Région",
            title="CA par Région",
            template=TEMPLATE, color_discrete_sequence=PLOTLY_COLORS
        )
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           font=dict(family="Inter", color="#a0aec0"),
                           title_font=dict(color="#e2e8f0"),
                           margin=dict(l=10, r=10, t=40, b=10),
                           xaxis=dict(gridcolor="#2a2d3e"),
                           yaxis=dict(gridcolor="#2a2d3e"),
                           showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

with col_b2:
    if n_rows > 0:
        ts = df.groupby(pd.Grouper(key="Date", freq="M"))["Chiffre_Affaires"].sum().reset_index()
        fig3 = px.area(ts, x="Date", y="Chiffre_Affaires",
                       title="Évolution mensuelle du CA",
                       template=TEMPLATE, color_discrete_sequence=["#6c63ff"])
        fig3.update_traces(line_color="#6c63ff", fillcolor="rgba(108,99,255,0.15)")
        fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           font=dict(family="Inter", color="#a0aec0"),
                           title_font=dict(color="#e2e8f0"),
                           margin=dict(l=10, r=10, t=40, b=10),
                           xaxis=dict(gridcolor="#2a2d3e"),
                           yaxis=dict(gridcolor="#2a2d3e"))
        st.plotly_chart(fig3, use_container_width=True)
