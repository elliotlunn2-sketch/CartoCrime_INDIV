import customtkinter as ctk
from tkinter import filedialog, messagebox
from exportation import Exportation
from Interface.formulaire import Formulaire
from Interface.resultats import Resultats
from chargeur_donnees import ChargeurDonnees
from risk_calculator import CalculateurRisque
from graphiques import Graphiques
from comparateur_scenarios import ComparateurScenarios

#Classe App, arrange et presente l'interface pratique.
class App (ctk.CTk):
    def __init__(self, donnees):
        super().__init__()

        #Données déjà chargées et validées par main.py.
        self.donnees = donnees
        self.calculateur = CalculateurRisque(donnees)
        self.graphiques = Graphiques(donnees)
        self.comparateur = ComparateurScenarios(self.calculateur)

        # Scenarios de comparaison
        self.scenario1 = None
        self.dernier_scenario = None

        #condition initiales
        self.title("CartoCrime 2.0")
        self.geometry("1200x700")
        self.minsize(400, 300)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)


        #Création des figures
        figures = {
            "Jour × heure": self.graphiques.carte_chaleur(),
            "Par heure": self.graphiques.par_heure(),
            "Par secteur": self.graphiques.par_secteur(),
            "Par lieu": self.graphiques.par_lieu(),
            "Par âge": self.graphiques.par_age(),
        }

        #Création des panneau formulaire et résultats
        secteurs = sorted(donnees["secteur"].unique())
        self.left_panel = Formulaire(self, on_analyser=self.analyser, secteurs=secteurs)
        self.right_panel  = Resultats(self, figures)     
        self.left_panel.grid(row=0, column=0, sticky="ns", padx=15, pady=15)
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=(0, 15), pady=15)
        self.bouton_export = ctk.CTkButton(
            self.left_panel, text="Exporter le rapport", state="disabled"
        )
        self.bouton_export.grid(column=0, padx=20, pady=10)

        #Bouton pour memoriser le premier scenario.
        self.bouton_comparaison = ctk.CTkButton(
            self.left_panel,
            text="Mémoriser le scénario 1",
            state="disabled",
            command=self.memoriser_scenario
        )

        self.bouton_comparaison.grid(
            column=0,
            padx=20,
            pady=10
        )

        # Texte inidquant le scenario memoriser.
        self.label_comparaison=ctk.CTkLabel(
            self.left_panel,
            text="Aucun scénario mémorisé",
            font=("Segoe UI", 12),
            wraplength=220
        )

        self.label_comparaison.grid(
            column=0,
            padx=20,
            pady=5
        )


    def analyser(self, scenario):
        try:
            resultat = self.calculateur.calculer_indice(scenario)
            top, source_top = self.calculateur.top_crimes(scenario, avec_source=True)
            figure_top = self.graphiques.top_5(top, source_top)
            figure = self.graphiques.carte_chaleur(scenario)

            preparation = None
            if self.scenario1 is not None:
                preparation = self.preparer_comparaison(scenario)

            self.right_panel.afficher(resultat, top, figure, figure_top, selectionner=(self.scenario1 is None))
            self.bouton_export.configure(
                text="Exporter le rapport",
                state="normal",
                command=lambda: self.exporter_rapport(scenario, resultat, top, source_top)
            )
            if preparation is not None:
                comparaison, figure_indices, figure_contributions = preparation
                self.right_panel.afficher_comparaison(
                    comparaison, figure_indices, figure_contributions
                )
                self.bouton_export.configure(
                    text="Exporter la comparaison",
                    command=lambda 
                    c=comparaison:
                        self.exporter_comparaison(c["scenario1"], c["scenario2"], c)
                )

            # Section pour comparateur
            self.dernier_scenario = scenario.copy()
            self.bouton_comparaison.configure(state="normal")
        except ValueError as erreur:
            messagebox.showerror("Analyse impossible", str(erreur), parent=self)

    def preparer_comparaison(self, scenario):
            comparaison = self.comparateur.comparer(self.scenario1, scenario)
            figure_indices = self.graphiques.comparer_indices(comparaison)
            figure_contributions = None
            if comparaison["contributions"] is not None:
                figure_contributions = self.graphiques.graphique_contributions(comparaison)
            return comparaison, figure_indices, figure_contributions


    def exporter_rapport(self, scenario, resultat, top, source_top):
        chemin = filedialog.asksaveasfilename(
            title="Enregistrer le rapport",
            initialfile="rapport_cartocrime.txt",
            defaultextension=".txt",
            filetypes=[("Fichier texte", "*.txt")]
        )
        if chemin:
            try:
                Exportation().exporter(chemin, scenario, resultat, top, self.donnees, source_top)
            except OSError as erreur:
                messagebox.showerror("Exportation impossible", str(erreur), parent=self)


    def exporter_comparaison(self, scenario1, scenario2, comparaison):
        chemin = filedialog.asksaveasfilename(
                    title="Enregistrer la comparaison",
                    initialfile="comparaison_cartocrime.txt",
                    defaultextension=".txt",
                    filetypes=[("Fichier texte", "*.txt")]
        )
        if chemin:
            try:
                Exportation().exporter_comparaison(
                    chemin, scenario1, scenario2, comparaison, self.donnees)
            except OSError as erreur:
                messagebox.showerror("Exportation impossible", str(erreur), parent=self)


    def memoriser_scenario(self):
        if self.scenario1 is None:
            
            if self.dernier_scenario is None:
                return
            # Memoriser une copie du dernier scenario
            self.scenario1 = self.dernier_scenario.copy()

            self.bouton_comparaison.configure(
                text="Effacer le scénario 1"
            )

            self.label_comparaison.configure(
                text=(
                    f"Scénario 1 mémorisé\n"
                    f"{self.scenario1["secteur"]} - "
                    f"{self.scenario1["heure"]} h"
                )
            )

        else:
            self.scenario1 = None

            self.bouton_comparaison.configure(
                text="Mémoriser le scénario 1"
            )

            self.label_comparaison.configure(
                text="Aucun scénario mémorisé"
            )

            self.right_panel.vider_comparaison()

            if self.dernier_scenario is not None:
                self.analyser(self.dernier_scenario)