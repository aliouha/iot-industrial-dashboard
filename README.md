# IoT Industrial Dashboard

**Real-time monitoring dashboard for industrial IoT sensors — Temperature, Pressure, Vibration & Power consumption.**

Projet réalisé dans le cadre d'un Master en Automatique et Informatique Industrielle.

> Simulate industrial sensors, store data in SQLite, detect anomalies automatically and visualize everything in a live Streamlit dashboard.

---

## Overview

This project implements a complete **industrial IoT monitoring pipeline** simulating a real production environment. Four sensors are continuously sampled, their data is persisted in a local SQLite database, and an alert engine automatically triggers WARNING and CRITICAL notifications when thresholds are exceeded.

The Streamlit dashboard refreshes every 1–10 seconds (configurable) and provides real-time metrics, trend charts, session statistics and a full alert history — all from a single Python application.

---

## Features

- **4 simulated industrial sensors** — realistic drift, noise and injectable anomalies
- **SQLite database** — persistent storage of all measurements and alerts
- **Automatic alert engine** — WARNING and CRITICAL levels per sensor
- **Live dashboard** — auto-refreshing metrics, 4 trend charts with threshold lines
- **Session statistics** — min / max / average per sensor
- **Alert history** — full log of triggered alerts with timestamps

---

## Sensors & Thresholds

| Capteur | Valeur nominale | WARNING | CRITICAL |
|---|---|---|---|
| 🌡️ Température | 75 °C | > 90 °C | > 100 °C |
| 📊 Pression | 6.0 bar | > 7.5 bar | > 9.0 bar |
| 📳 Vibration | 0.5 g | > 1.0 g | > 1.5 g |
| ⚡ Consommation | 45 kW | > 60 kW | > 70 kW |

---

## Stack Technique

| Domaine | Technologie |
|---|---|
| Langage | Python 3.10+ |
| Interface | Streamlit |
| Base de données | SQLite (stdlib) |
| Visualisation | Matplotlib |
| Traitement données | Pandas, NumPy |

---

## Structure du Projet

```
iot-industrial-dashboard/
├── src/
│   ├── sensor_simulator.py  # Simulation 4 capteurs IoT (bruit, dérive, anomalies)
│   ├── database.py          # Gestion SQLite — mesures et alertes
│   ├── alert_manager.py     # Moteur d'alertes WARNING / CRITICAL
│   └── __init__.py
├── data/                    # Base SQLite générée automatiquement (ignorée par Git)
├── app.py                   # Dashboard Streamlit — point d'entrée
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Installation et Lancement

### 1. Cloner le dépôt

```bash
git clone https://github.com/aliou-harber/iot-industrial-dashboard.git
cd iot-industrial-dashboard
```

### 2. Créer l'environnement virtuel

**Windows :**
```bash
python -m venv venv
.\venv\Scripts\activate
```

**Linux / macOS :**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Lancer le dashboard

```bash
streamlit run app.py
```

Le dashboard est accessible sur `http://localhost:8501`.

---

## Utilisation

Une fois le dashboard lancé :

**Contrôle simulation** — ajuster la fréquence de rafraîchissement (1 à 10 secondes) via le slider dans la sidebar.

**Injection d'anomalies** — cocher les cases "Anomalie" par capteur pour simuler un défaut en temps réel et observer le déclenchement des alertes WARNING puis CRITICAL.

**Historique** — choisir le nombre de points affichés sur les graphiques (20 à 200 mesures).

**Reset** — le bouton "Vider la base de données" remet les statistiques à zéro.

---

## Architecture

```
Simulation capteurs (sensor_simulator.py)
          ↓  mesure toutes les N secondes
Base SQLite (database.py)
          ↓  stockage mesures + alertes
Moteur d'alertes (alert_manager.py)
          ↓  comparaison aux seuils
Dashboard Streamlit (app.py)
          ↓  affichage temps réel
Opérateur / Technicien
```

---

## Résultats

Le système détecte les anomalies en moins d'un cycle de rafraîchissement. Les tests montrent :

- **Température** — passage en WARNING à +25°C au-dessus du nominal, CRITICAL à +35°C
- **Vibration** — détection immédiate d'un défaut mécanique simulé (x3 amplitude nominale)
- **Consommation** — alerte de surcharge électrique déclenchée en moins de 2 secondes
- **Historique SQLite** — persistance des données entre les sessions, exportable en CSV via Pandas

---

## Extension possible — Matériel réel

Pour passer de la simulation à un vrai système IoT, il suffit de remplacer `sensor_simulator.py` par une lecture matérielle :

```python
# Simulation (actuel)
data = sim.read()

# Raspberry Pi + capteurs réels
import board, adafruit_dht, adafruit_adxl34x
data = {
    "temperature"  : dht.temperature,
    "vibration"    : adxl.acceleration[0],
    ...
}
```

Tout le reste — base de données, alertes, dashboard — reste identique.

---

## Auteur

**Aliou Harber**
Master Automatique et Informatique Industrielle

[LinkedIn](https://linkedin.com/in/aliou-harber) · [GitHub](https://github.com/aliou-harber)

---

*Les contributions sont les bienvenues via Pull Request.*