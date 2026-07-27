import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
import random
import os
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Freelance Analytics Dashboard",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===== 3D TRIANGLES BACKGROUND (Three.js) =====
threejs_bg = """
<style>
    body { margin: 0; overflow: hidden; background: transparent; }
    #bg-canvas {
        position: fixed !important;
        top: 0 !important; left: 0 !important;
        width: 100vw !important; height: 100vh !important;
        z-index: 0 !important;
        pointer-events: none !important;
    }
</style>
<div id="bg-canvas"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
    const container = document.getElementById('bg-canvas');
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(60, window.innerWidth/window.innerHeight, 0.1, 100);
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    container.appendChild(renderer.domElement);

    // Create wireframe triangles (tetrahedrons)
    const geometry = new THREE.TetrahedronGeometry(0.8, 0);
    const material = new THREE.MeshBasicMaterial({
        color: 0xef4444,
        wireframe: true,
        transparent: true,
        opacity: 0.15
    });
    const glowMaterial = new THREE.MeshBasicMaterial({
        color: 0xef4444,
        transparent: true,
        opacity: 0.03
    });

    const shapes = [];
    for (let i = 0; i < 20; i++) {
        const mesh = new THREE.Mesh(geometry, material);
        const glow = new THREE.Mesh(geometry, glowMaterial);
        glow.scale.set(1.3, 1.3, 1.3);
        mesh.add(glow);

        mesh.position.set(
            (Math.random() - 0.5) * 25,
            (Math.random() - 0.5) * 20,
            (Math.random() - 0.5) * 15 - 8
        );
        mesh.rotation.set(
            Math.random() * Math.PI,
            Math.random() * Math.PI,
            Math.random() * Math.PI
        );
        mesh.userData = {
            rotSpeedX: (Math.random() - 0.5) * 0.008,
            rotSpeedY: (Math.random() - 0.5) * 0.012,
            floatSpeed: 0.0005 + Math.random() * 0.001,
            floatOffset: Math.random() * Math.PI * 2
        };
        scene.add(mesh);
        shapes.push(mesh);
    }

    camera.position.z = 12;

    // Mouse interaction
    let targetRotX = 0, targetRotY = 0;
    document.addEventListener('mousemove', (e) => {
        targetRotX = (e.clientY / window.innerHeight - 0.5) * 0.5;
        targetRotY = (e.clientX / window.innerWidth - 0.5) * 0.5;
    });
    document.addEventListener('scroll', () => {
        camera.position.y = window.scrollY * 0.002;
    });

    function animate() {
        requestAnimationFrame(animate);
        const time = Date.now() * 0.001;

        shapes.forEach((shape, i) => {
            shape.rotation.x += shape.userData.rotSpeedX;
            shape.rotation.y += shape.userData.rotSpeedY;
            shape.position.y += Math.sin(time * shape.userData.floatSpeed * 100 + shape.userData.floatOffset) * 0.003;
        });

        camera.rotation.x += (targetRotX - camera.rotation.x) * 0.03;
        camera.rotation.y += (targetRotY - camera.rotation.y) * 0.03;

        renderer.render(scene, camera);
    }
    animate();

    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });
</script>
"""
components.html(threejs_bg, height=0, scrolling=False)

# ===== CSS =====
st.markdown("""
<style>
    /* Dark dataframe override */
    [data-testid="stDataFrame"] > div {
        background: #111111 !important;
        border-radius: 12px !important;
        border: 1px solid #222 !important;
    }
    [data-testid="stDataFrame"] td {
        color: #e5e7eb !important;
        background: #151515 !important;
        border-color: #222 !important;
        font-size: 0.9rem !important;
    }
    [data-testid="stDataFrame"] th {
        color: #ef4444 !important;
        background: #1a1a1a !important;
        border-color: #333 !important;
        font-weight: 600 !important;
    }
    [data-testid="stDataFrame"] [data-testid="stVirtualTable"] {
        background: #111 !important;
    }

    /* KPI cards */
    .kpi-box {
        background: linear-gradient(145deg, #131313, #0d0d0d);
        border: 1px solid #1c1c1c;
        border-left: 3px solid #ef4444;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        transition: all 0.35s ease;
    }
    .kpi-box:hover {
        transform: translateY(-4px);
        border-color: rgba(239,68,68,0.4);
        box-shadow: 0 8px 32px rgba(239,68,68,0.08);
    }
    .kpi-num {
        font-size: 2.2rem;
        font-weight: 800;
        color: #ef4444;
        line-height: 1;
    }
    .kpi-title {
        color: #555;
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        margin-top: 10px;
        font-weight: 500;
    }

    /* Section titles - minimal */
    .sec-title {
        color: #e5e7eb;
        font-size: 1.1rem;
        font-weight: 700;
        margin-bottom: 16px;
        padding-left: 12px;
        border-left: 2px solid #ef4444;
        letter-spacing: 0.02em;
    }

    /* Chart wrap */
    .chart-wrap {
        background: rgba(17,17,17,0.7);
        border: 1px solid #1a1a1a;
        border-radius: 12px;
        padding: 14px;
        transition: border-color 0.3s;
    }
    .chart-wrap:hover {
        border-color: rgba(239,68,68,0.2);
    }

    /* Glowing divider */
    .glow-line {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(239,68,68,0.3), transparent);
        margin: 28px 0;
    }

    /* Sidebar cleaner */
    .css-1cypcdb { border-right: 1px solid #1a1a1a !important; }
</style>
""", unsafe_allow_html=True)

