# Vigie · Bilan des interventions

En mars, **18 ordres sur 20** sont clos à temps. Deux retards concernent des sites différents et les deux dossiers sont clos au 31 mars. Le taux de service de 90 % ne justifie pas à lui seul la validation du lot.

<!-- guide-start -->
[Guide de démonstration de deux pages](docs/guide.pdf) · [Vue détaillée en HD](docs/detail.png) · [Résultats des 10 tests](docs/verification.md)

[![Suivi des interventions par contrat](docs/synthese.png)](docs/synthese.png)
<!-- guide-end -->

## Démo guidée

Ouvrir [index.html](index.html) dans un navigateur après téléchargement ou clonage du dépôt. Le tableau est autonome et utilisable hors ligne.

1. Sur le bilan de mars, ouvrir **Orme**. Le retard de l’OT-0481 est causé par une pièce indisponible sur un site prioritaire.
2. Revenir au périmètre complet, choisir l’arrêté provisoire au 15. Les OT dus après cette date restent hors du dénominateur. Exporter le détail depuis **Interventions**.
3. Dans **Contrôles du lot**, sélectionner les heures. L’OT-9999 n’existe pas et sa saisie est mise de côté. Le doublon exact OT-0482 reste visible en sélectionnant les interventions.
4. Consulter [la synthèse des clôtures](exports/clotures.csv) et [la file complète](exports/cas_a_traiter.csv).

## Rapport Power BI

Le projet [Vigie.pbip](powerbi/Vigie.pbip) comprend trois pages, des requêtes Power Query embarquées et des mesures DAX. Voir le [guide de vérification](docs/powerbi.md). Les contrôles de structure et de données ont été exécutés. Le projet a été ouvert et actualisé dans Power BI Desktop. À la première ouverture, choisir **Accueil → Actualiser** pour charger les données embarquées. Le rapport complet indique 497 ordres éligibles et 83,1 % de respect des délais. Filtrer mars pour le scénario à 90 %.

## Rejouer les calculs

Depuis la racine du dépôt, avec Python 3.11 ou supérieur sans dépendance externe.

~~~sh
python run.py
~~~

La commande régénère les données de démonstration dans [data](data/), reconstruit les [exports](exports/) et la page, puis exécute les tests. Garder les fichiers de travail personnels à part. Pour tester de nouveau les résultats déjà produits, utiliser `python -m unittest -v`.

- [Dictionnaire, hypothèses et règles](docs/methode.md)
- [Compte rendu des tests](docs/tests.txt)

Les données et les acteurs sont fictifs. Ce cas pédagogique indépendant ne décrit aucune activité réelle. Aucune connexion métier ni transmission de données.
