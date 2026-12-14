import io
import requests
import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(page_title="QuakeHistory Explorer", layout="wide")

st.title("QuakeHistory & Disaster Risk Explorer")
st.write("Explore historical earthquakes using live USGS data, with focus on Turkey, Middle East, and worldwide seismic zones.")


# sidebar filters
st.sidebar.header("Search Filters")

region=st.sidebar.selectbox(
    "Select Region",
    ["Turkey & East Med", "Middle East & Egypt", "Worldwide"]
)

yr_range = st.sidebar.slider("Year Range", 2000, 2026, (2015, 2026))
min_mag = st.sidebar.slider("Minimum Magnitude (Richter)", 2.5, 7.5, 4.5, step=0.5)


# region coordinates + default map center
region_boxes = {
    "Turkey & East Med": {
        "minlat": 34.0, "maxlat": 43.0, "minlon": 25.0, "maxlon": 46.0,
        "center": {"lat": 38.9, "lon": 35.2}, "zoom": 4.5
    },
    "Middle East & Egypt": {
        "minlat": 12.0, "maxlat": 38.0, "minlon": 24.0, "maxlon": 60.0,
        "center": {"lat": 27.0, "lon": 39.0}, "zoom": 3.5
    },
    "Worldwide": {
        "minlat": None, "maxlat": None, "minlon": None, "maxlon": None,
        "center": {"lat": 20.0, "lon": 15.0}, "zoom": 1.3
    }
}


@st.cache_data(ttl=3600)
def get_quakes(reg_name, start_yr, end_yr, mag_min):
    # USGS public API (free, no key needed, max 20000 rows)
    url = "https://earthquake.usgs.gov/fdsnws/event/1/query"

    params = {
        "format": "csv",
        "starttime": f"{start_yr}-01-01",
        "endtime": f"{end_yr}-12-31",
        "minmagnitude": mag_min,
        "limit": 10000
    }

    box = region_boxes[reg_name]
    if box["minlat"] is not None:
        params["minlatitude"] = box["minlat"]
        params["maxlatitude"] = box["maxlat"]
        params["minlongitude"] = box["minlon"]
        params["maxlongitude"] = box["maxlon"]

    r = requests.get(url, params=params, timeout=20)
    if r.status_code != 200 or not r.text.strip():
        return pd.DataFrame()

    data = pd.read_csv(io.StringIO(r.text))
    return data


with st.spinner("Loading earthquake data from USGS..."):
    try:
        df = get_quakes(region, yr_range[0], yr_range[1], min_mag)
    except Exception as e:
        st.error(f"Could not connect to USGS API: {e}")
        st.stop()


if df.empty:
    st.warning("No earthquakes found for these filters. Try lowering the minimum magnitude or widening the years.")
    st.stop()


# clean date & avoid negative size error in plotly
df["time"] = pd.to_datetime(df["time"], errors="coerce")
df["year"] = df["time"].dt.year
df["date_str"] = df["time"].dt.strftime("%Y-%m-%d %H:%M")
df = df[df["mag"] > 0].copy()
df["mag_size"] = df["mag"] ** 2  # makes big quakes stand out more on map


# quick stats
c1, c2, c3 = st.columns(3)
c1.metric("Total Earthquakes", len(df))
c2.metric("Strongest Magnitude", f"{df['mag'].max():.1f}")
c3.metric("Average Depth (km)", f"{df['depth'].mean():.1f} km")


# interactive map
st.subheader(f"Earthquake Map - {region}")

box_info = region_boxes[region]
fig_map = px.scatter_map(
    df,
    lat="latitude",
    lon="longitude",
    color="mag",
    size="mag_size",
    size_max=18,
    hover_name="place",
    hover_data={
        "mag": True,
        "depth": ":.1f",
        "date_str": True,
        "latitude": False,
        "longitude": False,
        "mag_size": False
    },
    color_continuous_scale="YlOrRd",
    zoom=box_info["zoom"],
    center=box_info["center"],
    map_style="open-street-map",
    height=500
)
fig_map.update_layout(margin={"r": 0, "t": 0, "l": 0, "b": 0})
st.plotly_chart(fig_map, use_container_width=True)


# charts section
col1, col2 = st.columns(2)

with col1:
    st.subheader("Earthquakes Over the Years")
    yearly = df.groupby("year").size().reset_index(name="count")
    fig_yr = px.bar(yearly, x="year", y="count", labels={"year": "Year", "count": "Number of Quakes"})
    st.plotly_chart(fig_yr, use_container_width=True)

with col2:
    st.subheader("Top 10 Strongest Quakes")
    top10 = df.sort_values("mag", ascending=False).head(10)[["date_str", "place", "mag", "depth"]]
    top10.columns = ["Date", "Location", "Magnitude", "Depth (km)"]
    st.dataframe(top10, hide_index=True, use_container_width=True)


# civil engineering safety notes
st.write("---")
st.subheader("Structural Safety Guidelines for High-Risk Seismic Zones")

with st.expander("Click to view key engineering & building safety practices", expanded=True):
    st.markdown("""
    - **Avoid Soft Stories:** Do not leave the ground floor completely open without enough shear walls (common cause of collapse in seismic zones).
    - **Shear Walls & Bracing:** Use properly distributed reinforced concrete shear walls to resist lateral earthquake forces.
    - **Ductile Detailing (Stirrups):** Place tight, closed stirrups (135-degree hooks) especially at beam-column joints so concrete doesn't fail suddenly.
    - **Soil Investigation:** Always test soil bearing capacity and liquefaction risk before choosing shallow vs. pile foundations.
    - **Non-Structural Elements:** Anchor masonry infill walls, water tanks, and heavy facades so they don't fall during shaking.
    """)