# ===== LOAD DATA =====
@st.cache_data
def load_data():
    csv_path = "data/orders.csv"
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        df["date"] = pd.to_datetime(df["date"])
        return df
    np.random.seed(42)
    random.seed(42)
    n = 500
    platforms = ["FL.ru", "Kwork", "Upwork", "Fiverr"]
    categories = ["Web Development", "Design", "Copywriting", "SEO", "Mobile Apps", "Data Analysis", "Video Editing", "Marketing"]
    statuses = ["Open", "In Progress", "Completed", "Closed"]
    end = datetime(2026, 7, 27)
    start = end - timedelta(days=90)
    dates = [start + timedelta(days=random.randint(0, 90)) for _ in range(n)]
    df = pd.DataFrame({
        "id": range(1001, 1001 + n),
        "platform": np.random.choice(platforms, n, p=[0.35, 0.25, 0.25, 0.15]),
        "category": np.random.choice(categories, n),
        "budget": np.clip(np.random.lognormal(6.5, 1.2, n).astype(int), 50, 50000),
        "date": dates,
        "status": np.random.choice(statuses, n, p=[0.3, 0.25, 0.35, 0.1]),
        "responses": np.random.poisson(8, n)
    })
    df["date"] = pd.to_datetime(df["date"])
    return df

df = load_data()

# ===== SIDEBAR =====
st.sidebar.markdown("### FILTERS")
st.sidebar.markdown("<div style='height:1px; background:linear-gradient(90deg,transparent,#333,transparent); margin:12px 0;'></div>", unsafe_allow_html=True)

platforms = st.sidebar.multiselect("Platform", options=df["platform"].unique(), default=df["platform"].unique())
categories = st.sidebar.multiselect("Category", options=df["category"].unique(), default=df["category"].unique())
min_budget, max_budget = st.sidebar.slider("Budget ($)", int(df["budget"].min()), int(df["budget"].max()), (int(df["budget"].min()), int(df["budget"].max())))
date_range = st.sidebar.date_input("Date Range", (df["date"].min().date(), df["date"].max().date()), min_value=df["date"].min().date(), max_value=df["date"].max().date())
status_filter = st.sidebar.multiselect("Status", options=df["status"].unique(), default=df["status"].unique())

filtered_df = df[
    df["platform"].isin(platforms) &
    df["category"].isin(categories) &
    (df["budget"] >= min_budget) &
    (df["budget"] <= max_budget) &
    (df["date"] >= pd.Timestamp(date_range[0])) &
    (df["date"] <= pd.Timestamp(date_range[1])) &
    df["status"].isin(status_filter)
]

# ===== HEADER =====
c1, c2 = st.columns([3, 1])
with c1:
    st.markdown('<h1 style="color:#ef4444; font-weight:800; font-size:2.4rem; margin-bottom:2px; letter-spacing:-0.02em;">Freelance Analytics</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color:#666; font-size:0.95rem; margin-top:0;">Real-time market analysis & order monitoring</p>', unsafe_allow_html=True)
