import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import joblib
import pandas as pd
import requests

# ──────────────────────────────────────────────
# 1. PAGE CONFIGURATION
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Logistics Auditor",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# 2. GLOBAL STYLING
# ──────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@400;500;600&display=swap');

/* ── Root palette ── */
:root {
    --bg:          #0d0f14;
    --surface:     #161920;
    --surface2:    #1e2230;
    --border:      #2a2f45;
    --accent:      #f5a623;
    --accent2:     #e05c5c;
    --green:       #3ecf8e;
    --text:        #e8eaf0;
    --muted:       #7a8099;
    --font-head:   'Syne', sans-serif;
    --font-body:   'DM Sans', sans-serif;
}

/* ── Base resets ── */
html, body, [class*="css"] {
    font-family: var(--font-body) !important;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}

/* ── Hide Streamlit chrome ── */
# MainMenu, footer, header { visibility: hidden; }

/* ── Main container ── */
.block-container {
    padding: 2rem 2.5rem !important;
    max-width: 1400px !important;
}

/* ── Dashboard header ── */
.dash-header {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-bottom: 2rem;
    padding-bottom: 1.5rem;
    border-bottom: 1px solid var(--border);
}
.dash-header .icon {
    font-size: 2.4rem;
    line-height: 1;
}
.dash-header h1 {
    font-family: var(--font-head) !important;
    font-size: 2rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.03em !important;
    color: var(--text) !important;
    margin: 0 !important;
    padding: 0 !important;
}
.dash-header .sub {
    font-size: 0.85rem;
    color: var(--muted);
    margin-top: 2px;
}
.badge {
    margin-left: auto;
    padding: 4px 12px;
    border-radius: 20px;
    background: var(--surface2);
    border: 1px solid var(--border);
    font-size: 0.75rem;
    color: var(--muted);
    font-weight: 500;
    white-space: nowrap;
}

/* ── KPI cards ── */
.kpi-row { display: flex; gap: 1rem; margin-bottom: 1.5rem; }
.kpi-card {
    flex: 1;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    position: relative;
    overflow: hidden;
    transition: border-color .2s;
}
.kpi-card:hover { border-color: var(--accent); }
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 3px; height: 100%;
    background: var(--accent-bar, var(--accent));
    border-radius: 3px 0 0 3px;
}
.kpi-card.green::before { --accent-bar: var(--green); }
.kpi-card.red::before   { --accent-bar: var(--accent2); }
.kpi-card.orange::before { --accent-bar: #f0a500; }
.kpi-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 0.4rem;
}
.kpi-value {
    font-family: var(--font-head) !important;
    font-size: 2rem;
    font-weight: 800;
    color: var(--text);
    line-height: 1;
}
.kpi-sub {
    font-size: 0.78rem;
    color: var(--muted);
    margin-top: 0.3rem;
}

/* ── Chart cards ── */
.chart-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1.25rem;
}
.chart-title {
    font-family: var(--font-head) !important;
    font-size: 1rem;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 0.25rem;
}
.chart-sub {
    font-size: 0.78rem;
    color: var(--muted);
    margin-bottom: 1rem;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 0;
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    padding: 4px !important;
    margin-bottom: 1.5rem;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 7px !important;
    font-family: var(--font-body) !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    color: var(--muted) !important;
    padding: 8px 20px !important;
    border: none !important;
    background: transparent !important;
    transition: all .15s !important;
}
.stTabs [aria-selected="true"] {
    background: var(--surface2) !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
}
.stTabs [data-baseweb="tab-highlight"] { display: none !important; }
.stTabs [data-baseweb="tab-border"]    { display: none !important; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] * {
    color: var(--text) !important;
}
.sidebar-title {
    font-family: var(--font-head) !important;
    font-size: 1.1rem;
    font-weight: 800;
    color: var(--text);
    margin-bottom: 1rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid var(--border);
}
.stMultiSelect [data-baseweb="tag"] {
    background-color: var(--accent) !important;
    color: #000 !important;
}

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Alert / info ── */
.stAlert { border-radius: 10px !important; }

