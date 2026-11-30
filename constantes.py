from pathlib import Path

DOSSIER_PROJET = Path(__file__).resolve().parent
CHEMIN_DONNEES = DOSSIER_PROJET / "data" / "export.csv.gz"
if not CHEMIN_DONNEES.is_file():
    CHEMIN_DONNEES = DOSSIER_PROJET / "data" / "export.csv"

NOMS_FACTEURS = {
    "secteur": "Secteur", "jour_semaine": "Jour", "heure": "Heure",
    "tranche_age": "Tranche d’âge", "sexe": "Sexe"
}

SECTEURS = ["77th Street", "Central", "Devonshire", "Foothill", "Harbor",
            "Hollenbeck", "Hollywood", "Mission", "N Hollywood", "Newton",
            "Northeast", "Olympic", "Pacific", "Rampart", "Southeast",
            "Southwest", "Topanga", "Van Nuys", "West LA", "West Valley", "Wilshire"]

JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]

SEXES = {"Femme": "F", "Homme": "M"}