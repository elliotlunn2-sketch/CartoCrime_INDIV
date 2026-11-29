import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from constantes import NOMS_FACTEURS

COULEURS = {"faible": "#16a34a", "moyen": "#ca8a04", "élevé": "#dc2626"}


class Resultats(ctk.CTkFrame):
    def __init__(self, master, figures):
        super().__init__(master, corner_radius=15)
        self.grid_columnconfigure(0, weight=1)

        # crée et place la carte de l'indice
        self.carte = ctk.CTkFrame(self, corner_radius=20, fg_color="gray25")
        self.carte.grid(row=0, column=0, sticky="ew", padx=30, pady=(30, 15))
        self.carte.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        #texte de l'indice sur la carte
        self.indice = ctk.CTkLabel(self.carte, text="—", font=("Segoe UI", 17,), text_color="white", wraplength=720)
        self.indice.grid(row=1, column=0, pady=(0, 25))

        #Texte initiale
        self.categorie = ctk.CTkLabel(self.carte, text="Remplissez le scénario à analyser", font=("Segoe UI", 30, "bold"), text_color="white")
        self.categorie.grid(row=0, column=0, pady=(25, 0))

        #Onglets des graphiques
        self.onglets = ctk.CTkTabview(self)
        self.onglets.grid(row=1, column=0, sticky="nsew", padx=30, pady=(0, 20))

        self.canvas = {}
        for nom, figure in figures.items():
            self.onglets.add(nom)
            self._placer_figure(nom, figure)

        self.onglets.add("Top 5")

        self.onglets.add("Comparaison")
        self.onglets.add("Contributions")

        self.message_comparaison = ctk.CTkLabel(
            self.onglets.tab("Comparaison"),
            text="Mémorisez un scénario, puis analysez-en un deuxième.",
            font=("Segoe UI", 16),
            wraplength=600
        )

        self.message_comparaison.pack(expand=True, padx=20, pady=20)

        self.message_contributions = ctk.CTkLabel(
            self.onglets.tab("Contributions"),
            text="Aucune comparaison active.",
            font=("Segoe UI", 16),
            wraplength=600
        )
        self.message_contributions.pack(expand=True, padx=20, pady=20)


    #Place les graphiques
    def _placer_figure(self, onglet, figure):
        if onglet in self.canvas:
            self.canvas[onglet].get_tk_widget().destroy()

        canvas = FigureCanvasTkAgg(figure, master=self.onglets.tab(onglet))
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

        self.canvas[onglet] = canvas


    #affichage de la carte de résultats
    def afficher(self, resultat, top, figure, figure_top, selectionner=True):
        couleur = COULEURS.get(resultat.categorie, "gray25")
        self.carte.configure(fg_color=couleur)
        self.categorie.configure(text=f"Indice de fréquence : {resultat.categorie}")
        ecart = (resultat.indice_brut - 1) * 100
        facteur = NOMS_FACTEURS.get(resultat.facteur_dominant, resultat.facteur_dominant)
        phrase = (f"Indice : {resultat.indice:.2f} | Écart à la référence : {ecart:+.2f} %\n"
                  f"Facteur dominant : {facteur}\n"
                  "Fréquences historiques, non probabilité personnelle.")
        if resultat.facteurs_ignores:
            noms = [NOMS_FACTEURS.get(f, f) for f in resultat.facteurs_ignores]
            phrase += f"\nFacteurs non calculés : {', '.join(noms)}"

        self.indice.configure(text=phrase)
        self._placer_figure("Jour × heure", figure)
        self._placer_figure("Top 5", figure_top)
        if selectionner:
            self.onglets.set("Jour × heure")


    def afficher_comparaison(self, comparaison, figure_indices, figure_contributions):
        self.vider_comparaison()

        resultat1 = comparaison["resultat1"]
        resultat2 = comparaison["resultat2"]
        pourcentage = comparaison["difference_pourcentage"]

        # Determiner la couleur selon la variation de l'inidce.
        if comparaison["difference"] > 0:
            couleur = COULEURS["élevé"]
        elif comparaison["difference"] < 0:
            couleur = COULEURS["faible"]
        else:
            couleur = COULEURS["moyen"]

        self.carte.configure(fg_color=couleur)
        self.categorie.configure(text="Comparaison de scénarios")

        facteur1 = NOMS_FACTEURS.get(resultat1.facteur_dominant, resultat1.facteur_dominant)
        facteur2 = NOMS_FACTEURS.get(resultat2.facteur_dominant, resultat2.facteur_dominant)

        phrase = (
            f"Scénario 1 : {resultat1.indice:.2f} ({resultat1.categorie}) - Facteur dominant : {facteur1}\n"
            f"Scénario 2 : {resultat2.indice:.2f} ({resultat2.categorie}) - Facteur dominant : {facteur2}\n"
        )

        if pourcentage is not None:
            phrase += f"Variation de l'indice : {pourcentage:+.2f} %\n"
        else:
            phrase += "Variation relative indisponible.\n"
        phrase += "Fréquences historiques, non probabilité personnelle."

        if comparaison["contributions"] is None:
            phrase += "\nAttention : vérifier les facteurs comparables."
        for rang, resultat in enumerate([resultat1, resultat2], start=1):
            if resultat.facteurs_ignores:
                noms = [NOMS_FACTEURS.get(f, f) for f in resultat.facteurs_ignores]
                phrase += f"\nS{rang} — Facteurs non calculés : {', '.join(noms)}"

        self.indice.configure(text=phrase)

        # Selectionner automatiquement l'onglet de comparaison
        self.onglets.set("Comparaison")

        # Affcher le graphique qui compare.
        self.message_comparaison.pack_forget()
        self._placer_figure("Comparaison", figure_indices)

        # Affciher les contributions.
        if figure_contributions is not None:
            self.message_contributions.pack_forget()
            self._placer_figure("Contributions", figure_contributions)
        else:
            self.message_contributions.configure(
                text=comparaison["erreur_decomposition"]
            )

            self.message_contributions.pack(
                expand=True,
                padx=20,
                pady=20
            )


    def vider_comparaison(self):
        for onglet in ["Comparaison", "Contributions"]:
            if onglet in self.canvas:
                self.canvas[onglet].get_tk_widget().destroy()
                del self.canvas[onglet]

        self.message_comparaison.pack(expand=True, padx=20, pady=20)
        self.message_contributions.configure(text="Aucune comparaison active.")
        self.message_contributions.pack(expand=True, padx=20, pady=20)
