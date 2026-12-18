
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="India Insights Dashboard",
    page_icon="🇮🇳",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F3F6FC;
    color: #172554;
}

.main .block-container {
    padding: 2rem 2.5rem;
    max-width: 1600px;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #10172C, #263B70);
}

[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* HEADER */
.hero {
    background: linear-gradient(120deg, #111B38, #344C91, #7656C9);
    padding: 35px;
    border-radius: 20px;
    margin-bottom: 25px;
    box-shadow: 0 10px 30px rgba(30,40,90,.15);
}

.hero h1 {
    color: #FFFFFF !important;
    font-size: 34px;
    font-weight: 800;
}

.hero p {
    color: #E0E7FF !important;
    font-size: 15px;
}

/* SECTION HEADINGS */
.section-title {
    color: #2563EB !important;
    font-size: 23px;
    font-weight: 800;
    padding: 10px 0;
    border-bottom: 3px solid #6366F1;
    margin: 25px 0 18px 0;
}

/* KPI CARDS */
.metric-card {
    background: #FFFFFF;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #DCE5F3;
    box-shadow: 0 5px 18px rgba(30,45,90,.07);
    min-height: 125px;
}

.metric-label {
    color: #475569 !important;
    font-size: 13px;
    font-weight: 700;
}

.metric-value {
    color: #1D4ED8 !important;
    font-size: 25px;
    font-weight: 800;
    margin-top: 12px;
}

.metric-icon {
    font-size: 24px;
}

/* DISTRICT INFORMATION METRIC COLORS */
[data-testid="stMetric"] {
    background-color: #EAF2FF !important;
    border: 1px solid #BFDBFE;
    border-radius: 10px;
    padding: 12px;
}

[data-testid="stMetricLabel"] {
    color: #1D4ED8 !important;
}

[data-testid="stMetricValue"] {
    color: #1E40AF !important;
}

/* CHART CONTAINERS */
div[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    padding: 12px;
    border-radius: 16px;
    border: 1px solid #DCE5F3;
    box-shadow: 0 5px 18px rgba(30,45,90,.04);
}

/* DATA TABLE */
div[data-testid="stDataFrame"] {
    background: #FFFFFF;
    border-radius: 12px;
}

/* BUTTON */
.stDownloadButton button {
    background: linear-gradient(90deg, #2563EB, #7C3AED);
    color: #FFFFFF !important;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    padding: 10px 20px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# LOAD DATASET
# =====================================================

@st.cache_data
def load_data():

    file_path = Path(__file__).resolve().parent / "Manish.csv"

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")

    return pd.read_csv(file_path)


try:
    df = load_data()

except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()


# =====================================================
# DATA CLEANING
# =====================================================

df.columns = df.columns.str.strip()

numeric_columns = [
    "Population",
    "Workers",
    "Male_Workers",
    "Female_Workers",
    "Agricultural_Workers",
    "Household_Workers",
    "Households_with_Internet",
    "Households_with_Computer",
    "Rural_Households",
    "Urban_Households",
    "Primary_Education",
    "Secondary_Education",
    "Higher_Education",
    "Households_with_Bicycle",
    "Households_with_Car_Jeep_Van",
    "sex_ratio",
    "literacy",
    "Latitude",
    "Longitude"
]

for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

required_columns = ["State", "District", "Population"]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error(f"Missing required columns: {missing_columns}")
    st.stop()


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def get_total(data, column):

    if column in data.columns:
        return data[column].sum()

    return 0


def metric_card(icon, label, value):

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# GRAPH FONT COLORS
# =====================================================

def style_chart(fig):

    fig.update_layout(
        template="plotly_white",
        font=dict(
            family="Inter",
            color="#1D4ED8",
            size=13
        ),
        title_font=dict(
            size=19,
            color="#2563EB"
        ),
        xaxis=dict(
            title_font=dict(
                color="#2563EB",
                size=14
            ),
            tickfont=dict(
                color="#1E40AF",
                size=12
            )
        ),
        yaxis=dict(
            title_font=dict(
                color="#2563EB",
                size=14
            ),
            tickfont=dict(
                color="#1E40AF",
                size=12
            )
        ),
        margin=dict(l=20, r=20, t=65, b=30),
        legend_title_text=""
    )

    return fig


# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.markdown("## 🇮🇳 INDIA INSIGHTS")
st.sidebar.caption("DATA ANALYTICS PLATFORM")
st.sidebar.divider()

states = sorted(df["State"].dropna().unique().tolist())

selected_state = st.sidebar.selectbox(
    "📍 Select State",
    ["Overall India"] + states
)

if selected_state == "Overall India":
    state_data = df.copy()
else:
    state_data = df[df["State"] == selected_state].copy()


districts = sorted(state_data["District"].dropna().unique().tolist())

selected_district = st.sidebar.selectbox(
    "🏙️ Select District",
    ["All Districts"] + districts
)

if selected_district == "All Districts":
    data = state_data.copy()
else:
    data = state_data[
        state_data["District"] == selected_district
    ].copy()


st.sidebar.divider()
st.sidebar.markdown("### Dataset Information")
st.sidebar.write("Source: Census 2011")
st.sidebar.write(f"Records: {len(data):,}")
st.sidebar.caption("Built with Python, Pandas and Streamlit")


if data.empty:
    st.warning("No data available for selected filters.")
    st.stop()


# =====================================================
# DASHBOARD HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <h1>🇮🇳 India Insights Dashboard</h1>
    <p>Explore India's Demographic, Literacy, Workforce and Household Statistics.</p>
    <p>CENSUS 2011 &nbsp; | &nbsp; INTERACTIVE DATA ANALYTICS</p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# KPI SECTION
# =====================================================

st.markdown(
    '<div class="section-title">📊 Key Performance Indicators</div>',
    unsafe_allow_html=True
)

population = get_total(data, "Population")
workers = get_total(data, "Workers")
internet = get_total(data, "Households_with_Internet")
computers = get_total(data, "Households_with_Computer")

avg_literacy = (
    data["literacy"].mean()
    if "literacy" in data.columns else 0
)

avg_sex_ratio = (
    data["sex_ratio"].mean()
    if "sex_ratio" in data.columns else 0
)

k1, k2, k3 = st.columns(3)

with k1:
    metric_card("👥", "TOTAL POPULATION", f"{population:,.0f}")

with k2:
    metric_card("👷", "TOTAL WORKERS", f"{workers:,.0f}")

with k3:
    metric_card("📚", "AVG. DISTRICT LITERACY", f"{avg_literacy:.2f}%")

k4, k5, k6 = st.columns(3)

with k4:
    metric_card("⚖️", "AVG. DISTRICT SEX RATIO", f"{avg_sex_ratio:.0f}")

with k5:
    metric_card("🌐", "INTERNET HOUSEHOLDS", f"{internet:,.0f}")

with k6:
    metric_card("💻", "COMPUTER HOUSEHOLDS", f"{computers:,.0f}")


# =====================================================
# POPULATION ANALYSIS
# =====================================================

st.markdown(
    '<div class="section-title">👥 Population Overview</div>',
    unsafe_allow_html=True
)

if selected_state == "Overall India" and selected_district == "All Districts":

    pop_data = (
        data.groupby("State", as_index=False)["Population"]
        .sum()
        .nlargest(10, "Population")
    )

    category = "State"
    chart_title = "Top 10 States by Population"

else:

    pop_data = (
        data.groupby("District", as_index=False)["Population"]
        .sum()
        .nlargest(10, "Population")
    )

    category = "District"
    chart_title = "Top Districts by Population"


fig = px.bar(
    pop_data,
    x=category,
    y="Population",
    color="Population",
    color_continuous_scale="Blues",
    title=chart_title,
    text_auto=".2s"
)

fig.update_layout(coloraxis_showscale=False)

st.plotly_chart(style_chart(fig), use_container_width=True)


# =====================================================
# WORKFORCE ANALYSIS
# =====================================================

st.markdown(
    '<div class="section-title">👷 Workforce Analysis</div>',
    unsafe_allow_html=True
)

left, right = st.columns(2)

worker_columns = [
    "Male_Workers",
    "Female_Workers",
    "Agricultural_Workers",
    "Household_Workers"
]

available = [
    col for col in worker_columns if col in data.columns
]

with left:

    if available:

        worker_data = data[available].sum().reset_index()

        worker_data.columns = [
            "Worker Category",
            "Workers"
        ]

        fig = px.pie(
            worker_data,
            names="Worker Category",
            values="Workers",
            hole=0.55,
            title="Worker Category Distribution"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )


with right:

    if all(
        col in data.columns
        for col in ["Male_Workers", "Female_Workers"]
    ):

        gender_data = pd.DataFrame({
            "Category": ["Male Workers", "Female Workers"],
            "Workers": [
                get_total(data, "Male_Workers"),
                get_total(data, "Female_Workers")
            ]
        })

        fig = px.bar(
            gender_data,
            x="Category",
            y="Workers",
            color="Category",
            title="Male vs Female Workers",
            text_auto=".2s"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )


# =====================================================
# SOCIAL INDICATORS
# =====================================================

st.markdown(
    '<div class="section-title">📚 Social Indicators</div>',
    unsafe_allow_html=True
)

left, right = st.columns(2)

with left:

    if "literacy" in data.columns:

        chart_data = data.nlargest(10, "literacy")

        fig = px.bar(
            chart_data,
            x="District",
            y="literacy",
            color="literacy",
            title="Top 10 Districts by Literacy",
            color_continuous_scale="Greens"
        )

        fig.update_layout(coloraxis_showscale=False)

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )


with right:

    if "sex_ratio" in data.columns:

        chart_data = data.nlargest(10, "sex_ratio")

        fig = px.bar(
            chart_data,
            x="District",
            y="sex_ratio",
            color="sex_ratio",
            title="Top 10 Districts by Sex Ratio",
            color_continuous_scale="Purples"
        )

        fig.update_layout(coloraxis_showscale=False)

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )


# =====================================================
# HOUSEHOLD ANALYSIS
# =====================================================

st.markdown(
    '<div class="section-title">🏠 Household Analysis</div>',
    unsafe_allow_html=True
)

left, right = st.columns(2)

with left:

    cols = [
        "Rural_Households",
        "Urban_Households"
    ]

    available = [c for c in cols if c in data.columns]

    if available:

        household_data = data[available].sum().reset_index()

        household_data.columns = [
            "Household Type",
            "Households"
        ]

        fig = px.pie(
            household_data,
            names="Household Type",
            values="Households",
            hole=0.5,
            title="Rural vs Urban Households"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )


with right:

    cols = [
        "Households_with_Bicycle",
        "Households_with_Car_Jeep_Van"
    ]

    available = [c for c in cols if c in data.columns]

    if available:

        vehicle_data = data[available].sum().reset_index()

        vehicle_data.columns = [
            "Vehicle Type",
            "Households"
        ]

        fig = px.bar(
            vehicle_data,
            x="Vehicle Type",
            y="Households",
            color="Vehicle Type",
            title="Household Vehicle Ownership",
            text_auto=".2s"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )


# =====================================================
# EDUCATION ANALYSIS
# =====================================================

st.markdown(
    '<div class="section-title">🎓 Education Analysis</div>',
    unsafe_allow_html=True
)

education_cols = [
    "Primary_Education",
    "Secondary_Education",
    "Higher_Education"
]

available = [
    c for c in education_cols if c in data.columns
]

if available:

    education_data = data[available].sum().reset_index()

    education_data.columns = [
        "Education Level",
        "Total"
    ]

    fig = px.bar(
        education_data,
        x="Education Level",
        y="Total",
        color="Education Level",
        title="Education Level Distribution",
        text_auto=".2s"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )


# =====================================================
# DIGITAL INDIA ANALYSIS
# =====================================================

st.markdown(
    '<div class="section-title">💻 Digital India Analysis</div>',
    unsafe_allow_html=True
)

digital_cols = [
    "Households_with_Internet",
    "Households_with_Computer"
]

available = [
    c for c in digital_cols if c in data.columns
]

if available:

    digital_data = data[available].sum().reset_index()

    digital_data.columns = [
        "Digital Facility",
        "Households"
    ]

    fig = px.bar(
        digital_data,
        x="Digital Facility",
        y="Households",
        color="Digital Facility",
        title="Internet & Computer Households",
        text_auto=".2s"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )


# =====================================================
# GEOGRAPHIC INSIGHTS
# =====================================================

st.markdown(
    '<div class="section-title">🗺️ Geographic Insights & District Explorer</div>',
    unsafe_allow_html=True
)

map_columns = [
    "Latitude",
    "Longitude",
    "District",
    "Population",
    "State"
]

if all(col in data.columns for col in map_columns):

    map_data = data.dropna(
        subset=["Latitude", "Longitude", "Population"]
    ).copy()

    map_data = map_data[
        map_data["Latitude"].between(6, 38)
        & map_data["Longitude"].between(68, 98)
        & (map_data["Population"] > 0)
    ]

    if not map_data.empty:

        g1, g2, g3 = st.columns(3)

        g1.metric(
            "Mapped Districts",
            f"{map_data['District'].nunique():,}"
        )

        g2.metric(
            "States Covered",
            f"{map_data['State'].nunique():,}"
        )

        g3.metric(
            "Mapped Population",
            f"{map_data['Population'].sum():,.0f}"
        )

        st.info(
            "Explore the district markers. Hover over any marker to see its population and state."
        )

        fig = px.scatter_map(
            map_data,
            lat="Latitude",
            lon="Longitude",
            color="Population",
            size="Population",
            hover_name="District",
            hover_data={
                "State": True,
                "Population": ":,",
                "Latitude": False,
                "Longitude": False
            },
            color_continuous_scale="Viridis",
            size_max=22,
            zoom=3.2,
            center={
                "lat": 22.5,
                "lon": 82.5
            },
            map_style="carto-positron",
            title="India District-wise Population Distribution"
        )

        fig.update_layout(
            height=650,
            margin=dict(l=5, r=5, t=65, b=5),
            title_font=dict(
                size=20,
                color="#2563EB"
            ),
            font=dict(
                color="#1D4ED8"
            ),
            coloraxis_colorbar=dict(
                title="Population",
                tickformat="~s"
            )
        )

        fig.update_traces(
            marker=dict(opacity=0.80)
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"scrollZoom": True}
        )

        st.markdown("### 📍 District Information")

        selected_map_district = st.selectbox(
            "Explore a District",
            sorted(map_data["District"].unique())
        )

        district_info = map_data[
            map_data["District"] == selected_map_district
        ]

        if not district_info.empty:

            district = district_info.iloc[0]

            a, b, c = st.columns(3)

            a.metric(
                "District",
                district["District"]
            )

            b.metric(
                "State",
                district["State"]
            )

            c.metric(
                "Population",
                f"{district['Population']:,.0f}"
            )

    else:

        st.warning("No valid geographic records available.")

else:

    st.warning(
        "Required geographic columns are missing from your dataset."
    )


# =====================================================
# DATA EXPLORER
# =====================================================

st.markdown(
    '<div class="section-title">📋 District Data Explorer</div>',
    unsafe_allow_html=True
)

st.dataframe(
    data,
    use_container_width=True,
    hide_index=True
)

csv_data = data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Dataset",
    data=csv_data,
    file_name="India_Insights_Data.csv",
    mime="text/csv"
)


# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<hr>
<div style="
text-align:center;
color:#64748B;
padding:20px;
line-height:2;
">
<b style="color:#1D4ED8;">INDIA INSIGHTS DASHBOARD</b><br>
Built using Python | Pandas | Plotly | Streamlit<br>
Census 2011 Data Visualization Project
</div>
""", unsafe_allow_html=True)
