from constantes import JOURS, SEXES, NOMS_FACTEURS

class Exportation:
    def _ecrire_scenario(self, fichier, scenario):
        sexes = {code: nom for nom, code in SEXES.items()}
        fichier.write(f"Secteur : {scenario['secteur']}\n")
        fichier.write(f"Jour : {JOURS[scenario['jour_semaine']]}\n")
        fichier.write(f"Heure : {scenario['heure']} h\n")
        fichier.write(f"Âge  : {scenario['age']} ans\n")
        fichier.write(f"Sexe : {sexes.get(scenario['sexe'], scenario['sexe'])}\n")

    def _ecrire_resultat(self, fichier, resultat):
        facteur = NOMS_FACTEURS.get(resultat.facteur_dominant, resultat.facteur_dominant)
        fichier.write(f"Indice de fréquence relative : {resultat.indice:.2f}\n")
        fichier.write(f"Catégorie : {resultat.categorie}\n")
        fichier.write(f"Facteur dominant : {facteur}\n")
        if resultat.facteurs_ignores:
            noms = [NOMS_FACTEURS.get(f,f) for f in resultat.facteurs_ignores]
            fichier.write(f"Facteurs non calculés : {', '.join(noms)}\n")

    def _ecrire_source(self, fichier, donnees):
        debut = donnees["date"].min().strftime("%Y-%m-%d")
        fin = donnees["date"].max().strftime("%Y-%m-%d")
        fichier.write("\nDONNÉES UTILISÉES\n")
        fichier.write("Source : données ouvertes du LAPD\n")
        fichier.write(f"Période : du {debut} au {fin}\n")
        fichier.write(f"Nombre total de crimes chargés : {len(donnees)}\n")
        fichier.write(
            "\nIndice descriptif de fréquences historiques, et non probabilité personnelle d'être victime d'un crime."
            " Référence du modèle : 1.00.\n"
        )

    def exporter(self, chemin, scenario, resultat, top_crimes, donnees, source_top=None):
           with open(chemin, "w", encoding="utf-8") as fichier:
            fichier.write("RAPPORT CARTOCRIME\n\nSCÉNARIO\n")
            self._ecrire_scenario(fichier, scenario)
            fichier.write("\nRÉSULTATS\n")
            self._ecrire_resultat(fichier, resultat)
            fichier.write("\nTOP 5 DES CRIMES\n")
            if source_top is not None:
                fichier.write(f"Source du classement : {source_top}\n")
            else:
                fichier.write("Si moins de 30 incidents, classement du secteur entier.\n")
            if top_crimes.empty:
                fichier.write("Aucune donnée disponible.\n")
            for crime, nombre in top_crimes.items():
                fichier.write(f"{crime} : {nombre}\n")
            self._ecrire_source(fichier, donnees)


    def exporter_comparaison(self, chemin, scenario1, scenario2, comparaison, donnees):
        with open(chemin, "w", encoding="utf-8") as fichier:

            fichier.write("RAPPORT DE COMPARAISON CARTOCRIME\n\n")

            fichier.write("SCÉNARIO 1\n")
            self._ecrire_scenario(fichier, scenario1)
            self._ecrire_resultat(fichier, comparaison["resultat1"])

            fichier.write("\nSCÉNARIO 2\n")
            self._ecrire_scenario(fichier, scenario2)
            self._ecrire_resultat(fichier, comparaison["resultat2"])

            fichier.write("\nCOMPARAISON DES INDICES\n")
            fichier.write(f"Différence : {comparaison['difference']:+.2f}\n")

            pourcentage = comparaison["difference_pourcentage"]
            if pourcentage is not None:
                fichier.write(f"Variation relative : {pourcentage:+.2f} %\n")
            else:
                fichier.write(f"Variation relative indisponible.\n")
            fichier.write("Calculs sur les indices non arrondis.\n")

            fichier.write("\nCONTRIBUTIONS LOGARITHMIQUES (×100)\n")
            contributions = comparaison["contributions"]

            if contributions is not None:
                for facteur, valeur in contributions.items():
                    nom = NOMS_FACTEURS.get(facteur, facteur)
                    fichier.write(f"{nom} : {valeur:+.2f}\n")
            else:
                fichier.write(f"{comparaison['erreur_decomposition']}\n")
                fichier.write("Les indices peuvent utiliser des facteurs différents.\n")
            self._ecrire_source(fichier, donnees)