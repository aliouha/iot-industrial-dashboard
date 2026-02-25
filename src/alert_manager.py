
from datetime import datetime

class AlertManager:
    """
    Gestionnaire d'alertes IoT.
    Vérifie les seuils et génère des alertes WARNING et CRITICAL.
    """

    def __init__(self, thresholds):
        """
        thresholds : dictionnaire des seuils par capteur
        {
            "temperature": {"warning": 90.0, "critical": 100.0},
            ...
        }
        """
        self.thresholds = thresholds
        self.active_alerts = {}  # alertes en cours

    def check(self, data):
        """
        Vérifie toutes les valeurs et retourne la liste des alertes.
        data : dictionnaire des mesures actuelles
        """
        alertes = []
        capteurs = ["temperature", "pression", "vibration", "consommation"]

        labels = {
            "temperature"  : "Température",
            "pression"     : "Pression",
            "vibration"    : "Vibration",
            "consommation" : "Consommation électrique"
        }

        units = {
            "temperature"  : "°C",
            "pression"     : "bar",
            "vibration"    : "g",
            "consommation" : "kW"
        }

        for capteur in capteurs:
            valeur  = data[capteur]
            seuils  = self.thresholds[capteur]
            label   = labels[capteur]
            unit    = units[capteur]

            if valeur >= seuils["critical"]:
                alertes.append({
                    "timestamp" : data["timestamp"],
                    "capteur"   : label,
                    "valeur"    : valeur,
                    "seuil"     : seuils["critical"],
                    "niveau"    : "CRITICAL",
                    "message"   : (f"🔴 CRITICAL — {label} : {valeur} {unit} "
                                   f"(seuil : {seuils['critical']} {unit})")
                })
                self.active_alerts[capteur] = "CRITICAL"

            elif valeur >= seuils["warning"]:
                alertes.append({
                    "timestamp" : data["timestamp"],
                    "capteur"   : label,
                    "valeur"    : valeur,
                    "seuil"     : seuils["warning"],
                    "niveau"    : "WARNING",
                    "message"   : (f"🟡 WARNING — {label} : {valeur} {unit} "
                                   f"(seuil : {seuils['warning']} {unit})")
                })
                self.active_alerts[capteur] = "WARNING"

            else:
                # Retour à la normale
                if capteur in self.active_alerts:
                    del self.active_alerts[capteur]

        return alertes

    def get_status(self, data):
        """
        Retourne le statut global de la machine.
        CRITICAL > WARNING > NORMAL
        """
        alertes = self.check(data)
        niveaux = [a["niveau"] for a in alertes]

        if "CRITICAL" in niveaux:
            return "CRITICAL", "🔴 ÉTAT CRITIQUE — Intervention requise"
        elif "WARNING" in niveaux:
            return "WARNING",  "🟡 AVERTISSEMENT — Surveillance renforcée"
        else:
            return "NORMAL",   "🟢 FONCTIONNEMENT NORMAL"

    def get_color(self, capteur, valeur):
        """Retourne la couleur selon le niveau d'alerte."""
        seuils = self.thresholds[capteur]
        if valeur >= seuils["critical"]:
            return "#e74c3c"   # rouge
        elif valeur >= seuils["warning"]:
            return "#f79b2e"   # orange
        else:
            return "#2ecc71"   # vert