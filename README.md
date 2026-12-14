# QuakeHistory & Disaster Risk Explorer

<br>

![QuakeHistory Dashboard Screenshot](./screen%201.png)

<br>

An interactive geospatial dashboard built with Python, Streamlit, and Plotly to explore historical and recent earthquakes using live data from the USGS Earthquake Catalog API.

## What is this project?

Understanding where earthquakes happen most frequently, how deep they are, and how strong they get over time helps civil engineers and planners design safer structures in active seismic zones (like Turkey and the Middle East).

This app connects directly to the free **USGS Earthquake API** (no API key required), lets users filter events by region, year range, and Richter magnitude, and visualizes everything on an interactive map and charts alongside key seismic building safety guidelines.

## Main Features

- **Region Presets:** Quick focus on *Turkey & East Med*, *Middle East & Egypt*, or *Worldwide*.
- **Easy Filters:** Filter by year range (`2000–2026`) and minimum magnitude (`2.5–7.5`).
- **Interactive Map (`px.scatter_map`):** Displays earthquake epicenters sized and colored by magnitude, with hover details for location, depth, and date.
- **Trend & Risk Analysis:** Yearly earthquake frequency bar chart + Top 10 strongest recorded events table.
- **Structural Safety Summary:** Practical seismic engineering guidelines for safer building design in high-risk areas.

## Project Structure

```text
quake-risk-explorer/
│
├── app.py              # Streamlit UI, USGS API query, Plotly map & charts, safety notes
├── requirements.txt    # Required Python packages
└── README.md           # Project documentation
```

## How to run it

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the Streamlit app:
```bash
streamlit run app.py
```