import requests
import streamlit as st

PLACES = {
    "Bengaluru": (12.9716, 77.5946),
    "Kolar": (13.1357, 78.1294),
    "Chikkaballapur": (13.4355, 77.7315),
    "Tumakuru": (13.3392, 77.1140),
    "Ramanagara": (12.7159, 77.2815),
    "Hassan": (13.0068, 76.1004),
    "Mysuru": (12.2958, 76.6394),
    "Belagavi": (15.8497, 74.4977),
    "Dharwad": (15.4589, 75.0078),
    "Custom location": None,
}

ICONS = {"High": "🔴", "Medium": "🟠", "Low": "🟢"}

RULES = [
    ("Late blight", ["Potato___Late_blight", "Tomato___Late_blight"],
     lambda t, h, r, wet: 10 <= t <= 24 and (h >= 85 or wet >= 20),
     lambda t, h, r, wet: 10 <= t <= 26 and (h >= 75 or r >= 5),
     "cool, humid, wet weather"),
    ("Early blight", ["Potato___Early_blight", "Tomato___Early_blight"],
     lambda t, h, r, wet: 24 <= t <= 30 and (h >= 80 or r >= 10),
     lambda t, h, r, wet: 20 <= t <= 32 and (h >= 65 or r >= 3),
     "warm, humid weather with rain or dew"),
    ("Target spot", ["Tomato___Target_Spot"],
     lambda t, h, r, wet: 24 <= t <= 30 and (h >= 80 or wet >= 20),
     lambda t, h, r, wet: 20 <= t <= 32 and h >= 70,
     "warm weather with long wet-leaf periods"),
    ("Bacterial spot", ["Pepper,_bell___Bacterial_spot", "Tomato___Bacterial_spot"],
     lambda t, h, r, wet: t >= 24 and r >= 10,
     lambda t, h, r, wet: t >= 20 and r >= 3,
     "warm, rainy weather"),
    ("Septoria leaf spot", ["Tomato___Septoria_leaf_spot"],
     lambda t, h, r, wet: 20 <= t <= 27 and r >= 10 and h >= 80,
     lambda t, h, r, wet: 15 <= t <= 28 and r >= 3,
     "mild, rainy, humid weather"),
    ("Leaf mold", ["Tomato___Leaf_Mold"],
     lambda t, h, r, wet: 21 <= t <= 27 and h >= 85,
     lambda t, h, r, wet: 18 <= t <= 30 and h >= 80,
     "very high humidity"),
    ("Spider mites", ["Tomato___Spider_mites Two-spotted_spider_mite"],
     lambda t, h, r, wet: t >= 30 and h < 50 and r < 2,
     lambda t, h, r, wet: t >= 27 and h < 60 and r < 5,
     "hot, dry, dusty weather"),
    ("Leaf curl virus (whiteflies)", ["Tomato___Tomato_Yellow_Leaf_Curl_Virus"],
     lambda t, h, r, wet: t >= 28 and r < 5,
     lambda t, h, r, wet: t >= 25 and r < 10,
     "warm, dry weather that helps whiteflies"),
]


@st.cache_data(ttl=1800)
def _fetch(lat, lon):
    params = {
        "latitude": lat,
        "longitude": lon,
        "current_weather": "true",
        "hourly": "temperature_2m,relative_humidity_2m,precipitation",
        "past_days": 3,
        "forecast_days": 1,
        "timezone": "auto",
    }
    r = requests.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=10)
    r.raise_for_status()
    data = r.json()
    h = data["hourly"]
    times = h["time"]
    now = data.get("current_weather", {}).get("time", "")[:13]
    idx = next((i for i, t in enumerate(times) if t[:13] == now), 71)
    end = idx + 1
    start = max(0, end - 72)
    temps = [v for v in h["temperature_2m"][start:end] if v is not None]
    hums = [v for v in h["relative_humidity_2m"][start:end] if v is not None]
    rain = [v for v in h["precipitation"][start:end] if v is not None]
    if not temps or not hums:
        raise ValueError("Weather response did not contain enough hourly data.")
    return {
        "temp_now": temps[-1],
        "hum_now": hums[-1],
        "temp_avg": sum(temps) / len(temps),
        "hum_avg": sum(hums) / len(hums),
        "rain_72h": sum(rain),
        "wet_hours": sum(1 for v in hums if v >= 90),
    }


def load(lat, lon):
    """Weather for a place, or None if it could not be loaded."""
    try:
        return _fetch(lat, lon)
    except Exception:
        return None


def pick_location():
    place = st.sidebar.selectbox("Location", list(PLACES))
    if PLACES[place] is None:
        lat = st.sidebar.number_input("Latitude", value=12.9716, format="%.4f")
        lon = st.sidebar.number_input("Longitude", value=77.5946, format="%.4f")
        place = "your location"
    else:
        lat, lon = PLACES[place]
    return place, lat, lon


def all_risks(w):
    args = (w["temp_avg"], w["hum_avg"], w["rain_72h"], w["wet_hours"])
    out = []
    for name, classes, high, med, why in RULES:
        level = "High" if high(*args) else "Medium" if med(*args) else "Low"
        out.append((name, classes, level, why))
    return out


def show_weather(w, place):
    st.subheader(f"Weather: {place}")
    if not w:
        st.info("Weather could not be loaded (check your internet). The rest of the app still works.")
        return
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Temperature", f"{w['temp_now']:.0f} °C")
    c2.metric("Humidity", f"{w['hum_now']:.0f}%")
    c3.metric("Rain, 3 days", f"{w['rain_72h']:.0f} mm")
    c4.metric("Humid hours", f"{w['wet_hours']} h")
    st.caption("Humid hours = hours above 90% humidity in the last 3 days. Data: Open-Meteo.")


def show_risks(w, prefix):
    if not w:
        return
    order = {"High": 0, "Medium": 1, "Low": 2}
    rows = [r for r in all_risks(w) if any(c.startswith(prefix) for c in r[1])]
    rows.sort(key=lambda r: order[r[2]])
    with st.expander("Disease risk from recent weather", expanded=True):
        for name, classes, level, why in rows:
            extra = f" (favoured by {why})" if level != "Low" else ""
            st.markdown(f"{ICONS[level]} **{name}**: {level}{extra}")
        st.caption("A simple guide from the last 3 days of weather, not a forecast. Confirm with your agriculture officer.")


def show_hint(w, class_name):
    if not w or "healthy" in class_name:
        return
    for name, classes, level, why in all_risks(w):
        if class_name in classes:
            if level in ("High", "Medium"):
                st.warning(f"Weather check: recent weather gives a {level.lower()} risk of {name.lower()} ({why}). Watch nearby plants closely.")
            else:
                st.caption(f"Weather check: recent weather is not especially favourable for {name.lower()}.")
            return
