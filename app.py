import json
import os

import numpy as np
import torch
import torch.nn as nn
import streamlit as st
from matplotlib import colormaps
from PIL import Image, ImageOps
from torchvision import models, transforms

import art
import weather

st.set_page_config(page_title="LeafDoc AI | Intelligent Crop Health", page_icon="🌿", layout="wide", initial_sidebar_state="collapsed")

st.markdown(
    """
<style>
.block-container {padding-top: 3.5rem; max-width: 1120px;}
@keyframes flow {0% {background-position: 0% 50%;} 50% {background-position: 100% 50%;} 100% {background-position: 0% 50%;}}
@keyframes rise {from {opacity: 0; transform: translateY(18px);} to {opacity: 1; transform: translateY(0);}}
@keyframes float {0%, 100% {transform: translateY(0) rotate(-8deg);} 50% {transform: translateY(-16px) rotate(12deg);}}
@keyframes grow {from {width: 0;}}
@keyframes pulse {0%, 100% {transform: scale(1);} 50% {transform: scale(1.15);}}

.hero {position: relative; overflow: hidden; padding: 34px 32px; border-radius: 22px; margin-bottom: 20px;
 background: linear-gradient(120deg, #0F3D14, #2E7D32, #66BB6A, #1B5E20); background-size: 300% 300%;
 animation: flow 10s ease infinite, rise 0.7s ease both; box-shadow: 0 12px 30px rgba(27,94,32,0.28);}
.hero .hero-title {color: #FFFFFF !important; font-size: 2.4rem; font-weight: 800;}
.hero .hero-sub {color: #FFFFFF !important; margin: 6px 0 16px 0; font-size: 1.08rem;}
.hero .chip {display: inline-block; background: rgba(255,255,255,0.18); border: 1px solid rgba(255,255,255,0.3);
 color: #FFFFFF !important; padding: 6px 14px; border-radius: 999px; margin: 0 8px 6px 0; font-size: 0.87rem; transition: all 0.25s;}
.hero .chip:hover {background: rgba(255,255,255,0.35); transform: translateY(-3px);}
.hero .leaf {position: absolute; opacity: 0.35; animation: float 5s ease-in-out infinite; pointer-events: none;}
.leaf1 {right: 40px; top: 24px; font-size: 4rem;}
.leaf2 {right: 150px; bottom: 18px; font-size: 2.4rem; animation-delay: 1.2s !important;}
.leaf3 {right: 260px; top: 30px; font-size: 1.6rem; animation-delay: 2.4s !important;}

.steps {display: flex; gap: 14px; flex-wrap: wrap; margin-top: 8px;}
.step {flex: 1; min-width: 180px; background: #FFFFFF; border: 1px solid #DDEBD9; border-radius: 16px; padding: 18px;
 text-align: center; animation: rise 0.7s ease both; transition: transform 0.25s, box-shadow 0.25s;}
.step:nth-child(2) {animation-delay: 0.15s;}
.step:nth-child(3) {animation-delay: 0.3s;}
.step:hover {transform: translateY(-6px); box-shadow: 0 12px 24px rgba(46,125,50,0.18);}
.step .icon {font-size: 2.2rem;}
.step .name {font-weight: 700; color: #1B5E20; margin: 6px 0 2px 0;}
.step .desc {font-size: 0.88rem; color: #4A5D4B;}

.card {display: flex; gap: 14px; align-items: flex-start; border-radius: 16px; padding: 18px; border-left: 6px solid;
 margin-bottom: 14px; animation: rise 0.6s ease both; box-shadow: 0 8px 20px rgba(0,0,0,0.07);}
.card .card-icon {font-size: 2rem; animation: pulse 2s ease-in-out infinite;}
.card .card-title {font-size: 1.2rem; font-weight: 800; margin-bottom: 4px;}
.card .card-text {font-size: 0.95rem;}
.card-good {background: #E8F5E9; border-color: #2E7D32; color: #1B5E20;}
.card-bad {background: #FDECEA; border-color: #C62828; color: #7F1D1D;}
.card-warn {background: #FFF8E1; border-color: #F9A825; color: #6B4E00;}

.bar-row {margin: 10px 0; animation: rise 0.6s ease both;}
.bar-label {display: flex; justify-content: space-between; gap: 10px; font-size: 0.93rem; margin-bottom: 4px;}
.bar-track {height: 12px; background: #DCEBD8; border-radius: 999px; overflow: hidden;}
.bar-fill {height: 100%; border-radius: 999px; background: linear-gradient(90deg, #2E7D32, #8BC34A); animation: grow 1.2s ease both;}
.bar-fill.low {background: linear-gradient(90deg, #F57F17, #FBC02D);}

[role="tab"] {padding: 6px 14px; border-radius: 10px 10px 0 0; transition: background 0.2s;}
[role="tab"]:hover {background: #E3F1DF;}
[data-testid="stFileUploaderDropzone"] {border: 2px dashed #66BB6A; border-radius: 16px; padding: 22px; transition: all 0.25s;}
[data-testid="stFileUploaderDropzone"]:hover {border-color: #1B5E20; box-shadow: 0 8px 22px rgba(46,125,50,0.18); transform: translateY(-2px);}
[data-testid="stImage"] img {border-radius: 16px; box-shadow: 0 8px 22px rgba(0,0,0,0.15);}
[data-testid="stMetric"] {background: #FFFFFF; border: 1px solid #DDEBD9; border-radius: 14px; padding: 12px 14px;
 transition: transform 0.25s, box-shadow 0.25s;}
[data-testid="stMetric"]:hover {transform: translateY(-4px); box-shadow: 0 10px 20px rgba(46,125,50,0.15);}
[data-testid="stSidebar"] {border-right: 1px solid #DDEBD9;}

.stApp {background: radial-gradient(circle at 10% 0%, #DFF3D8 0%, transparent 35%), radial-gradient(circle at 95% 25%, #FFF3CF 0%, transparent 30%), #F7FAF5;}
.hero {display: flex; align-items: center; justify-content: space-between; gap: 30px; padding: 54px 48px; border-radius: 30px;
 background-image: linear-gradient(120deg, #06210C, #145A26, #2E8B43, #0B3315);}
.hero .hero-text {max-width: 620px; position: relative; z-index: 1;}
.hero .tag {display: inline-block; color: #D9F99D; border: 1px solid rgba(217,249,157,0.5); border-radius: 999px; padding: 4px 14px; font-size: 0.8rem; margin-bottom: 14px;}
.hero .hero-title {font-size: 3.4rem; line-height: 1.1;}
.hero .hero-title span {color: #BEF264;}
.hero .leaf {opacity: 0.25;}
.leaf1 {right: 24px;} .leaf2 {right: 52%;} .leaf3 {right: 48%;}
.scanner {position: relative; flex-shrink: 0; width: 230px; height: 230px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
 background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.25); box-shadow: 0 0 60px rgba(190,242,100,0.3);}
.scanner .big {font-size: 7rem;}
.scanner .line {position: absolute; left: 22px; right: 22px; height: 3px; background: #BEF264; box-shadow: 0 0 18px 5px #BEF264; border-radius: 9px; animation: scan 2.8s ease-in-out infinite;}
@keyframes scan {0%, 100% {top: 22%;} 50% {top: 76%;}}
.heading {font-size: 1.6rem; font-weight: 800; color: #12401C; margin: 34px 0 4px 0;}
.subheading {color: #52665A; margin-bottom: 14px;}
.grid {display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px;}
.tile {background: rgba(255,255,255,0.85); border: 1px solid #DCEBD6; border-radius: 20px; padding: 22px; animation: rise 0.8s ease both; transition: transform 0.25s, box-shadow 0.25s;}
.tile:hover {transform: translateY(-8px); box-shadow: 0 16px 32px rgba(20,90,38,0.18); border-color: #66BB6A;}
.tile .icon {width: 58px; height: 58px; border-radius: 16px; display: flex; align-items: center; justify-content: center; font-size: 1.8rem; background: linear-gradient(135deg, #E2F6D5, #C5E8B7);}
.tile .name {font-weight: 800; color: #12401C; margin: 12px 0 4px 0; font-size: 1.05rem;}
.tile .desc {font-size: 0.9rem; color: #4A5D4B;}
.tile .num {font-size: 2.1rem; font-weight: 800; color: #1E7A34;}
.note {background: #FFF8E1; border: 1px solid #F3D675; border-radius: 18px; padding: 18px 22px; color: #5C4300; margin-top: 12px;}

.pic {width: 100%; display: block; border-radius: 22px; box-shadow: 0 14px 30px rgba(0,0,0,0.18);}
.hero .hero-pic {width: 46%; max-width: 460px; position: relative; z-index: 1; animation: rise 1s ease both;}
.split {display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 28px; align-items: center; margin: 14px 0;}
.split p {color: #33483A; line-height: 1.65;}
.photo-card {background: #FFFFFF; border: 1px solid #DCEBD6; border-radius: 22px; overflow: hidden; transition: transform 0.3s, box-shadow 0.3s; animation: rise 0.8s ease both;}
.photo-card:hover {transform: translateY(-8px); box-shadow: 0 18px 34px rgba(20,90,38,0.2);}
.photo-card img {width: 100%; display: block; aspect-ratio: 10 / 7; object-fit: cover; transition: transform 0.5s;}
.photo-card:hover img {transform: scale(1.07);}
.photo-card .body {padding: 16px 20px; position: relative; background: #FFFFFF;}
.photo-card .name {font-weight: 800; color: #12401C; font-size: 1.15rem;}
.photo-card .desc {font-size: 0.9rem; color: #4A5D4B;}
.ticker {overflow: hidden; background: #12401C; border-radius: 999px; padding: 10px 0; margin-bottom: 8px; white-space: nowrap;}
.ticker div {display: inline-block; animation: move 28s linear infinite; color: #D9F99D; font-size: 0.92rem;}
.ticker:hover div {animation-play-state: paused;}
@keyframes move {from {transform: translateX(0);} to {transform: translateX(-50%);}}
.footer {background: linear-gradient(120deg, #06210C, #145A26); color: #E8F5E9; border-radius: 24px; padding: 28px 32px; margin-top: 36px;}
.footer b {color: #BEF264; font-size: 1.2rem;}

@media (max-width: 760px) {.hero {flex-direction: column;} .hero .hero-pic {width: 100%;}}
@media (max-width: 760px) {.hero {padding: 30px 22px;} .hero .hero-title {font-size: 2.3rem;} .scanner, .hero .leaf {display: none;}}
@media (prefers-reduced-motion: reduce) {* {animation: none !important; transition: none !important;}}

/* clean, photo-led look */
.stApp {background: #FAFBF9;}
.pic, .photo-card, .tile, .note, .footer, [data-testid="stImage"] img {border-radius: 10px;}
.pic {aspect-ratio: 3 / 2; object-fit: cover; box-shadow: none;}
.tile {background: #FFFFFF; border-color: #E3E8E1; border-top: 3px solid #1E6B34;}
.tile:hover, .photo-card:hover {transform: translateY(-3px); box-shadow: 0 8px 20px rgba(0,0,0,0.08);}
.tile .name {margin-top: 0;}
.card .card-icon {display: none;}
.footer {background: #10291A;}

/* LEAFDOC AI — premium visual refresh */
.block-container {max-width: 1440px !important; padding: 2rem 3.2rem 4rem !important;}
.stApp {
  background:
    radial-gradient(ellipse at 8% 4%, rgba(49,120,72,.20), transparent 32%),
    radial-gradient(ellipse at 92% 18%, rgba(190,242,100,.10), transparent 28%),
    #07130d;
  color: #e8f3e9;
}
[data-testid="stHeader"] {background: rgba(7,19,13,.82);}
[data-testid="stToolbar"] {right: 1rem;}
h1,h2,h3,h4,p,label,.stMarkdown {color: inherit;}
[data-testid="stTabs"] {margin-top: 1.2rem;}
[role="tablist"] {
  gap: .55rem; border-bottom: 1px solid rgba(190,242,100,.18);
  background: rgba(12,31,20,.72); padding: .55rem; border-radius: 18px;
}
[role="tab"] {
  border-radius: 12px !important; color: #b8cbb9 !important;
  padding: .75rem 1.05rem !important; transition: all .25s ease;
}
[role="tab"][aria-selected="true"] {
  color: #07130d !important; background: #bef264 !important;
  font-weight: 800;
}
[role="tab"]:hover {background: rgba(190,242,100,.12) !important; color:#eaffd0 !important;}
.hero {
  min-height: 390px; padding: 58px 56px !important; border-radius: 28px !important;
  border: 1px solid rgba(190,242,100,.26);
  background:
    linear-gradient(100deg, rgba(3,18,9,.96) 0%, rgba(5,35,16,.86) 52%, rgba(8,50,22,.42) 100%),
    url("https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1800&q=85") center/cover !important;
  box-shadow: 0 25px 80px rgba(0,0,0,.36), inset 0 0 0 1px rgba(255,255,255,.04);
  position:relative; isolation:isolate;
}
.hero:after {
  content:""; position:absolute; inset:0; z-index:-1; opacity:.28; pointer-events:none;
  background: radial-gradient(circle at 80% 50%, rgba(190,242,100,.45), transparent 34%);
}
.hero .hero-text {max-width: 760px;}
.hero .tag {
  color:#d9f99d; background:rgba(190,242,100,.10);
  border:1px solid rgba(190,242,100,.42); letter-spacing:.14em;
  text-transform:uppercase; font-weight:700; padding:8px 15px;
}
.hero .hero-title {font-size:clamp(3rem,6vw,5.4rem) !important; letter-spacing:-.065em; line-height:.98;}
.hero .hero-title span {color:#bef264; text-shadow:0 0 32px rgba(190,242,100,.25);}
.hero .hero-sub {max-width:650px; color:#e1eee2 !important; font-size:1.08rem; line-height:1.75;}
.hero .chip {background:rgba(190,242,100,.10); border:1px solid rgba(190,242,100,.28); color:#eaffd0 !important; padding:8px 16px;}
.heading {color:#dff6df; font-size:1.85rem; letter-spacing:-.035em; margin-top:2.5rem;}
.subheading {color:#9eb4a2; font-size:.98rem;}
.split {gap:36px; margin:2rem 0;}
.split p {color:#b9cbbb; line-height:1.85; font-size:1.02rem;}
.pic {border-radius:22px !important; border:1px solid rgba(190,242,100,.18); box-shadow:0 18px 50px rgba(0,0,0,.28);}
.photo-card,.tile {
  background:linear-gradient(145deg,rgba(20,44,28,.96),rgba(10,27,17,.96)) !important;
  border:1px solid rgba(190,242,100,.16) !important; border-radius:20px !important;
  box-shadow:0 12px 34px rgba(0,0,0,.18); color:#e8f3e9;
}
.photo-card .body {background:transparent !important;}
.photo-card .name,.tile .name {color:#eaffd0 !important;}
.photo-card .desc,.tile .desc {color:#a9bfae !important; line-height:1.6;}
.tile {padding:25px !important; transition:transform .3s,border-color .3s,box-shadow .3s;}
.tile:hover,.photo-card:hover {transform:translateY(-7px) !important; border-color:rgba(190,242,100,.55) !important; box-shadow:0 22px 48px rgba(0,0,0,.30) !important;}
.tile .num {color:#bef264 !important;}
.note {background:rgba(105,78,12,.18) !important; border:1px solid rgba(250,204,21,.35) !important; color:#f8e8a5 !important;}
.card {border-radius:18px; box-shadow:0 14px 35px rgba(0,0,0,.22);}
.card-good {background:rgba(22,101,52,.22); color:#d7fbe0; border-color:#4ade80;}
.card-bad {background:rgba(127,29,29,.24); color:#ffe0e0; border-color:#fb7185;}
.card-warn {background:rgba(120,83,10,.24); color:#fff0bd; border-color:#facc15;}
.bar-track {background:rgba(190,242,100,.12);}
.bar-fill {background:linear-gradient(90deg,#4ade80,#bef264); box-shadow:0 0 16px rgba(190,242,100,.28);}
[data-testid="stFileUploaderDropzone"] {
  background:rgba(15,39,23,.65); border:1.5px dashed rgba(190,242,100,.55);
  border-radius:20px; padding:28px;
}
[data-testid="stFileUploaderDropzone"]:hover {background:rgba(30,70,39,.65); border-color:#bef264;}
[data-testid="stImage"] img {border-radius:18px;}
[data-testid="stMetric"] {
  background:rgba(15,39,23,.8); border:1px solid rgba(190,242,100,.18);
  border-radius:18px; color:#eaffd0;
}
[data-testid="stExpander"] {
  background:rgba(14,35,21,.72); border:1px solid rgba(190,242,100,.15); border-radius:16px;
}
[data-testid="stSidebar"] {background:#091a10; border-right:1px solid rgba(190,242,100,.15);}
[data-testid="stSidebar"] * {color:#dcebdd;}
.stButton>button {
  border:1px solid rgba(190,242,100,.42); border-radius:12px;
  background:linear-gradient(135deg,#bef264,#86c83d); color:#102012; font-weight:800;
  padding:.65rem 1.15rem; transition:all .25s;
}
.stButton>button:hover {transform:translateY(-2px); box-shadow:0 10px 28px rgba(190,242,100,.22); border-color:#d9f99d;}
.stSelectbox>div>div,.stRadio>div {background:rgba(15,39,23,.72); border-radius:12px;}
.footer {
  background:linear-gradient(120deg,#0b2414,#163d24) !important;
  border:1px solid rgba(190,242,100,.22); border-radius:22px !important;
  color:#cce1cf; padding:30px 34px !important;
}
.footer b {color:#bef264 !important;}
@media(max-width:850px) {
 .block-container {padding:1rem 1rem 3rem !important;}
 .hero {padding:34px 25px !important; min-height:300px;}
 .hero .hero-title {font-size:2.8rem !important;}
 [role="tab"] {padding:.55rem .65rem !important; font-size:.82rem;}
}
@media(prefers-reduced-motion:reduce) {
 *,*:before,*:after {animation:none !important;transition:none !important;scroll-behavior:auto !important;}
}

</style>
""",
    unsafe_allow_html=True,
)

