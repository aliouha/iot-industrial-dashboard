import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import time
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from sensor_simulator import SensorSimulator
from database         import SensorDatabase
from alert_manager    import AlertManager

# ── Configuration page ────────────────────────────────────────────
st.set_page_config(
    page_title="IoT Industrial Dashboard",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 IoT Industrial Dashboard")
st.markdown("Surveillance temps réel de capteurs industriels — Température · Pression · Vibration · Consommation")

# ── Initialisation ────────────────────────────────────────────────
@st.cache_resource
def init_systems():
    sim = SensorSimulator()
    db  = SensorDatabase()
    alm = AlertManager(sim.get_thresholds())
    return sim, db, alm

sim, db, alm = init_systems()

# ── Sidebar ───────────────────────────────────────────────────────
st.sidebar.header("⚙️ Contrôle Simulation")

refresh = st.sidebar.slider("Rafraîchissement (secondes)", 1, 10, 2)

st.sidebar.markdown("---")
st.sidebar.header("💥 Injecter Anomalies")

anom_temp  = st.sidebar.checkbox("🌡️ Anomalie Température")
anom_pres  = st.sidebar.checkbox("📊 Anomalie Pression")
anom_vib   = st.sidebar.checkbox("📳 Anomalie Vibration")
anom_conso = st.sidebar.checkbox("⚡ Anomalie Consommation")

sim.set_anomaly("temperature",  anom_temp)
sim.set_anomaly("pression",     anom_pres)
sim.set_anomaly("vibration",    anom_vib)
sim.set_anomaly("consommation", anom_conso)

st.sidebar.markdown("---")
st.sidebar.header("📊 Historique")
n_points = st.sidebar.slider("Points affichés", 20, 200, 60)

st.sidebar.markdown("---")
if st.sidebar.button("🗑️ Vider la base de données"):
    db.clear()
    st.sidebar.success("Base vidée !")

# ── Lecture capteur ───────────────────────────────────────────────
data = sim.read()
db.insert_mesure(data)

# Vérification alertes
alertes      = alm.check(data)
statut_code, statut_msg = alm.get_status(data)

# Sauvegarde alertes en base
for alerte in alertes:
    db.insert_alerte(
        alerte["timestamp"],
        alerte["capteur"],
        alerte["valeur"],
        alerte["seuil"],
        alerte["niveau"],
        alerte["message"]
    )

# ── Bandeau statut global ─────────────────────────────────────────
if statut_code == "CRITICAL":
    st.error(statut_msg)
elif statut_code == "WARNING":
    st.warning(statut_msg)
else:
    st.success(statut_msg)

# ── Métriques temps réel ──────────────────────────────────────────
st.subheader("📡 Valeurs Temps Réel")
units      = sim.get_units()
thresholds = sim.get_thresholds()

col1, col2, col3, col4 = st.columns(4)
cols    = [col1, col2, col3, col4]
capteurs = ["temperature", "pression", "vibration", "consommation"]
icons    = ["🌡️", "📊", "📳", "⚡"]
labels   = ["Température", "Pression", "Vibration", "Consommation"]

for i, capteur in enumerate(capteurs):
    valeur = data[capteur]
    unit   = units[capteur]
    seuils = thresholds[capteur]
    delta  = None

    if valeur >= seuils["critical"]:
        delta = "🔴 CRITICAL"
    elif valeur >= seuils["warning"]:
        delta = "🟡 WARNING"
    else:
        delta = "🟢 Normal"

    cols[i].metric(
        label = f"{icons[i]} {labels[i]}",
        value = f"{valeur} {unit}",
        delta = delta
    )

st.markdown("---")

# ── Alertes actives ───────────────────────────────────────────────
if alertes:
    st.subheader("🚨 Alertes Actives")
    for alerte in alertes:
        if alerte["niveau"] == "CRITICAL":
            st.error(alerte["message"])
        else:
            st.warning(alerte["message"])
    st.markdown("---")

# ── Graphiques historique ─────────────────────────────────────────
st.subheader("📈 Historique des Mesures")
df = db.get_historique(n=n_points)

if len(df) >= 2:
    fig, axes = plt.subplots(2, 2, figsize=(14, 8))
    fig.patch.set_facecolor('#0f1117')

    configs = [
        ("temperature",  "Température (°C)",     "#4a9edd", axes[0,0]),
        ("pression",     "Pression (bar)",        "#9b59b6", axes[0,1]),
        ("vibration",    "Vibration (g)",         "#f79b2e", axes[1,0]),
        ("consommation", "Consommation (kW)",     "#2ecc71", axes[1,1]),
    ]

    for capteur, ylabel, color, ax in configs:
        ax.set_facecolor('#1c2128')
        ax.tick_params(colors='white', labelsize=8)
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')
        for spine in ax.spines.values():
            spine.set_edgecolor('#30363d')

        vals   = df[capteur].values
        x      = range(len(vals))
        seuils = thresholds[capteur]

        # Courbe principale
        ax.plot(x, vals, color=color, linewidth=1.5, label=ylabel)

        # Seuils
        ax.axhline(y=seuils["warning"],  color="#f79b2e",
                   linewidth=1, linestyle="--", alpha=0.8,
                   label=f"Warning ({seuils['warning']})")
        ax.axhline(y=seuils["critical"], color="#e74c3c",
                   linewidth=1, linestyle="--", alpha=0.8,
                   label=f"Critical ({seuils['critical']})")

        # Zone critique colorée
        ax.fill_between(x, seuils["critical"],
                        max(max(vals), seuils["critical"]) + 1,
                        alpha=0.08, color="#e74c3c")

        ax.set_ylabel(ylabel, color='white', fontsize=9)
        ax.set_xlabel("Mesures", color='white', fontsize=8)
        ax.legend(facecolor='#1c2128', labelcolor='white',
                  fontsize=7, loc='upper left')
        ax.grid(True, alpha=0.15, color='#30363d')
        ax.set_title(ylabel, color='white', fontsize=10, fontweight='bold')

    plt.tight_layout()
    st.pyplot(fig)
else:
    st.info("⏳ Collecte des données en cours...")

st.markdown("---")

# ── Statistiques ─────────────────────────────────────────────────
st.subheader("📊 Statistiques Session")
total = db.count_mesures()
st.caption(f"Total mesures enregistrées : {total}")

stats = db.get_stats()
if not stats.empty:
    col1, col2, col3, col4 = st.columns(4)
    col1.markdown("**🌡️ Température**")
    col1.markdown(f"Min : `{stats['temp_min'][0]}°C`")
    col1.markdown(f"Max : `{stats['temp_max'][0]}°C`")
    col1.markdown(f"Moy : `{stats['temp_moy'][0]}°C`")

    col2.markdown("**📊 Pression**")
    col2.markdown(f"Min : `{stats['pres_min'][0]} bar`")
    col2.markdown(f"Max : `{stats['pres_max'][0]} bar`")
    col2.markdown(f"Moy : `{stats['pres_moy'][0]} bar`")

    col3.markdown("**📳 Vibration**")
    col3.markdown(f"Min : `{stats['vib_min'][0]} g`")
    col3.markdown(f"Max : `{stats['vib_max'][0]} g`")
    col3.markdown(f"Moy : `{stats['vib_moy'][0]} g`")

    col4.markdown("**⚡ Consommation**")
    col4.markdown(f"Min : `{stats['conso_min'][0]} kW`")
    col4.markdown(f"Max : `{stats['conso_max'][0]} kW`")
    col4.markdown(f"Moy : `{stats['conso_moy'][0]} kW`")

st.markdown("---")

# ── Historique alertes ────────────────────────────────────────────
with st.expander("🗂️ Historique des Alertes"):
    df_alertes = db.get_alertes(n=20)
    if df_alertes.empty:
        st.info("Aucune alerte enregistrée.")
    else:
        st.dataframe(df_alertes[["timestamp","capteur","valeur","niveau","message"]],
                     use_container_width=True)

# ── Auto-refresh ──────────────────────────────────────────────────
time.sleep(refresh)
st.rerun()