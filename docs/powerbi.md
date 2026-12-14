# Vigie · Projet Power BI

## Ouvrir le projet

Conserver ensemble le fichier [Vigie.pbip](../powerbi/Vigie.pbip), le dossier de rapport et le dossier de modèle sémantique. Après extraction complète dans un chemin court, ouvrir le fichier PBIP avec Power BI Desktop prenant en charge les projets et PBIR, puis demander une actualisation. Les partitions Power Query extraient une copie compressée des données fictives, sans dépendance à un chemin local.

Le script `python run.py` reproduit le modèle à partir des mêmes données que la démo navigateur. Fermer le projet avant cette commande et préserver séparément les éventuelles modifications manuelles. Les définitions se trouvent dans [pbip.py](../pbip.py) et le générateur dans [bi_project.py](../bi_project.py).

## Contrôles dans Desktop

1. Dans **Bilan**, filtrer le mois 2026-03. Les 20 ordres dus donnent 18 clôtures à temps et deux retards. En choisissant le mode provisoire au 15, le dénominateur se limite à dix ordres. Sans sélection univoque, le mode retenu est la fin de mois.
2. Dans **Charge**, filtrer Orme et mars. L’OT-0481 est clos le 3 mars pour une échéance au 1er. Le détail des ordres et les pointages sont recalculés pour l’arrêté sélectionné.
3. Dans **Contrôles**, filtrer la source Heures. Les quatre constats concernent trois OT écartés et un OT orphelin. Ces données restent indépendantes du mois pour conserver les contrôles sans affectation.

La table Interventions porte deux photographies par mois. Utiliser les **mesures DAX**, qui sélectionnent un seul mode à la fois. Ne pas additionner directement les colonnes des photographies. Le stock ouvert reste vide en cas de sélection de plusieurs mois pour éviter de cumuler des stocks.

## Ce qui a été vérifié

Les fichiers de projet, les définitions de pages et les visuels PBIR ont été comparés aux schémas JSON Microsoft référencés dans ces fichiers. Les tests Python relisent les partitions compressées, contrôlent les relations, les références de visuels et les agrégats témoins. Le fichier model.bim est contrôlé structurellement par ces tests. Le projet a été ouvert et actualisé dans Power BI Desktop. À la première ouverture, choisir **Accueil → Actualiser** pour charger les données embarquées. Le rapport complet indique 497 ordres éligibles et 83,1 % de respect des délais. Filtrer mars pour le scénario à 90 %. La version navigateur s’utilise indépendamment.
