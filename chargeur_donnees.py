import pandas as pd
import numpy as np

class ChargeurDonnees:
    """Classe pour charger les données du csv"""

    def __init__(self, chemin):
        self.chemin = chemin
        self.donnees = None

    def charger(self):
        #Lire seulement les colonnes utiles, car il a beaucoup de colonnes.
        df = pd.read_csv(self.chemin, usecols=["DATE OCC", "TIME OCC", "AREA NAME", "Premis Desc", "Crm Cd Desc", "Vict Age", "Vict Sex"])  

        #Le renommer pour que ça soit comme risk_calculator s'attend.
        df = df.rename(columns={"AREA NAME": "secteur", "Premis Desc": "type_lieu", "Crm Cd Desc": "type_crime", "Vict Age": "age", "Vict Sex": "sexe"})

        #Date, jour de la semaine (0 = lundi) et heure (2200 devient 22).
        df["date"] = pd.to_datetime(df["DATE OCC"], format="%Y %b %d %I:%M:%S %p", errors="coerce")
        df["jour_semaine"] = df["date"].dt.dayofweek
        horaire = pd.to_numeric(df["TIME OCC"], errors='coerce')
        heures = horaire // 100
        minutes = horaire % 100
        valides = (horaire % 1 == 0) & heures.between(0, 23) & minutes.between(0, 59)
        df["heure"] = heures.where(valides)

        #Retirer les dates et les heures invalides.
        df = df.dropna(subset=["date", "heure"]).copy()
        df["heure"] = df["heure"].astype(int)
        df["jour_semaine"] = df["jour_semaine"].astype(int)

        #Mettre les ages invalides au vide, mais on garde la ligne
        df["age"] = pd.to_numeric(df["age"], errors="coerce")
        df.loc[(df["age"] <= 0) | (df["age"] > 100), "age"] = np.nan

        #On garde les sexe F et M puis le reste devient X
        df.loc[~df["sexe"].isin(["F", "M"]), "sexe"] = "X"

        #On remplace les valeurs manquantes seulement dans les colonnes de texte
        colonnes_texte = ["secteur", "type_lieu", "type_crime"]
        df[colonnes_texte] = df[colonnes_texte].fillna("INCONNU")

        #Pour garder seulement les colonnes qu'on a besoin dans le calculateur de risque.
        df = df[["date", "jour_semaine", "heure", "secteur", "type_lieu", "type_crime", "age", "sexe"]]

        if df.empty:
            raise ValueError("Aucune donnée valide après le nettoyage du fichier CSV.")

        self.donnees = df.reset_index(drop=True)
        return self.donnees

    def secteurs(self):
        return sorted(self.donnees["secteur"].unique())

    def types_lieux(self):
        return sorted(self.donnees["type_lieu"].unique())