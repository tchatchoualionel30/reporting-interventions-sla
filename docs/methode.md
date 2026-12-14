# Vigie · Bilan des interventions

## Schéma en étoile

- `interventions.csv` apporte 500 OT et une répétition exacte. La clé id_ot identifie un ordre. Le code site est nettoyé via correspondance.csv. Les dates echeance et cloture sont calendaires. prevu et reel sont les durées déclarées en heures, cause le motif de retard.
- `sites.csv` identifie les huit sites, leur contrat, leur seuil de respect en pourcentage et leur priorité. `heures.csv` apporte les pointages par OT et date_saisie. Les pointages sont additionnés avant de rejoindre les ordres.
- `exports/fait_ot.csv` contient une ligne par OT éligible. Relations un à plusieurs depuis sites.site vers fait_ot.site et dim_date.date vers fait_ot.echeance. La date de clôture est secondaire. Pour une analyse historique, les pointages sont retenus jusqu’à la date d’arrêté uniquement.
- `exports/cas_a_traiter.csv` garde chaque écart, sa source, son équipe fictive et son état. Le filtre contrat ou site exclut les anomalies non attribuables. Ce contrôle porte sur le fichier intégral. Les 75 constats ne correspondent pas forcément à 75 ordres distincts.

## Arbitrages

Le SLA divise les clôtures au plus tard à l’échéance par les ordres dus au cours du mois jusqu’à la date d’arrêté. L’arriéré est le stock cumulé d’OT dus et non clos à cette date, y compris les mois antérieurs. On ne calcule aucun délai ouvré. La charge compare saisie cumulée et durée prévue des OT dus. Un OT sans aucun pointage à date reste dans le SLA et compte pour le taux de non-rapprochement.

La fraîcheur est la dernière date de saisie du lot. La mention « Fin de mois » désigne la borne de calcul et reste distincte de l’état qualité. La source manquante ou vide bloque le lot. Des anomalies non résolues interdisent la validation. Le doublon exact est écarté et deux versions incompatibles de la même clé sont exclues. Les heures d’un OT en rejet restent hors des sommes.

## Périmètre technique

[Le pipeline Python](../interventions.py) alimente le tableau navigateur et [le projet Power BI portable](powerbi.md). Les exports sont neutres. Pour un branchement BI réel, valider la fréquence de dépôt, le calendrier contractuel, les relations et les droits sur les sources.

## Reproductibilité

Le générateur emploie la graine 42. Les dates sont fixes et les fichiers CSV sont encodés en UTF-8 avec BOM, séparateur point-virgule. Importer les codes et identifiants en texte. Les montants, volumes et priorités de départ sont simulés. Les résultats du tableau sont calculés localement. Toute modification interactive est temporaire, sauf téléchargement explicite. Le modèle a été conçu pour les fichiers fournis et nécessite une validation de schéma et des droits d’accès avant toute adaptation à des données externes.