CROPS = {"Auto-detect": "", "Tomato": "Tomato", "Potato": "Potato", "Bell pepper": "Pepper,_bell"}

tf = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


@st.cache_resource
def load_model():
    with open("models/classes.json") as f:
        classes = json.load(f)
    net = models.mobilenet_v2(weights=None)
    net.classifier[1] = nn.Linear(net.last_channel, len(classes))
    net.load_state_dict(torch.load("models/leaf_model.pt", map_location="cpu"))
    net.eval()
    return net, classes


@st.cache_data
def load_advice():
    path = "assets/treatment.json"
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


model, classes = load_model()
advice = load_advice()


def pretty(name):
    crop_name, disease = name.split("___")
    crop_name = "Bell pepper" if crop_name.startswith("Pepper") else crop_name
    return f"{crop_name} - {disease.replace('_', ' ').strip()}"


def predict(img, prefix):
    with torch.no_grad():
        p = torch.softmax(model(tf(img).unsqueeze(0)), dim=1)[0]
    mask = torch.tensor([float(c.startswith(prefix)) for c in classes])
    p = p * mask
    return p / p.sum()


def gradcam(img, class_idx):
    """Heatmap of the leaf areas that pushed the model toward class_idx."""
    x = tf(img).unsqueeze(0)
    store = {}

    def hook(module, inputs, output):
        output.retain_grad()
        store["feat"] = output

    handle = model.features[-1].register_forward_hook(hook)
    try:
        model.zero_grad()
        out = model(x)
        out[0, class_idx].backward()
    finally:
        handle.remove()

    feat = store["feat"][0]
    grad = store["feat"].grad[0]
    weights = grad.mean(dim=(1, 2))
    cam = torch.relu((weights[:, None, None] * feat).sum(dim=0))
    cam = cam / (cam.max() + 1e-8)
    return cam.detach().numpy()