with c2:
    st.markdown(f"""
    <div style="text-align:right; margin-top:6px;">
        <div style="color:#444; font-size:0.7rem; text-transform:uppercase; letter-spacing:0.1em;">Last Updated</div>
        <div style="color:#ef4444; font-weight:700; font-size:0.95rem;">{datetime.now().strftime("%d %b %Y, %H:%M")}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div class='glow-line'></div>", unsafe_allow_html=True)

# ===== KPI CARDS =====
st.markdown('<div class="sec-title">Key Metrics</div>', unsafe_allow_html=True)
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f'<div class="kpi-box"><div class="kpi-num">{len(filtered_df):,}</div><div class="kpi-title">Total Orders</div></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="kpi-box"><div class="kpi-num">${filtered_df["budget"].mean():,.0f}</div><div class="kpi-title">Avg Budget</div></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="kpi-box"><div class="kpi-num">${filtered_df["budget"].sum():,.0f}</div><div class="kpi-title">Total Market</div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="kpi-box"><div class="kpi-num">{filtered_df["responses"].mean():.1f}</div><div class="kpi-title">Avg Responses</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ===== CHARTS ROW 1 =====
a1, a2 = st.columns(2)

with a1:
    st.markdown('<div class="sec-title">Orders by Platform</div>', unsafe_allow_html=True)
    st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
    pc = filtered_df["platform"].value_counts().reset_index()
    pc.columns = ["Platform", "Count"]
    fig = px.pie(pc, values="Count", names="Platform", hole=0.55,
                 color_discrete_sequence=["#ef4444", "#dc2626", "#991b1b", "#7f1d1d"])
    fig.update_traces(textposition="outside", textinfo="percent+label", textfont_color="#ccc",
                      pull=[0.015]*len(pc), rotation=30, hovertemplate="<b>%{label}</b><br>%{value} orders<extra></extra>")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_color="#ccc", showlegend=False, margin=dict(t=10,b=10,l=10,r=10), height=320)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with a2:
    st.markdown('<div class="sec-title">Budget by Category</div>', unsafe_allow_html=True)
    st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
    cb = filtered_df.groupby("category")["budget"].sum().reset_index().sort_values("budget", ascending=True)
    fig = px.bar(cb, x="budget", y="category", orientation="h", color="budget",
                 color_continuous_scale=["#7f1d1d", "#991b1b", "#dc2626", "#ef4444"])
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_color="#ccc", xaxis_title="Total Budget ($)", yaxis_title="",
                      coloraxis_showscale=False, margin=dict(t=10,b=10,l=10,r=10), height=320)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ===== CHARTS ROW 2 =====
b1, b2 = st.columns(2)

with b1:
    st.markdown('<div class="sec-title">Daily Order Dynamics</div>', unsafe_allow_html=True)
    st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
    do = filtered_df.groupby("date").size().reset_index(name="orders")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=do["date"], y=do["orders"], mode="lines+markers",
        line=dict(color="#ef4444", width=2.5, shape="spline"),
        marker=dict(size=6, color="#dc2626", line=dict(color="#991b1b", width=1.5)),
        fill="tozeroy", fillcolor="rgba(239,68,68,0.08)",
        hovertemplate="<b>%{x|%d %b}</b><br>%{y} orders<extra></extra>"
    ))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_color="#ccc", xaxis_title="Date", yaxis_title="Orders",
                      margin=dict(t=10,b=10,l=10,r=10), height=320, hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with b2:
    st.markdown('<div class="sec-title">Budget Distribution</div>', unsafe_allow_html=True)
    st.markdown('<div class="chart-wrap">', unsafe_allow_html=True)
    fig = px.histogram(filtered_df, x="budget", nbins=20, color_discrete_sequence=["#ef4444"])
    fig.update_traces(marker_line_color="#991b1b", marker_line_width=1.2, opacity=0.7,
                      hovertemplate="$%{x:.0f}<br>%{y} orders<extra></extra>")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_color="#ccc", xaxis_title="Budget ($)", yaxis_title="Frequency",
                      margin=dict(t=10,b=10,l=10,r=10), height=320, bargap=0.15)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<div class='glow-line'></div>", unsafe_allow_html=True)

# ===== DATA TABLE =====
st.markdown('<div class="sec-title">Recent Orders</div>', unsafe_allow_html=True)
if len(filtered_df) > 0:
    dd = filtered_df.copy()
    dd["date"] = dd["date"].dt.strftime("%Y-%m-%d")
    dd = dd.sort_values("date", ascending=False)
    st.dataframe(dd, use_container_width=True, height=360, column_config={
        "id": st.column_config.NumberColumn("ID", width="small"),
        "platform": st.column_config.TextColumn("Platform", width="medium"),
        "category": st.column_config.TextColumn("Category", width="medium"),
        "budget": st.column_config.NumberColumn("Budget", format="$%d", width="medium"),
        "date": st.column_config.TextColumn("Date", width="medium"),
        "status": st.column_config.TextColumn("Status", width="medium"),
        "responses": st.column_config.NumberColumn("Responses", width="small")
    })
else:
    st.info("No orders match the selected filters.")

st.markdown("<div class='glow-line'></div>", unsafe_allow_html=True)

# ===== FOOTER =====
f1, f2 = st.columns([1, 3])
with f1:
    if len(filtered_df) > 0:
        csv = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(label="Download CSV", data=csv, file_name="freelance_orders.csv", mime="text/csv")
with f2:
    st.markdown('<div style="text-align:right; color:#444; font-size:0.7rem; padding-top:8px;">Built with Streamlit + Plotly</div>', unsafe_allow_html=True)