/* ── Metrics override (fallback) ── */
[data-testid="metric-container"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    padding: 1rem 1.25rem !important;
}
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# 3. PLOTLY THEME
# ──────────────────────────────────────────────
PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans, sans-serif", color="#e8eaf0", size=12),
    margin=dict(l=10, r=10, t=10, b=10),
    xaxis=dict(gridcolor="#2a2f45", linecolor="#2a2f45",
               tickfont=dict(size=11)),
    yaxis=dict(gridcolor="#2a2f45", linecolor="#2a2f45",
               tickfont=dict(size=11)),
    hoverlabel=dict(
        bgcolor="#1e2230",
        bordercolor="#2a2f45",
        font=dict(family="DM Sans, sans-serif", color="#e8eaf0"),
    ),
)


# ──────────────────────────────────────────────
# 4. LOAD DATA
# ──────────────────────────────────────────────
@st.cache_data
def load_data():
    return joblib.load("logistics_preprocessed.pkl")


try:
    data = load_data()
    df = data["master"]
except FileNotFoundError:
    st.error("Data file **'logistics_preprocessed.pkl'** not found. Please place it in the working directory.")
    st.stop()
except KeyError:
    st.error("The **'master'** dataframe is missing from the saved file.")
    st.stop()

if 'delivery_status' not in df.columns:
    st.error("Column **'delivery_status'** is missing from the dataset.")
    st.stop()

df['is_late'] = df['delivery_status'].isin(['Late', 'Super Late'])
col_category = 'product_category_name_english'