def overlay(img, cam):
    cam_img = Image.fromarray((cam * 255).astype("uint8")).resize(img.size, Image.Resampling.BILINEAR)
    heat = colormaps["jet"](np.asarray(cam_img) / 255.0)[:, :, :3]
    base = np.asarray(img) / 255.0
    return ((0.55 * base + 0.45 * heat) * 255).astype("uint8")


def card(kind, title, text):
    icon = {"good": "✅", "bad": "🦠", "warn": "🤔"}[kind]
    st.markdown(
        f'<div class="card card-{kind}"><div class="card-icon">{icon}</div>'
        f'<div><div class="card-title">{title}</div><div class="card-text">{text}</div></div></div>',
        unsafe_allow_html=True,
    )


def bar(label, value, low=False):
    style = "bar-fill low" if low else "bar-fill"
    st.markdown(
        f'<div class="bar-row"><div class="bar-label"><span>{label}</span><b>{value*100:.1f}%</b></div>'
        f'<div class="bar-track"><div class="{style}" style="width:{value*100:.1f}%"></div></div></div>',
        unsafe_allow_html=True,
    )


def show_advice(name):
    info = advice.get(name)
    if not info:
        st.info("No advice has been written for this condition yet.")
        return
    st.write(info["summary"])
    t1, t2, t3 = st.tabs(["What to look for", "What to do now", "Prevention"])
    with t1:
        for item in info["look_for"]:
            st.markdown(f"- {item}")
    with t2:
        for item in info["do_now"]:
            st.markdown(f"- {item}")
        st.warning("Get expert help if: " + info["see_expert"])
    with t3:
        for item in info["prevent"]:
            st.markdown(f"- {item}")
    if info.get("sources"):
        with st.expander("Sources for this advice"):
            for url in info["sources"]:
                st.markdown(f"- {url}")
    st.caption("Spray names and doses are not given here. Ask your local agriculture officer or KVK, and follow the product label.")


