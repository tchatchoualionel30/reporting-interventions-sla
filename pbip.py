"""Modèle en étoile des interventions aux arrêtés du 15 et de fin de mois."""
from bi_project import Project
from io_local import read

N='#,0'
PCT='0.0%'
MEASURES=[
    ('OT dus','SUM(Interventions[du])',N),
    ('Clos à temps','SUM(Interventions[ponctuel])',N),
    ('Respect des délais','DIVIDE([Clos à temps],[OT dus])',PCT),
    ('Hors délai','[OT dus]-[Clos à temps]',N),
    ('Arriéré','IF(HASONEVALUE(Periodes[mois]),SUM(Interventions[ouvert]),BLANK())',N),
    ('Heures prévues','SUM(Interventions[prevu])',N),
    ('Heures saisies','SUM(Interventions[saisi])',N),
    ('Écart heures','[Heures saisies]-[Heures prévues]',N),
    ('Sans pointage','DIVIDE(SUM(Interventions[absent]),[OT dus])',PCT)]


def snapshots(model):
    rows=[]
    for month,end in zip(model['periode'],['31','28','31']):
        for day in ['15',end]:
            cutoff=month+'-'+day
            for r in model['ot']:
                if r['echeance']>cutoff: continue
                due=r['echeance'].startswith(month)
                unfinished=not r['cloture'] or r['cloture']>cutoff
                if not due and not unfinished: continue
                points=[t['h'] for t in model['pointages'][r['id_ot']] if t['date']<=cutoff]
                rows.append(dict(mois=month,arret='Provisoire au 15' if day=='15' else 'Fin de mois',
                    site=r['site'],ordre=r['id_ot'],echeance=r['echeance'],date_cloture='' if unfinished else r['cloture'],
                    cause='En attente' if unfinished else r['cause'],du=int(due),ponctuel=int(due and r['a_temps']),
                    ouvert=int(unfinished),absent=int(due and not points),prevu=r['prevu'] if due else 0,
                    saisi=sum(points) if due else 0))
    return rows


def powerbi(model):
    p=Project('Vigie','#103838')
    # La dimension Mode reste déconnectée. Les mesures retiennent la fin de mois par défaut.
    numeric=['du','ponctuel','ouvert','absent','prevu','saisi']
    metrics=[]
    for name,expr,mask in MEASURES:
        expr='VAR Coupe = SELECTEDVALUE(ModeArret[choix],"Fin de mois") RETURN CALCULATE('+expr+',Interventions[arret]=Coupe)'
        metrics.append((name,expr,mask))
    p.table('Interventions',snapshots(model),integers=numeric,measures=metrics)
    p.table('Sites',read('sites'),integers=['seuil'])
    p.table('Periodes',[dict(mois=m) for m in model['periode']])
    p.table('ModeArret',[dict(choix=x) for x in ('Fin de mois','Provisoire au 15')])
    p.table('Controles',model['rejets'],measures=[
        ('Constats','COUNTROWS(Controles)',N),
        ('À instruire','CALCULATE(COUNTROWS(Controles),Controles[statut]="À instruire")',N),
        ('Écartés','CALCULATE(COUNTROWS(Controles),Controles[statut]="Écarté")',N)])
    p.relate('Interventions','site','Sites','site')
    p.relate('Interventions','mois','Periodes','mois')
    filters=['Periodes.mois','Sites.contrat','Sites.site','ModeArret.choix']
    p.page('01 · Bilan','Vigie   /   Respect des délais par contrat',
        'Données fictives. Choisir 2026-03 pour le cas témoin. Fin de mois par défaut. Sélectionner un seul mois pour voir le stock en arriéré.',
        filters,['Interventions.OT dus','Interventions.Respect des délais','Interventions.Hors délai','Interventions.Arriéré'],
        [('Échéances et clôtures à temps','Periodes.mois',['Interventions.OT dus','Interventions.Clos à temps']),
         ('Retards par site','Sites.site',['Interventions.Hors délai'])],
        ('Suivi par contrat et par site',['Sites.contrat','Sites.site','Sites.priorite','Interventions.OT dus','Interventions.Clos à temps',
         'Interventions.Respect des délais','Interventions.Hors délai','Interventions.Arriéré']))
    p.page('02 · Charge','Vigie   /   Ordres et pointages',
        'Données fictives. Le détail couvre les échéances de la période et les éventuels reports encore ouverts. Les temps sont arrêtés à la date retenue.',
        filters,['Interventions.Heures prévues','Interventions.Heures saisies','Interventions.Écart heures','Interventions.Sans pointage'],
        [('Charge des sites','Sites.site',['Interventions.Heures prévues','Interventions.Heures saisies']),
         ('Écart de charge mensuel','Periodes.mois',['Interventions.Écart heures'])],
        ('Interventions individuelles',['Periodes.mois','Sites.site','Interventions.ordre','Interventions.echeance',
         'Interventions.date_cloture','Interventions.cause','Interventions.Heures prévues','Interventions.Heures saisies']))
    p.page('03 · Contrôles','Vigie   /   Contrôles du lot',
        'Données fictives. Les constats couvrent les trois mois, y compris les saisies sans site identifiable. Un ordre peut générer plusieurs contrôles.',
        ['Controles.source','Controles.responsable','Controles.motif'],
        ['Controles.Constats','Controles.À instruire','Controles.Écartés'],
        [('Contrôles par source','Controles.source',['Controles.Constats']),
         ('Charge des équipes','Controles.responsable',['Controles.À instruire'])],
        ('File de traitement',['Controles.id_ot','Controles.source','Controles.site','Controles.motif','Controles.responsable',
         'Controles.statut','Controles.Constats']))
    p.save()
