from chargeur_donnees import ChargeurDonnees
from constantes import CHEMIN_DONNEES
from risk_calculator import CalculateurRisque
from comparateur_scenarios import ComparateurScenarios

#Charger les dpnnées et créer le calculateur de risque
donnees = ChargeurDonnees(CHEMIN_DONNEES).charger()
calculateur = CalculateurRisque(donnees)

# Créer le comparateur de scénarios
comparateur = ComparateurScenarios(calculateur)

# Scenarios:
scenario1 = {
    "secteur": "Hollywood",
    "jour_semaine": 5,
    "heure": 9,
    "sexe": "M",
    "age": 25,
}

scenario2 = {
    "secteur": "Pacific",
    "jour_semaine": 5,
    "heure": 23,
    "sexe": "M",
    "age": 25,
}

comparaison = comparateur.comparer(scenario1, scenario2)

print("Scenario 1:", comparaison["resultat1"].indice)
print("Scenario 2:", comparaison["resultat2"].indice)
print(f"Difference: {comparaison['difference']:+.2f}")
print(f"Variation relative : {comparaison['difference_pourcentage']:+.2f} %")

if comparaison["difference"] > 0:
    print("Le scénario 2 présente un indice  plus élevé que le scénario 1.")
elif comparaison["difference"] < 0:
    print("Le scénario 1 présente un indice  plus élevé que le scénario 2.")
else:
    print("Les deux scénarios présentent le même indice.")


# Tester la decomposition des facteurs.
from math import exp

contributions = comparaison["contributions"]

if contributions is None:
    print("Erreur lors de la décomposition des facteurs :", comparaison["erreur_decomposition"])

else:
    print("\nContributions des facteurs:")

    for facteur, contribution in contributions.items():
        print(f"  {facteur}: {contribution:.2f} (log ×100)")

    total = sum(contributions.values())
    variation = (exp(total / 100) - 1) * 100  # Convertir le total en pourcentage de variation
    print(f"\nTotal des contributions : {total:.2f} (log ×100)")
    print(f"Variation reconstruite : {variation:.2f} %")
    assert abs(variation - comparaison["difference_pourcentage"]) < 1e-8

identiques = comparateur.comparer(scenario1, scenario1)
assert identiques["difference"] == 0
assert identiques["difference_pourcentage"] == 0
assert all(v == 0 for v in identiques["contributions"].values())