# ---------- Side menu ----------
st.sidebar.markdown("### 🌿 LeafDoc AI")
st.sidebar.caption("Crop leaf disease checker")
st.sidebar.divider()
place, lat, lon = weather.pick_location()
with st.sidebar.expander("📸 Tips for a good photo"):
    st.markdown(
        "- Take a close photo of ONE leaf\n"
        "- Use daylight, no flash\n"
        "- Keep the spots in focus\n"
        "- A plain background helps"
    )

# ---------- Hero ----------
st.markdown(art.hero_style(), unsafe_allow_html=True)
st.markdown(
    """
<div class="hero">
<div class="hero-text">
<div class="tag">AI-powered crop leaf checker</div>
<div class="hero-title">LeafDoc <span>AI</span></div>
<div class="hero-sub">Take a photo of one leaf. See the likely problem, how confident the AI is, what to do next and the local weather risk. Open the Scan leaf tab below to start.</div>
<span class="chip">Tomato</span><span class="chip">Potato</span><span class="chip">Bell pepper</span>
</div>
</div>
""",
    unsafe_allow_html=True,
)

w = weather.load(lat, lon)

tab_home, tab_scan, tab_weather, tab_guide, tab_about = st.tabs(
    ["🏠 Home", "🔍 Scan leaf", "🌦️ Weather & risk", "📚 Disease guide", "ℹ️ About"]
)


