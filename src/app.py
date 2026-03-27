import json
import pydeck as pdk
import streamlit as st

st.set_page_config(page_title="Adventure Tour Map", layout="wide", page_icon="🏔️")

# ── Load cached route ──────────────────────────────────────────────────────────
with open("src/data/route_cache.json") as f:
    route_data = json.load(f)

ROUTE_COORDS = route_data["coordinates"]
ROUTE_META   = route_data["meta"]

# ── Tour Metadata ──────────────────────────────────────────────────────────────
TOUR = {
    "name":           "Queenstown Adventure Circuit",
    "region":         "Otago, New Zealand",
    "duration":       "4 Days",
    "distance":       f"{ROUTE_META['distance_km']} km",
    "driving_time":   f"{ROUTE_META['duration_min'] // 60}h {ROUTE_META['duration_min'] % 60}m",
    "difficulty":     "Easy (self-drive)",
    "best_season":    "Oct – Apr",
    "description": (
        "A classic self-drive loop through the heart of New Zealand's adventure "
        "capital — connecting Queenstown, the gold-rush village of Arrowtown, "
        "the outdoor mecca of Wanaka, and the Lord of the Rings landscapes of Glenorchy."
    ),
}

# ── Points of Interest (real coordinates + verified Wikimedia images) ──────────
POIS = [
    {
        "name": "Queenstown", "caption": "", "photographer": "",
        "lat": -45.0312, "lon": 168.6626,
        "type": "Start / Finish", "stay": "Night 1 & 4", "col_height": 200,
        "color": [0, 220, 120, 230],
        "description": (
            "The adventure capital of the world. Bungy jumping, jet boats, "
            "gondola rides, and New Zealand's best restaurant scene."
        ),
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/e/e5/Queenstown_%26_Remarkable_Mountains.jpg",
    },
    {
        "name": "Arrowtown", "caption": "", "photographer": "",
        "lat": -44.9393, "lon": 168.8293,
        "type": "Day Trip", "stay": "Half day", "col_height": 150,
        "color": [255, 165, 30, 230],
        "description": (
            "A charming 19th-century gold rush village with tree-lined lanes, "
            "the Lakes District Museum, and legendary autumn foliage."
        ),
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/4/49/Autumn_in_Arrowtown%2C_New_Zealand.jpg",
    },
    {
        "name": "Wanaka", "caption": "", "photographer": "",
        "lat": -44.7015, "lon": 169.1418,
        "type": "Overnight Stop", "stay": "Night 2 & 3", "col_height": 170,
        "color": [30, 150, 255, 230],
        "description": (
            "Beside the pristine Lake Wanaka with the iconic lone willow tree. "
            "Gateway to Mt Aspiring National Park and world-class ski fields."
        ),
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/5/5a/Northern_part_of_Lake_Wanaka_with_surrounding_mountains%2C_New_Zealand.jpg",
    },
    {
        "name": "Glenorchy", "caption": "", "photographer": "",
        "lat": -44.8520, "lon": 168.3869,
        "type": "Scenic Drive", "stay": "Day trip", "col_height": 160,
        "color": [200, 80, 255, 230],
        "description": (
            "At the head of Lake Wakatipu, surrounded by jagged peaks. "
            "Filming location for Lord of the Rings and an adventure hub "
            "for rafting, horse trekking, and helicopter tours."
        ),
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/1/14/Glenorchy_at_the_Head_of_Lake_Wakatipu.jpg",
    },
]

# ── Photo locations (co-located near POIs for demo — real images) ──────────────
PHOTOS = [
    {
        "name": "", "type": "", "stay": "", "description": "", "col_height": 0,
        "caption": "The Remarkables at golden hour",
        "photographer": "Wikimedia Commons",
        "lat": -45.0380, "lon": 168.6720,
        "color": [255, 255, 255, 200],
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/e/e5/Queenstown_%26_Remarkable_Mountains.jpg",
    },
    {
        "name": "", "type": "", "stay": "", "description": "", "col_height": 0,
        "caption": "Autumn colours in Arrowtown",
        "photographer": "Wikimedia Commons",
        "lat": -44.9340, "lon": 168.8350,
        "color": [255, 255, 255, 200],
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/4/49/Autumn_in_Arrowtown%2C_New_Zealand.jpg",
    },
    {
        "name": "", "type": "", "stay": "", "description": "", "col_height": 0,
        "caption": "Lake Wanaka panorama",
        "photographer": "Wikimedia Commons",
        "lat": -44.7080, "lon": 169.1500,
        "color": [255, 255, 255, 200],
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/5/5a/Northern_part_of_Lake_Wanaka_with_surrounding_mountains%2C_New_Zealand.jpg",
    },
    {
        "name": "", "type": "", "stay": "", "description": "", "col_height": 0,
        "caption": "Glenorchy & Lake Wakatipu head",
        "photographer": "Wikimedia Commons",
        "lat": -44.8600, "lon": 168.3800,
        "color": [255, 255, 255, 200],
        "image_url": "https://upload.wikimedia.org/wikipedia/commons/1/14/Glenorchy_at_the_Head_of_Lake_Wakatipu.jpg",
    },
]

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("🏔️ Tour Details")
    st.subheader(TOUR["name"])
    st.caption(f"📍 {TOUR['region']}")
    st.markdown(TOUR["description"])
    st.divider()

    c1, c2 = st.columns(2)
    with c1:
        st.metric("Duration",     TOUR["duration"])
        st.metric("Distance",     TOUR["distance"])
        st.metric("Best Season",  TOUR["best_season"])
    with c2:
        st.metric("Drive Time",   TOUR["driving_time"])
        st.metric("Difficulty",   TOUR["difficulty"])

    st.divider()

        # ── Map style switcher ─────────────────────────────────────────────────────
    st.subheader("Map Style")
    map_style_choice = st.radio(
        "Style",
        options=["🌑 Dark", "🛰️ Satellite"],
        index=0,
        label_visibility="collapsed",
    )

    mapbox_token = None
    if map_style_choice == "🛰️ Satellite":
        mapbox_token = st.text_input(
            "Mapbox Token",
            type="password",
            placeholder="pk.ey…",
            help="Required for satellite imagery. Get a free token at mapbox.com",
        )
        if not mapbox_token:
            st.warning("Enter a Mapbox token to enable satellite view.")

    st.divider()

    st.subheader("Stops")
    for poi in POIS:
        st.markdown(f"**{poi['name']}** — {poi['stay']}")

    st.divider()
    st.subheader("Map Legend")
    st.markdown(
        "🟢 **Start / Finish**  \n"
        "🟠 **Day Trip**  \n"
        "🔵 **Overnight Stop**  \n"
        "🟣 **Scenic Drive**  \n"
        "⚪ **Photo Spot**  \n"
        "🟧 **Driving Route**"
    )
    st.divider()
    st.caption(
        "**Route:** Real Mapbox Directions data (cached)  \n"
        f"**Points:** {ROUTE_META['simplified_points']} / {ROUTE_META['original_points']} simplified  \n\n"
        "**Controls**  \nScroll — zoom  \nDrag — pan  \nCtrl+drag — rotate / tilt"
    )

