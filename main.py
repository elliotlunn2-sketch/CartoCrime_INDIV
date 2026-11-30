from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk
from Interface.app import App
from chargeur_donnees import ChargeurDonnees
from constantes import DOSSIER_PROJET, CHEMIN_DONNEES

def main():
    ctk.set_appearance_mode("dark")
    theme = DOSSIER_PROJET / "assets" / "theme.json"
    if theme.is_file():
        try:
            ctk.set_default_color_theme(str(theme))
        except (OSError, ValueError):
            ctk.set_default_color_theme("blue")
            messagebox.showwarning("Thème", "Thème personnalisé illisible : thème par défaut utilisé.")
    else:
        ctk.set_default_color_theme("blue")
        messagebox.showwarning("Thème", "Thème personnalisé absent : thème par défaut utilisé.")

    chemin = CHEMIN_DONNEES
    if not chemin.is_file():
        messagebox.showwarning("Données absentes", "Sélectionnez le fichier de données CSV ou CSV.GZ.")
        selection = filedialog.askopenfilename(
            title="Choisir les données CartoCrime",
            filetypes=[("Fichiers CSV", "*.csv *.csv.gz"), ("Tous les fichiers", "*.*")]
        )
        if not selection:
            return
        chemin = Path(selection)

    try:
        donnees = ChargeurDonnees(chemin).charger()
    except (OSError, ValueError, EOFError) as erreur:
        messagebox.showerror("Chargement impossible", str(erreur))
        return

    app = App(donnees)
    app.mainloop()

if __name__ == "__main__":
    main()