def heading(title, sub):
    st.markdown(f'<div class="heading">{title}</div><div class="subheading">{sub}</div>', unsafe_allow_html=True)


def tiles(items):
    html = "".join(
        f'<div class="tile"><div class="name">{name}</div><div class="desc">{desc}</div></div>'
        for icon, name, desc in items
    )
    st.markdown(f'<div class="grid">{html}</div>', unsafe_allow_html=True)


def photo_cards(items):
    html = "".join(
        f'<div class="photo-card">{art.img(pic, name, "")}<div class="body"><div class="name">{name}</div>'
        f'<div class="desc">{desc}</div></div></div>'
        for pic, name, desc in items
    )
    st.markdown(f'<div class="grid">{html}</div>', unsafe_allow_html=True)


def story(pic, alt, title, text):
    st.markdown(
        f'<div class="split"><div>{art.img(pic, alt)}</div>'
        f'<div><div class="heading">{title}</div><p>{text}</p></div></div>',
        unsafe_allow_html=True,
    )


with tab_home:
    story(
        "farmers", "Two farmers in a field", "What is LeafDoc AI?",
        "A student-built web app that gives a first check of tomato, potato and bell pepper leaves. "
        "Many leaf problems look alike. LeafDoc AI looks at a photo of one leaf and suggests the likely condition. "
        "It supports your decision and does not replace an expert.",
    )
    heading("Crops it knows", "Open the Disease guide tab to read about each condition.")
    photo_cards([
        ("tomato", "Tomato", "10 classes, including healthy leaves."),
        ("potato", "Potato", "3 classes, including healthy leaves."),
        ("pepper", "Bell pepper", "2 classes, including healthy leaves."),
    ])
    heading("What you get", "One photo, with local weather alongside.")
    tiles([
        ("🔍", "Disease check", "The likely condition, a confidence score and the top possibilities."),
        ("🔥", "Heatmap", "Shows which parts of the photo influenced the AI the most."),
        ("💡", "Simple advice", "What to look for, what to do now and prevention steps."),
        ("🌦️", "Weather risk", "A rule-of-thumb risk guide from local weather. It is not a forecast."),
    ])
    story(
        "scan", "A leaf with spots being scanned", "Take a photo the AI can read",
        "• One leaf, close up<br>• Daylight, no flash<br>• Spots in sharp focus<br>• Plain background",
    )
    heading("How it works", "Three steps.")
    tiles([
        ("📷", "1. Add a photo", "Open the Scan leaf tab and upload or capture one leaf."),
        ("🧠", "2. AI checks it", "The model compares it with the conditions it has learned."),
        ("🌱", "3. Take care", "Read the advice and confirm with an expert."),
    ])
    heading("Please remember", "Know the limits before you act.")
    st.markdown(
        '<div class="note">⚠️ The model learned from PlantVillage dataset photos, which are cleaner than field photos, so it can be wrong on real ones. '
        'It can confuse early and late blight. It only knows three crops. No spray names or doses are given. '
        'Confirm with your local agriculture officer or the nearest KVK.</div>',
        unsafe_allow_html=True,
    )