# ── Main ───────────────────────────────────────────────────────────────────────
st.title(f"🗺️ {TOUR['name']}")
st.caption("Hover markers for details and photos · Ctrl+drag to tilt in 3D · Scroll to zoom")

# ── Layers ─────────────────────────────────────────────────────────────────────

# 1. Real driving route (from cached Mapbox Directions API)
route_layer = pdk.Layer(
    "PathLayer",
    data=[{"path": ROUTE_COORDS}],
    get_path="path",
    get_color=[255, 120, 30, 220],
    get_width=40,
    width_min_pixels=3,
    pickable=False,
)

# 2. POI stops as 3D extruded columns
poi_layer = pdk.Layer(
    "ColumnLayer",
    data=POIS,
    get_position=["lon", "lat"],
    get_elevation="col_height",
    elevation_scale=1,
    radius=500,
    get_fill_color="color",
    get_line_color=[255, 255, 255, 60],
    pickable=True,
    auto_highlight=True,
    extruded=True,
    coverage=1,
)

# 3. Photo markers (white outlined dots)
photo_layer = pdk.Layer(
    "ScatterplotLayer",
    data=PHOTOS,
    get_position=["lon", "lat"],
    get_fill_color=[255, 255, 255, 210],
    get_line_color=[80, 80, 80, 255],
    stroke=True,
    line_width_min_pixels=2,
    get_radius=100,
    radius_min_pixels=6,
    radius_max_pixels=16,
    pickable=True,
    auto_highlight=True,
)

# 4. Stop name labels
text_layer = pdk.Layer(
    "TextLayer",
    data=POIS,
    get_position=["lon", "lat"],
    get_text="name",
    get_size=15,
    get_color=[255, 255, 255, 240],
    get_pixel_offset=[0, -30],
    billboard=True,
    pickable=False,
)

# ── Tooltip ────────────────────────────────────────────────────────────────────
tooltip = {
    "html": """
        <div style="max-width:300px;font-family:system-ui,sans-serif;line-height:1.5">
            <b style="font-size:15px">{name}{caption}</b><br/>
            <span style="color:#aaa;font-size:12px">{type}{photographer} &nbsp; {stay}</span>
            <hr style="margin:6px 0;border:none;border-top:1px solid #444"/>
            <img src="{image_url}" width="280"
                 style="border-radius:6px;display:block;margin-bottom:8px;object-fit:cover;max-height:160px"/>
            <span style="font-size:13px;color:#ddd">{description}</span>
        </div>
    """,
    "style": {
        "backgroundColor": "#1a1a2e",
        "color": "#eee",
        "border": "1px solid #444",
        "borderRadius": "10px",
        "padding": "12px",
        "boxShadow": "0 4px 20px rgba(0,0,0,0.7)",
    },
}

# ── View ───────────────────────────────────────────────────────────────────────
view = pdk.ViewState(
    latitude=-44.85,
    longitude=168.76,
    zoom=9.5,
    pitch=50,
    bearing=10,
)

if map_style_choice == "🛰️ Satellite" and mapbox_token:
    map_style = "mapbox://styles/mapbox/satellite-streets-v12"
    api_keys  = {"mapbox": mapbox_token}
else:
    map_style = "https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json"
    api_keys  = {}

deck = pdk.Deck(
    layers=[route_layer, poi_layer, photo_layer, text_layer],
    initial_view_state=view,
    map_style=map_style,
    api_keys=api_keys or None,
    tooltip=tooltip,
)

st.pydeck_chart(deck, use_container_width=True, height=680)
