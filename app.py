import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Global Forest Area Dashboard",
    page_icon="🌳",
    layout="wide"
)

df = pd.read_csv("forest_area_cleaned.csv")

st.title("🌳 Global Forest Area Dashboard")
st.write("""
This dashboard analyses global forest area trends from 2014 to 2023 using World Bank data.
It allows users to compare countries and regions, explore trends over time, and identify changes in forest coverage.
""")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

analysis_type = st.sidebar.selectbox(
    "Select analysis type",
    ["Country", "Region"]
)

filtered_type_df = df[df["Type"] == analysis_type]

selected_places = st.sidebar.multiselect(
    f"Select {analysis_type.lower()} / countries",
    options=sorted(filtered_type_df["Country"].unique()),
    default=sorted(filtered_type_df["Country"].unique())[:3]
)

year_range = st.sidebar.slider(
    "Select year range",
    min_value=int(df["Year"].min()),
    max_value=int(df["Year"].max()),
    value=(2014, 2023)
)

filtered_df = filtered_type_df[
    (filtered_type_df["Country"].isin(selected_places)) &
    (filtered_type_df["Year"] >= year_range[0]) &
    (filtered_type_df["Year"] <= year_range[1])
]

# KPI cards
st.subheader("Key Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Selected Items", len(selected_places))

with col2:
    st.metric("Start Year", year_range[0])

with col3:
    st.metric("End Year", year_range[1])

# Line chart
st.subheader("Forest Area Trend Over Time")

fig_line = px.line(
    filtered_df,
    x="Year",
    y="Forest_Area_Percentage",
    color="Country",
    markers=True,
    title="Forest Area (% of Land Area) Over Time"
)

st.plotly_chart(fig_line, use_container_width=True)

# Ranking chart
st.subheader("Top 10 Forest Area Ranking")

selected_year = st.selectbox(
    "Select year for ranking",
    options=sorted(filtered_type_df["Year"].unique(), reverse=True)
)

ranking_df = filtered_type_df[filtered_type_df["Year"] == selected_year]
ranking_df = ranking_df.sort_values(by="Forest_Area_Percentage", ascending=False).head(10)

fig_bar = px.bar(
    ranking_df,
    x="Country",
    y="Forest_Area_Percentage",
    title=f"Top 10 {analysis_type}s by Forest Area in {selected_year}",
    text_auto=".2f"
)

st.plotly_chart(fig_bar, use_container_width=True)

# Change analysis
st.subheader("Forest Area Change Analysis")

change_df = filtered_type_df[filtered_type_df["Year"].isin([year_range[0], year_range[1]])]

pivot_df = change_df.pivot_table(
    index="Country",
    columns="Year",
    values="Forest_Area_Percentage"
).dropna()

pivot_df["Change"] = pivot_df[year_range[1]] - pivot_df[year_range[0]]
pivot_df = pivot_df.reset_index()

change_selected = pivot_df[pivot_df["Country"].isin(selected_places)]

fig_change = px.bar(
    change_selected,
    x="Country",
    y="Change",
    title=f"Change in Forest Area from {year_range[0]} to {year_range[1]}",
    text_auto=".2f"
)

st.plotly_chart(fig_change, use_container_width=True)

# Insights
st.subheader("Key Insights")

if not change_selected.empty:
    for _, row in change_selected.iterrows():
        if row["Change"] > 0:
            st.success(f"{row['Country']} increased forest area by {row['Change']:.2f}% from {year_range[0]} to {year_range[1]}.")
        elif row["Change"] < 0:
            st.warning(f"{row['Country']} decreased forest area by {abs(row['Change']):.2f}% from {year_range[0]} to {year_range[1]}.")
        else:
            st.info(f"{row['Country']} showed no major change from {year_range[0]} to {year_range[1]}.")
else:
    st.info("Please select at least one country or region to view insights.")

# Data table
st.subheader("Filtered Dataset")
st.dataframe(filtered_df)