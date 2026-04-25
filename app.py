import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

st.set_page_config(page_title="Elite BI Dashboard", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv(
        "zomato.csv",
        encoding="latin1",
        sep=",",
        engine="python"
    )
    df.columns = df.columns.str.strip()
    return df

# ---------------- LOAD + CLEAN ----------------

df = load_data()

# India only (single source of truth)
df = df[df["Country Code"] == 1]

# Simplify cuisines for filtering
df["Cuisines"] = df["Cuisines"].str.split(",").str[0]

# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.header("Advanced Filters")

top_cities = df["City"].value_counts().head(10).index
city = st.sidebar.multiselect(
    "Select City",
    top_cities,
    default=top_cities
)

top_cuisines = df["Cuisines"].value_counts().head(10).index
cuisine = st.sidebar.multiselect(
    "Select Cuisine",
    top_cuisines,
    default=top_cuisines
)

min_cost = int(df["Average Cost for two"].min())
max_cost = int(df["Average Cost for two"].max())

cost_range = st.sidebar.slider(
    "Average Cost for Two",
    min_cost,
    max_cost,
    (min_cost, max_cost)
)

rating_range = st.sidebar.slider(
    "Aggregate Rating",
    float(df["Aggregate rating"].min()),
    float(df["Aggregate rating"].max()),
    (
        float(df["Aggregate rating"].min()),
        float(df["Aggregate rating"].max())
    )
)

delivery = st.sidebar.multiselect(
    "Has Online Delivery",
    df["Has Online delivery"].dropna().unique(),
    default=df["Has Online delivery"].dropna().unique()
)

filtered = df[
    (df["City"].isin(city)) &
    (df["Cuisines"].isin(cuisine)) &
    (df["Average Cost for two"].between(cost_range[0], cost_range[1])) &
    (df["Aggregate rating"].between(rating_range[0], rating_range[1])) &
    (df["Has Online delivery"].isin(delivery))
]

# ---------------- HEADER ----------------

st.title("🚀 Zomato Restaurant Insights Dashboard")
st.caption("Industry-level dashboard | Streamlit + Data Analytics")

# ---------------- KPI CARDS ----------------

st.subheader("📌 Key Metrics")

col1,col2,col3,col4,col5 = st.columns(5)

total_restaurants = len(filtered)
col1.metric("Restaurants", total_restaurants)

current_rating = filtered[
    filtered["Aggregate rating"] > 0
]["Aggregate rating"].mean()

overall_rating = df[
    df["Aggregate rating"] > 0
]["Aggregate rating"].mean()

growth = ((current_rating-overall_rating)/overall_rating)*100 if overall_rating!=0 else 0

col2.metric(
    "Avg Rating",
    f"{current_rating:.2f}",
    f"{growth:.2f}%"
)

avg_cost = filtered["Average Cost for two"].mean()
col3.metric("Avg Cost", f"{avg_cost:.0f}")

votes = filtered["Votes"].sum()
col4.metric("Total Votes", f"{votes:,}")

online_pct=((filtered["Has Online delivery"]=="Yes").mean())*100
col5.metric("Online Delivery %", f"{online_pct:.1f}%")

st.markdown("---")

# ---------------- TABS ----------------

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview",
    "⭐ Ratings Analysis",
    "🍽 Cuisine & Delivery",
    "🔥 Correlation",
    "📁 Data"
])

# ---------------- TAB 1 ----------------

with tab1:
    st.subheader("Top 10 Cities by Number of Restaurants")

    h = df["City"].value_counts().head(10)

    fig, ax = plt.subplots(figsize=(12,7))

    sns.barplot(
        x=h.values,
        y=h.index,
        palette="viridis",
        ax=ax
    )

    ax.set_xscale("log")
    ax.set_title("Top 10 Cities by Number of Restaurants (Log Scale)")
    ax.set_xlabel("Number of Restaurants (Logarithmic)")
    ax.set_ylabel("City")

    for i,v in enumerate(h.values):
        ax.text(v,i,f" {v}",va="center")

    st.pyplot(fig)

# ---------------- TAB 2 ----------------

with tab2:
    st.subheader("Ratings Analysis")

    fig, ax = plt.subplots(figsize=(10,6))

    sns.histplot(
        df[df["Aggregate rating"] > 0]["Aggregate rating"],
    bins=20,
    kde=True,
    ax=ax
    )

    ax.set_title("Distribution of Ratings")
    st.pyplot(fig)

    top_10_cities=(
        df.groupby("City")["Aggregate rating"]
        .mean()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(10,6))

    sns.barplot(
        data=top_10_cities,
        x="Aggregate rating",
        y="City",
        palette="magma",
        ax=ax
    )

    ax.set_xlim(0,5)
    ax.set_title("Top 10 Best Rated Cities")

    st.pyplot(fig)

# ---------------- TAB 3 ----------------

with tab3:
    st.subheader("Cuisine & Delivery")

    col1,col2 = st.columns(2)

    # dynamic counts from data (no hardcoding)
    online_counts = df["Has Online delivery"].value_counts()
    booking_counts = df["Has Table booking"].value_counts()

    with col1:
        fig, ax = plt.subplots(figsize=(6,6))

        ax.pie(
            online_counts.values,
            labels=online_counts.index,
            colors=["#8e44ad", "#bdc3c7"],
            autopct="%1.1f%%",
            wedgeprops={"linewidth":3,"edgecolor":"white"}
        )

        ax.set_title("Online Delivery")
        st.pyplot(fig)

    with col2:
        fig, ax = plt.subplots(figsize=(6,6))

        ax.pie(
            booking_counts.values,
            labels=booking_counts.index,
            colors=["#CEC9D4", "#915883"],
            autopct="%1.1f%%",
            wedgeprops={"linewidth":3,"edgecolor":"white"}
        )

        ax.set_title("Table Booking")
        st.pyplot(fig)

# ---------------- TAB 4 ----------------

with tab4:
    st.subheader("Correlation Analysis")

    fig, ax = plt.subplots(figsize=(10,6))

    sns.scatterplot(
        x="Average Cost for two",
        y="Aggregate rating",
        data=df,
        alpha=0.3,
        color="orange",
        ax=ax
    )

    ax.grid(True,linestyle=":",alpha=0.6)
    ax.set_title("Cost for Two vs Aggregate Rating")

    st.pyplot(fig)

    fig, ax = plt.subplots(figsize=(8,6))

    corr=df[[
        "Average Cost for two",
        "Aggregate rating",
        "Votes",
        "Price range"
    ]].corr()

    sns.heatmap(
        corr,
        annot=True,
        cmap="coolwarm",
        ax=ax
    )

    ax.set_title("Correlation Heatmap")

    st.pyplot(fig)

# ---------------- TAB 5 ----------------

with tab5:
    st.subheader("Data Explorer")

    st.write(f"Rows: {df.shape[0]}")
    st.write(f"Columns: {df.shape[1]}")

    st.dataframe(filtered)

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "⬇ Download Data",
        csv,
        "zomato.csv"
    )

# ---------------- FOOTER ----------------

st.markdown("---")
st.caption("🚀 Built by Hena Agarwal | Elite BI Project")



# py -m streamlit run app.py 


