with tab_guide:
    heading("Disease guide", "Choose a crop and a condition to read about it.")
    pick_crop = st.radio("Show crop", [c for c in CROPS if CROPS[c]], horizontal=True)
    names = [c for c in classes if c.startswith(CROPS[pick_crop])]
    pick_name = st.selectbox("Condition", names, format_func=pretty)
    left, right = st.columns([1, 2])
    pic = {"Tomato": "tomato", "Potato": "potato", "Bell pepper": "pepper"}[pick_crop]
    left.markdown(art.img(pic, pick_crop), unsafe_allow_html=True)
    left.caption("Crop picture only. It does not show the disease.")
    with right:
        show_advice(pick_name)

with tab_about:
    heading("About the AI model", "How LeafDoc AI was built.")
    st.markdown(
        '<div class="grid">'
        '<div class="tile"><div class="num">3</div><div class="desc">Crops</div></div>'
        '<div class="tile"><div class="num">15</div><div class="desc">Classes, including healthy leaves</div></div>'
        '<div class="tile"><div class="num">22,787</div><div class="desc">Images across training, validation and test sets</div></div>'
        '<div class="tile"><div class="num">8</div><div class="desc">Training epochs</div></div>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.write(
        "The model is MobileNetV2, trained using transfer learning on the PlantVillage dataset. "
        "The data was split into 15,944 training, 3,411 validation and 3,432 test images. "
        "Weather data comes from the free Open-Meteo service."
    )
    heading("What it can recognise", "Anything outside this list may get a wrong answer.")
    with st.expander("See all conditions"):
        for name in classes:
            st.markdown(f"- {pretty(name)}")
    heading("Common questions", "Select a question to see the answer.")
    with st.expander("Is the result always correct?"):
        st.write("No. Treat it as a first check and confirm with an expert.")
    with st.expander("What does 'Not sure yet' mean?"):
        st.write("The confidence is below the level set in Scan settings. Retake the photo and get expert advice.")
    with st.expander("Why are there no pesticide names or doses?"):
        st.write("They vary by place, and a wrong dose is risky. Ask your local agriculture officer or KVK.")
    with st.expander("How do I change the settings?"):
        st.write("They are in Scan settings at the top of the Scan leaf tab. Location is in the side menu.")


