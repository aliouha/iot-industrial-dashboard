import numpy as np
import random
from datetime import datetime

class SensorSimulator:
    """
    Simule 4 capteurs industriels IoT :
    - Température      (°C)
    - Pression         (bar)
    - Vibration        (g)
    - Consommation     (kW)
    """

    def __init__(self):
        # Valeurs nominales de chaque capteur
        self.nominal = {
            "temperature"  : 75.0,
            "pression"     : 6.0,
            "vibration"    : 0.5,
            "consommation" : 45.0
        }

        # Valeurs courantes (évoluent dans le temps)
        self.current = self.nominal.copy()

        # Compteur pour simuler des dérives progressives
        self.tick = 0

        # Etat anomalie par capteur
        self.anomaly_mode = {
            "temperature"  : False,
            "pression"     : False,
            "vibration"    : False,
            "consommation" : False
        }

    def set_anomaly(self, sensor, active):
        """Active ou désactive une anomalie sur un capteur."""
        self.anomaly_mode[sensor] = active

    def _next_value(self, sensor, nominal, noise, drift_amp, anomaly_delta):
        """
        Génère la prochaine valeur d'un capteur.
        noise       : bruit aléatoire normal
        drift_amp   : amplitude de dérive sinusoïdale lente
        anomaly_delta: valeur ajoutée en cas d'anomalie
        """
        # Dérive sinusoïdale lente (simule variations process)
        drift = drift_amp * np.sin(self.tick / 60.0)

        # Bruit gaussien capteur
        bruit = np.random.normal(0, noise)

        # Anomalie
        anomaly = anomaly_delta if self.anomaly_mode[sensor] else 0.0

        value = nominal + drift + bruit + anomaly
        return round(value, 3)

    def read(self):
        """
        Lit tous les capteurs et retourne un dictionnaire
        avec timestamp + valeurs.
        """
        self.tick += 1

        data = {
            "timestamp"    : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "temperature"  : self._next_value("temperature",  75.0,  0.5,  3.0,  25.0),
            "pression"     : self._next_value("pression",      6.0,  0.05, 0.3,   2.5),
            "vibration"    : self._next_value("vibration",     0.5,  0.02, 0.05,  1.2),
            "consommation" : self._next_value("consommation", 45.0,  0.8,  4.0,  20.0)
        }

        return data

    def get_units(self):
        return {
            "temperature"  : "°C",
            "pression"     : "bar",
            "vibration"    : "g",
            "consommation" : "kW"
        }

    def get_thresholds(self):
        """Seuils d'alerte WARNING et CRITICAL."""
        return {
            "temperature"  : {"warning": 90.0,  "critical": 100.0},
            "pression"     : {"warning":  7.5,  "critical":   9.0},
            "vibration"    : {"warning":  1.0,  "critical":   1.5},
            "consommation" : {"warning": 60.0,  "critical":  70.0}
        }