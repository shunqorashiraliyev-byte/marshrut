import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Sahifa sozlamalari
st.set_page_config(
    page_title="Smart Routing Analyzer",
    page_icon="🌐",
    layout="wide"
)

# Chiroyli dizayn uchun CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #4B5563;
        margin-bottom: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">🌐 Intellektual Tarmoq Marshrutlash Simulyatori</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Kechikish (Latency), Yuklama (Load) va Energiya asosida optimal yo‘lni sakrashlar soni (Hop Count) bilan taqqoslash</div>', unsafe_allow_html=True)

# Yon panel (Sidebar) — Parametrlarni boshqarish
with st.sidebar:
    st.header("⚙️ Simulyatsiya Sozlamalari")
    
    st.subheader("1. Tugunlarni tanlang")
    nodes = ["A", "B", "C", "D", "E", "F", "G"]
    start_node = st.selectbox("Boshlang‘ich tugun (Source):", nodes, index=0)
    end_node = st.selectbox("Yakuniy tugun (Destination):", nodes, index=len(nodes) - 1)
    
    st.divider()
    st.subheader("2. Optimallashtirish vaznlari")
    w_latency = st.slider("Kechikish (Latency) ahamiyati", 0.0, 2.0, 1.0, 0.1)
    w_load = st.slider("Yuklama (Load) ahamiyati", 0.0, 2.0, 0.8, 0.1)
    w_energy = st.slider("Energiya sarfi ahamiyati", 0.0, 2.0, 0.5, 0.1)
    
    st.divider()
    st.info("💡 Eslatma: Slayderlarni surish orqali algoritm qanday qilib eng optimal yo‘lni qayta hisoblashini real vaqtda ko‘rishingiz mumkin.")

# Tarmoq grafini yaratish
G = nx.Graph()
G.add_nodes_from(nodes)

# Ulanishlar: (u, v, latency_ms, load_percent, energy_cost)
edges_data = [
    ("A", "B", 12, 25, 0.2),
    ("A", "C", 8, 85, 0.6),
    ("B", "D", 15, 20, 0.3),
    ("B", "E", 25, 15, 0.2),
    ("C", "D", 7, 92, 0.8),
    ("C", "F", 30, 10, 0.4),
    ("D", "E", 10, 30, 0.25),
    ("D", "F", 14, 45, 0.35),
    ("E", "G", 11, 20, 0.2),
    ("F", "G", 9, 80, 0.7),
    ("D", "G", 28, 35, 0.5),
]

for u, v, latency, load, energy in edges_data:
    # Kompleks narx (cost) formulasi
    cost = (w_latency * latency) + (w_load * load * 0.5) + (w_energy * energy * 20)
    G.add_edge(u, v, latency=latency, load=load, energy=energy, cost=cost)

if start_node == end_node:
    st.warning("⚠️ Iltimos, boshlang‘ich va yakuniy tugunlar uchun har xil tugunlarni tanlang.")
    st.stop()

# 1. Hop Count (An'anaviy eng kam sakrashli) yo'l
hop_path = nx.shortest_path(G, source=start_node, target=end_node)
hop_edges = list(zip(hop_path, hop_path[1:]))
hop_lat = sum(G[u][v]["latency"] for u, v in hop_edges)
hop_load = np.mean([G[u][v]["load"] for u, v in hop_edges])
hop_eng = sum(G[u][v]["energy"] for u, v in hop_edges)
hop_hops = len(hop_edges)

# 2. Intellektual (Latency + Load + Energy) optimal yo'l
opt_path = nx.shortest_path(G, source=start_node, target=end_node, weight="cost")
opt_edges = list(zip(opt_path, opt_path[1:]))
opt_lat = sum(G[u][v]["latency"] for u, v in opt_edges)
opt_load = np.mean([G[u][v]["load"] for u, v in opt_edges])
opt_eng = sum(G[u][v]["energy"] for u, v in opt_edges)
opt_hops = len(opt_edges)

# Asosiy ko'rsatkichlar (KPI Metric Cards)
st.subheader("📊 Natijalar Taqsimoti")
m1, m2, m3, m4 = st.columns(4)

with m1:
    st.metric(
        label="Kechikish (Optimal vs Hop)",
        value=f"{opt_lat} ms",
        delta=f"{opt_lat - hop_lat} ms",
        delta_color="inverse"
    )
with m2:
    st.metric(
        label="O‘rtacha Yuklama",
        value=f"{opt_load:.1f}%",
        delta=f"{opt_load - hop_load:.1f}%",
        delta_color="inverse"
    )
with m3:
  st.metric(
        label="Energiya Sarfi",
        value=f"{opt_eng:.2f} J",
        delta=f"{opt_eng - hop_eng:.2f} J",
        delta_color="inverse"
    )
with m4:
    st.metric(
        label="Sakrashlar soni (Hops)",
        value=f"{opt_hops} ta",
        delta=f"{opt_hops - hop_hops} ta",
        delta_color="off"
    )

