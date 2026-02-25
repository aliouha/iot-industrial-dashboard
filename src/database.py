import sqlite3
import pandas as pd
from datetime import datetime

class SensorDatabase:
    """
    Base de données SQLite pour stocker les mesures des capteurs IoT.
    - Insertion des mesures en temps réel
    - Récupération de l'historique
    - Statistiques par capteur
    """

    def __init__(self, db_path="data/sensors.db"):
        self.db_path = db_path
        self._create_tables()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _create_tables(self):
        """Crée les tables si elles n'existent pas."""
        import os
        os.makedirs("data", exist_ok=True)

        conn = self._get_connection()
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS mesures (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp     TEXT NOT NULL,
                temperature   REAL,
                pression      REAL,
                vibration     REAL,
                consommation  REAL
            )
        """)
        c.execute("""
            CREATE TABLE IF NOT EXISTS alertes (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                capteur   TEXT NOT NULL,
                valeur    REAL NOT NULL,
                seuil     REAL NOT NULL,
                niveau    TEXT NOT NULL,
                message   TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    def insert_mesure(self, data):
        """Insère une nouvelle mesure dans la base."""
        conn = self._get_connection()
        c = conn.cursor()
        c.execute("""
            INSERT INTO mesures
            (timestamp, temperature, pression, vibration, consommation)
            VALUES (?, ?, ?, ?, ?)
        """, (
            data["timestamp"],
            data["temperature"],
            data["pression"],
            data["vibration"],
            data["consommation"]
        ))
        conn.commit()
        conn.close()

    def insert_alerte(self, timestamp, capteur, valeur, seuil, niveau, message):
        """Enregistre une alerte dans la base."""
        conn = self._get_connection()
        c = conn.cursor()
        c.execute("""
            INSERT INTO alertes
            (timestamp, capteur, valeur, seuil, niveau, message)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (timestamp, capteur, valeur, seuil, niveau, message))
        conn.commit()
        conn.close()

    def get_historique(self, n=100):
        """Retourne les n dernières mesures sous forme de DataFrame."""
        conn = self._get_connection()
        df = pd.read_sql_query(
            f"SELECT * FROM mesures ORDER BY id DESC LIMIT {n}",
            conn
        )
        conn.close()
        return df.iloc[::-1].reset_index(drop=True)

    def get_alertes(self, n=20):
        """Retourne les n dernières alertes."""
        conn = self._get_connection()
        df = pd.read_sql_query(
            f"SELECT * FROM alertes ORDER BY id DESC LIMIT {n}",
            conn
        )
        conn.close()
        return df

    def get_stats(self):
        """Retourne les statistiques min/max/moyenne de chaque capteur."""
        conn = self._get_connection()
        df = pd.read_sql_query("""
            SELECT
                ROUND(MIN(temperature), 2)  as temp_min,
                ROUND(MAX(temperature), 2)  as temp_max,
                ROUND(AVG(temperature), 2)  as temp_moy,
                ROUND(MIN(pression), 2)     as pres_min,
                ROUND(MAX(pression), 2)     as pres_max,
                ROUND(AVG(pression), 2)     as pres_moy,
                ROUND(MIN(vibration), 2)    as vib_min,
                ROUND(MAX(vibration), 2)    as vib_max,
                ROUND(AVG(vibration), 2)    as vib_moy,
                ROUND(MIN(consommation), 2) as conso_min,
                ROUND(MAX(consommation), 2) as conso_max,
                ROUND(AVG(consommation), 2) as conso_moy
            FROM mesures
        """, conn)
        conn.close()
        return df

    def count_mesures(self):
        """Retourne le nombre total de mesures enregistrées."""
        conn = self._get_connection()
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM mesures")
        count = c.fetchone()[0]
        conn.close()
        return count

    def clear(self):
        """Vide toutes les tables."""
        conn = self._get_connection()
        c = conn.cursor()
        c.execute("DELETE FROM mesures")
        c.execute("DELETE FROM alertes")
        conn.commit()
        conn.close()