with tab_scan:
    with st.expander("⚙️ Scan settings", expanded=True):
        c1, c2, c3 = st.columns(3)
        mode = c1.radio("Scan mode", ["Upload photo", "Use camera"])
        crop = c2.selectbox("Crop", list(CROPS))
        threshold = c3.slider("Confidence needed", 0.30, 0.95, 0.70, 0.05)
        show_cam = c3.checkbox("Show heatmap (why this result)", value=True)

with tab_weather:
    weather.show_weather(w, place)
    weather.show_risks(w, CROPS[crop])

with tab_scan:
    if mode == "Upload photo":
        file = st.file_uploader("Upload a close, well-lit photo of one leaf", type=["jpg", "jpeg", "png"])
    else:
        file = st.camera_input("Take a photo of the leaf")

    if file:
        # exif_transpose turns phone photos the right way up
        img = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
        with st.spinner("Analysing leaf..."):
            probs = predict(img, CROPS[crop])
        # Bell pepper has only 2 classes, so never ask for more than the crop has
        matching = sum(c.startswith(CROPS[crop]) for c in classes)
        top = torch.topk(probs, min(3, matching))
        best_name = classes[top.indices[0].item()]
        best_conf = top.values[0].item()
        second_name = classes[top.indices[1].item()]
        low_conf = best_conf < threshold

        left, right = st.columns(2)
        left.image(img, caption="Your photo")
        with right:
            if low_conf:
                card("warn", "Not sure yet", f"Best guess: {pretty(best_name)}. Retake the photo in daylight, close to one leaf, and confirm with an expert.")
            elif "healthy" in best_name:
                card("good", "Healthy leaf", pretty(best_name))
            else:
                card("bad", "Disease found", pretty(best_name))
            bar("Confidence", best_conf, low_conf)
            st.caption(f"Confidence needed: {threshold*100:.0f}%")

        same_crop = best_name.split("___")[0] == second_name.split("___")[0]
        if "blight" in best_name and "blight" in second_name and same_crop and top.values[1].item() > 0.10:
            st.info("Early blight and late blight can look alike. Confirm with an expert before treating.")

        weather.show_hint(w, best_name)

        st.subheader("💡 Advice")
        if low_conf:
            with st.expander(f"Advice for the best guess ({pretty(best_name)}). Low confidence, so it may not match your plant"):
                show_advice(best_name)
        else:
            show_advice(best_name)

        st.subheader(f"📊 Top {len(top.indices)} possibilities")
        for i in range(len(top.indices)):
            bar(f"{i+1}. {pretty(classes[top.indices[i].item()])}", top.values[i].item())

        if show_cam:
            st.subheader("🔥 Why this result")
            view = img.copy()
            view.thumbnail((800, 800))
            cam = gradcam(view, top.indices[0].item())
            before, after = st.columns(2)
            before.image(view, caption="Original")
            after.image(overlay(view, cam), caption="Warm colours (red and yellow) show where the AI looked most")
    else:
        st.info("Add a close photo of one leaf to see your result. Change options in Scan settings.")

st.markdown(
    '<div class="footer"><b>🌿 LeafDoc AI</b><br>A student project for checking tomato, potato and bell pepper leaves.<br><br>'
    'Guidance only. Confirm with your local agriculture officer.<br>Weather data: Open-Meteo. Training data: PlantVillage.</div>',
    unsafe_allow_html=True,
)