# Marshrutlarni ko'rsatish
col_r1, col_r2 = st.columns(2)
with col_r1:
    st.info(f"🔵 An'anaviy yo‘l (Hop Count):\n### {' ➔ '.join(hop_path)}")
with col_r2:
    st.success(f"🟢 Optimal yo‘l (Aqlli Algoritm):\n### {' ➔ '.join(opt_path)}")

st.divider()

# Grafiklar bo'limi
g_col1, g_col2 = st.columns([1.6, 1])

with g_col1:
    st.subheader("🗺️ Tarmoq Topologiyasi")
    pos = {
        "A": (0, 1),
        "B": (1.5, 2),
        "C": (1.5, 0),
        "D": (3, 1),
        "E": (4.5, 2),
        "F": (4.5, 0),
        "G": (6, 1)
    }

    fig, ax = plt.subplots(figsize=(9, 5), facecolor="#F9FAFB")
    ax.set_facecolor("#F9FAFB")

    # Barcha qirralar (kulrang fon)
    nx.draw_networkx_edges(G, pos, edge_color="#CBD5E1", width=2.5, ax=ax)

    # Hop count yo'li (ko'k uzuq chiziq)
    nx.draw_networkx_edges(
        G, pos, edgelist=hop_edges,
        edge_color="#2563EB", width=4, style="dashed", alpha=0.85, ax=ax
    )

    # Optimal yo'l (yashil qalin chiziq)
    nx.draw_networkx_edges(
        G, pos, edgelist=opt_edges,
        edge_color="#16A34A", width=5, alpha=0.95, ax=ax
    )

    # Tugunlarni ranglash
    node_colors = []
    for n in G.nodes():
        if n == start_node:
            node_colors.append("#0F172A")  # Boshlang'ich (to'q ko'k-qora)
        elif n == end_node:
            node_colors.append("#DC2626")  # Yakuniy (qizil)
        elif n in opt_path:
            node_colors.append("#16A34A")  # Optimal yo'ldagi tugun
        else:
            node_colors.append("#64748B")  # Boshqa tugunlar

    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=1100, edgecolors="white", linewidths=2.5, ax=ax)
    nx.draw_networkx_labels(G, pos, font_color="white", font_size=12, font_weight="bold", ax=ax)

    # Qirra ma'lumotlari (yozuvlar)
    edge_labels = {
        (u, v): f"{d['latency']}ms\n{d['load']}% | {d['energy']}J"
        for u, v, d in G.edges(data=True)
    }
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=edge_labels,
        font_size=8, font_color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#E2E8F0", alpha=0.9),
        ax=ax
    )

    # Legend (izoh)
    leg_hop = mpatches.Patch(color="#2563EB", label="Hop Count (Sakrashlar soni)")
    leg_opt = mpatches.Patch(color="#16A34A", label="Optimal yo‘l (Latency+Load+Energy)")
    leg_src = mpatches.Patch(color="#0F172A", label="Manba (Source)")
    leg_dst = mpatches.Patch(color="#DC2626", label="Manzil (Destination)")
    ax.legend(handles=[leg_hop, leg_opt, leg_src, leg_dst], loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=2, frameon=False)

    ax.axis("off")
    plt.tight_layout()
    st.pyplot(fig)

with g_col2:
    st.subheader("📈 Solishtirma Diagramma")
    categories = ["Kechikish (ms)", "Yuklama (%)", "Energiya (×100 J)"]
    hop_vals = [hop_lat, hop_load, hop_eng * 100]
    opt_vals = [opt_lat, opt_load, opt_eng * 100]

    x = np.arange(len(categories))
    width = 0.35

    fig2, ax2 = plt.subplots(figsize=(6, 4.8), facecolor="#F9FAFB")
    ax2.set_facecolor("#F9FAFB")

    rects1 = ax2.bar(x - width/2, hop_vals, width, label="Hop Count", color="#2563EB", alpha=0.85)
    rects2 = ax2.bar(x + width/2, opt_vals, width, label="Optimal yo‘l", color="#16A34A", alpha=0.9)

    ax2.set_xticks(x)
    ax2.set_xticklabels(categories, fontsize=9, fontweight="bold")
    ax2.legend(frameon=False)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
  # Ustunlar ustiga qiymatlarni yozish
    for rect in rects1 + rects2:
        h = rect.get_height()
        ax2.annotate(
            f"{h:.0f}",
            xy=(rect.get_x() + rect.get_width() / 2, h),
            xytext=(0, 3), textcoords="offset points",
            ha="center", va="bottom", fontsize=9, fontweight="bold"
        )

    plt.tight_layout()
    st.pyplot(fig2)

# Batafsil jadval
with st.expander("📋 Tarmoqdagi barcha ulanishlar jadvalini ko‘rish"):
    table_data = []
    for u, v, d in G.edges(data=True):
        table_data.append({
            "Ulanish": f"{u} ↔ {v}",
            "Kechikish (ms)": d["latency"],
            "Yuklama (%)": d["load"],
            "Energiya (J)": d["energy"],
            "Hisoblangan Narx (Cost)": round(d["cost"], 2)
        })
    st.dataframe(table_data, use_container_width=True)