# ──────────────────────────────────────────────
# 5. DASHBOARD HEADER
# ──────────────────────────────────────────────
total_raw = len(df)
st.markdown(f"""
<div class="dash-header">
  <div class="icon">📦</div>
  <div>
    <h1>Logistics Auditor</h1>
    <div class="sub">Delivery performance intelligence dashboard</div>
  </div>
  <div class="badge">🗂 {total_raw:,} total records</div>
</div>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# 6. SIDEBAR FILTERS
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-title">🔍 Filters</div>',
                unsafe_allow_html=True)

    all_states = sorted(df['customer_state'].dropna().unique().tolist())
    selected_states = st.multiselect(
        "Customer States",
        options=all_states,
        default=all_states,
        help="Filter by customer delivery state",
    )

    filtered_df = df[df['customer_state'].isin(selected_states)]

    if col_category in df.columns:
        all_categories = sorted(df[col_category].dropna().unique().tolist())
        selected_categories = st.multiselect(
            "Product Categories",
            options=all_categories,
            default=all_categories,
            help="Filter by product category",
        )
        if selected_categories:
            filtered_df = filtered_df[filtered_df[col_category].isin(
                selected_categories)]

    st.markdown("---")
    st.caption(f"Showing **{len(filtered_df):,}** of **{total_raw:,}** orders")


# ──────────────────────────────────────────────
# 7. TABS
# ──────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs([
    "📊  Executive Summary",
    "🗺  Regional Performance",
    "📦  Category Analysis",
])


# ── TAB 1: EXECUTIVE SUMMARY ──────────────────
with tab1:
    if filtered_df.empty:
        st.info("No data matches the selected filters.")
    else:
        total_orders = len(filtered_df)
        on_time      = int((filtered_df['delivery_status'] == 'On Time').sum())
        late         = int((filtered_df['delivery_status'] == 'Late').sum())
        super_late   = int((filtered_df['delivery_status'] == 'Super Late').sum())

        on_time_pct    = (on_time    / total_orders * 100) if total_orders else 0
        late_pct       = (late       / total_orders * 100) if total_orders else 0
        super_late_pct = (super_late / total_orders * 100) if total_orders else 0

        # KPI cards
        st.markdown(f"""
        <div class="kpi-row">
          <div class="kpi-card">
            <div class="kpi-label">Total Orders</div>
            <div class="kpi-value">{total_orders:,}</div>
            <div class="kpi-sub">within selected filters</div>
          </div>
          <div class="kpi-card green">
            <div class="kpi-label">On Time</div>
            <div class="kpi-value">{on_time:,}</div>
            <div class="kpi-sub">{on_time_pct:.1f}% of orders</div>
          </div>
          <div class="kpi-card orange">
            <div class="kpi-label">Late (1–5 days)</div>
            <div class="kpi-value">{late:,}</div>
            <div class="kpi-sub">{late_pct:.1f}% of orders</div>
          </div>
          <div class="kpi-card red">
            <div class="kpi-label">Super Late (5+ days)</div>
            <div class="kpi-value">{super_late:,}</div>
            <div class="kpi-sub">{super_late_pct:.1f}% of orders</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Donut chart
        st.markdown("""
        <div class="chart-card">
          <div class="chart-title">Delivery Status Breakdown</div>
          <div class="chart-sub">Proportion of on-time vs late vs super late orders</div>
        </div>
        """, unsafe_allow_html=True)

        status_counts = (
            filtered_df['delivery_status']
            .value_counts()
            .reindex(['On Time', 'Late', 'Super Late'], fill_value=0)
            .reset_index()
        )
        status_counts.columns = ['Status', 'Count']

        fig_pie = go.Figure(go.Pie(
            labels=status_counts['Status'],
            values=status_counts['Count'],
            hole=0.55,
            marker=dict(
                colors=['#3ecf8e', '#f0a500', '#e05c5c'],   # green / amber / red
                line=dict(color='#0d0f14', width=3),
            ),
            textinfo='percent+label',
            textfont=dict(size=13, family='DM Sans'),
            hovertemplate='<b>%{label}</b><br>Orders: %{value:,}<br>Share: %{percent}<extra></extra>',
        ))
        fig_pie.add_annotation(
            text=f"<b>{on_time_pct:.1f}%</b><br>On Time",
            x=0.5, y=0.5,
            font=dict(size=18, color="#e8eaf0", family="Syne"),
            showarrow=False,
        )
        fig_pie.update_layout(**PLOT_LAYOUT)
        fig_pie.update_layout(
            showlegend=True,
            legend=dict(
                orientation="h", y=-0.08, x=0.5, xanchor="center",
                font=dict(size=12, color="#e8eaf0"),
            ),
            height=380,
            margin=dict(l=20, r=20, t=20, b=40),
        )

        col_l, col_c, col_r = st.columns([1, 2, 1])
        with col_c:
            st.plotly_chart(fig_pie, use_container_width=True)

# ── TAB 2: REGIONAL PERFORMANCE ───────────────
with tab2:
    if filtered_df.empty:
        st.info("No data matches the selected filters.")
    else:
        st.markdown("""
        <div class="chart-card">
          <div class="chart-title">Late Delivery Rate by State</div>
          <div class="chart-sub">Percentage of orders delivered late, sorted from worst to best</div>
        </div>
        """, unsafe_allow_html=True)

        state_df = (
            filtered_df.groupby('customer_state')['is_late']
            .agg(['mean', 'count'])
            .reset_index()
        )
        state_df.columns = ['State', 'Late Rate', 'Orders']
        state_df['Late %'] = state_df['Late Rate'] * 100
        state_df = state_df.sort_values('Late %', ascending=False)

        # Color bars by severity
        colors = ['#e05c5c' if v >= 15 else '#f5a623' if v >= 5 else '#3ecf8e'
                  for v in state_df['Late %']]

        fig_bar = go.Figure(go.Bar(
            x=state_df['State'],
            y=state_df['Late %'],
            marker_color=colors,
            marker_line_color='rgba(0,0,0,0)',
            text=state_df['Late %'].map('{:.1f}%'.format),
            textposition='outside',
            textfont=dict(size=10, color='#e8eaf0'),
            customdata=state_df['Orders'],
            hovertemplate=(
                '<b>%{x}</b><br>'
                'Late Rate: %{y:.1f}%<br>'
                'Total Orders: %{customdata:,}'
                '<extra></extra>'
            ),
        ))
        fig_bar.update_layout(**PLOT_LAYOUT)
        fig_bar.update_layout(
            height=430,
            margin=dict(l=10, r=10, t=30, b=10),
            yaxis_title="Late Deliveries (%)",
            xaxis_title="Customer State",
            bargap=0.35,
        )
        fig_bar.add_hline(
            y=state_df['Late %'].mean(),
            line_dash='dot', line_color='#7a8099', line_width=1.5,
            annotation_text=f" Avg {state_df['Late %'].mean():.1f}%",
            annotation_font=dict(color='#7a8099', size=11),
        )

        st.plotly_chart(fig_bar, use_container_width=True)

        # Legend explainer
        st.markdown("""
        <div style="display:flex;gap:1.5rem;padding:.75rem 1rem;background:var(--surface);
                    border:1px solid var(--border);border-radius:8px;font-size:.8rem;color:var(--muted); margin-top: 1rem;">
          <span><span style="color:#e05c5c;font-weight:700;">■</span> &nbsp;≥ 15% — Critical</span>
          <span><span style="color:#f5a623;font-weight:700;">■</span> &nbsp;5–15% — Moderate</span>
          <span><span style="color:#3ecf8e;font-weight:700;">■</span> &nbsp;&lt; 5% — Healthy</span>
          <span style="margin-left:auto;font-style:italic;">Dashed line = average across states</span>
        </div>
        """, unsafe_allow_html=True)

        # ── MAP VISUALIZATION ──
        st.markdown("""
        <div class="chart-card" style="margin-top: 2rem;">
          <div class="chart-title">Late Deliveries Heatmap</div>
          <div class="chart-sub">Geographical distribution of late delivery rates across Brazil</div>
        </div>
        """, unsafe_allow_html=True)

        @st.cache_data
        def load_brazil_geojson():
            # Fetch the geographical shapes of Brazilian states
            url = "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson"
            response = requests.get(url)
            return response.json()

        geojson_data = load_brazil_geojson()

        # Create the choropleth map
        fig_map = px.choropleth(
            state_df,
            geojson=geojson_data,
            locations='State',
            featureidkey='properties.sigla',  # Maps 'SP', 'RJ' to the GeoJSON 'sigla' property
            color='Late %',
            color_continuous_scale=[
                [0.0, '#3ecf8e'],  # Healthy (Green)
                [0.5, '#f5a623'],  # Moderate (Orange)
                [1.0, '#e05c5c']   # Critical (Red)
            ],
            custom_data=['Orders']
        )

        # ── NEW: ADD STATE LABELS ──
        # Dictionary of coordinates with manual "nudges" to prevent overlapping
        brazil_centroids = {
            'AC': [-8.77, -70.55], 'AL': [-9.71, -35.20],  # Nudged East
            'AM': [-3.47, -65.10], 'AP': [1.41, -51.77],
            'BA': [-12.96, -40.51], 'CE': [-4.71, -39.54],
            'DF': [-15.50, -47.86],  # Nudged North
            'ES': [-19.20, -39.80],  # Nudged East
            'GO': [-16.64, -49.31], 'MA': [-3.55, -45.30],
            'MG': [-18.10, -44.38], 'MS': [-20.51, -54.54],
            'MT': [-12.64, -55.42], 'PA': [-5.53, -52.29],
            'PB': [-7.06, -35.00],  # Nudged East
            'PE': [-8.28, -34.50],  # Nudged East
            'PI': [-8.28, -43.68],  'PR': [-24.89, -51.55],
            'RJ': [-22.90, -42.50],  # Nudged East
            'RN': [-5.00, -36.00],  # Nudged North-East
            'RO': [-11.22, -62.80], 'RR': [1.89, -61.22],
            'RS': [-30.01, -53.22], 'SC': [-27.33, -50.44],
            'SE': [-10.90, -36.50],  # Nudged East
            'SP': [-22.55, -48.64], 'TO': [-10.25, -48.25]
        }

        # Map the coordinates to your dataframe
        state_df['lat'] = state_df['State'].map(
            lambda x: brazil_centroids.get(x, [0, 0])[0])
        state_df['lon'] = state_df['State'].map(
            lambda x: brazil_centroids.get(x, [0, 0])[1])

        # Add the text layer on top of the map
        fig_map.add_trace(go.Scattergeo(
            lon=state_df['lon'],
            lat=state_df['lat'],
            text=state_df['State'],
            mode='text',
            textfont=dict(color='#0d0f14', size=11,
                          family='Syne', weight='bold'),
            hoverinfo='skip',  # Tells Plotly to ignore mouse hovering on this layer
            showlegend=False
        ))
        # ───────────────────────────

        # Apply global layout first, then map-specific overrides
        fig_map.update_layout(**PLOT_LAYOUT)
        fig_map.update_layout(
            geo=dict(
                showframe=False,
                showcoastlines=False,
                projection_type='mercator',
                fitbounds="locations",
                bgcolor='rgba(0,0,0,0)'
            ),
            margin=dict(l=0, r=0, t=10, b=0),
            coloraxis_colorbar=dict(
                title=dict(
                    text="Late %",
                    font=dict(color="#e8eaf0")
                ),
                tickfont=dict(color="#e8eaf0")
            ),
            height=500
        )

        # Format the hover text (CRITICAL FIX: selector=dict(type='choropleth') added)
        fig_map.update_traces(
            hovertemplate=(
                '<b>State: %{location}</b><br>'
                'Late Rate: %{z:.1f}%<br>'
                'Total Orders: %{customdata[0]:,}'
                '<extra></extra>'
            ),
            # ONLY applies hover to the colored map, not the text
            selector=dict(type='choropleth')
        )

        st.plotly_chart(fig_map, use_container_width=True)


# ── TAB 3: CATEGORY ANALYSIS ──────────────────
with tab3:
    if col_category not in filtered_df.columns:
        st.warning(
            f"Column **'{col_category}'** not found. Please merge it into the master dataframe.")
    elif filtered_df.empty:
        st.info("No data matches the selected filters.")
    else:
        st.markdown("""
        <div class="chart-card">
          <div class="chart-title">Top 10 Categories by Late Rate</div>
          <div class="chart-sub">Which product categories have the worst on-time delivery performance?</div>
        </div>
        """, unsafe_allow_html=True)

        cat_df = (
            filtered_df.groupby(col_category)['is_late']
            .agg(['mean', 'count'])
            .reset_index()
        )
        cat_df.columns = ['Category', 'Late Rate', 'Orders']
        cat_df['Late %'] = cat_df['Late Rate'] * 100
        top10 = cat_df.sort_values('Late %', ascending=False).head(10)
        top10_rev = top10.sort_values(
            'Late %', ascending=True)  # horizontal bar

        fig_h = go.Figure(go.Bar(
            x=top10_rev['Late %'],
            y=top10_rev['Category'],
            orientation='h',
            marker=dict(
                color=top10_rev['Late %'],
                colorscale=[[0, '#f5a623'], [1, '#e05c5c']],
                line=dict(color='rgba(0,0,0,0)'),
            ),
            text=top10_rev['Late %'].map('{:.1f}%'.format),
            textposition='outside',
            textfont=dict(size=11, color='#e8eaf0'),
            customdata=top10_rev['Orders'],
            hovertemplate=(
                '<b>%{y}</b><br>'
                'Late Rate: %{x:.1f}%<br>'
                'Orders: %{customdata:,}'
                '<extra></extra>'
            ),
        ))
        fig_h.update_layout(**PLOT_LAYOUT)
        fig_h.update_layout(
            height=420,
            margin=dict(l=10, r=60, t=20, b=10),
            xaxis_title="Late Deliveries (%)",
            yaxis_title=None,
            yaxis=dict(
                gridcolor="rgba(0,0,0,0)",
                linecolor="#2a2f45",
                tickfont=dict(size=11, color='#e8eaf0'),
            ),
        )

        st.plotly_chart(fig_h, use_container_width=True)

        # Summary table
        with st.expander("📋 View full category table"):
            display_df = cat_df.sort_values('Late %', ascending=False).copy()
            display_df['Late %'] = display_df['Late %'].map('{:.1f}%'.format)
            display_df.columns = ['Category', 'Late Rate',
                                  'Total Orders', 'Late Deliveries (%)']
            display_df = display_df.drop(columns=['Late Rate'])
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
            )
