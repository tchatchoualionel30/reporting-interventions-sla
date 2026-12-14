"""Ordres de travail, heures et clôture de contrat."""
from collections import Counter, defaultdict
from datetime import date, timedelta
from random import Random

from io_local import DATA, OUT, read, write, dump

SITES = ['Orme', 'Lilas', 'Aulne', 'If', 'Pin', 'Frêne', 'Chêne', 'Érable']
MONTHS = ['2026-01', '2026-02', '2026-03']
CUTOFF = '2026-03-31'
MANDATORY = ['interventions', 'heures', 'sites', 'correspondance']


def generate():
    rng = Random(42)
    sites = [dict(site=s, contrat=['Est','Ouest'][i//4], seuil=95 if i==0 else 90,
                  priorite='Haute' if i in (0,6) else 'Standard') for i,s in enumerate(SITES)]
    write('sites',sites)
    write('correspondance',[dict(code=f'LOC-{i+1:02}', site=s) for i,s in enumerate(SITES)])
    orders, times = [], []
    for i in range(500):
        j = i-480
        day = date(2026,1,1) + timedelta(days=(i%59 if i<480 else 59+round(j*30/19)))
        site = i%8
        planned = rng.randint(2,10)
        actual = planned+rng.randint(-1,3)
        if i<480:
            delay = rng.choice([-1,0,0,0,0,0,0,0,0,1,3])
        else:
            delay = 2 if j in (0,5) else 0
        closed = day+timedelta(days=delay)
        if closed.year < 2026:
            closed=day
        ot = f'OT-{i+1:04}'
        orders.append(dict(id_ot=ot,site=f' loc-{site+1:02} ',echeance=day.isoformat(),
                           statut='Clos',cloture=closed.isoformat(),prevu=planned,reel=actual,
                           cause=('Pièce indisponible' if site==0 else 'Accès différé') if delay>0 else ''))
        if i%41!=0:
            times.append(dict(id_ot=ot,heures=actual-1 if i%9==0 else actual,date_saisie=closed.isoformat()))
    orders[15]['statut']='Ouvert'
    orders[48]['site']='LOC-77'
    orders[53]['echeance']=''
    orders.append(orders[481].copy())
    times.append(dict(id_ot='OT-9999',heures=4,date_saisie=CUTOFF))
    write('interventions',orders)
    write('heures',times)


def norm(key):
    return key.strip().upper()


def analyse(folder=DATA):
    missing=[n for n in MANDATORY if not (folder/f'{n}.csv').is_file() or not read(n,folder)]
    if missing:
        return dict(etat='Bloqué',manque=missing,ot=[],rejets=[])
    sites={r['site']:r for r in read('sites',folder)}
    mapping={norm(r['code']):r['site'] for r in read('correspondance',folder)}
    facts, issues, seen = {}, [], {}
    def issue(src,ot,motif,owner,site='',status='À instruire'):
        issues.append(dict(source=src,id_ot=ot,motif=motif,site=site,
                           contrat=sites.get(site,{}).get('contrat',''),responsable=owner,statut=status))
    orders=read('interventions',folder)
    for r in orders:
        ot=norm(r['id_ot'])
        site=mapping.get(norm(r['site']),'')
        if ot in seen:
            if seen[ot]==r:
                issue('Interventions',ot,'Doublon exact','Exploitation',site,'Écarté')
            else:
                issue('Interventions',ot,'Versions contradictoires','Exploitation',site)
                facts.pop(ot,None)
            continue
        seen[ot]=r
        if not site or site not in sites:
            issue('Interventions',ot,'Site inconnu','Référentiel')
            continue
        if r['statut'] not in ('Clos','Ouvert') or (r['statut']=='Clos')!=bool(r['cloture']):
            issue('Interventions',ot,'Statut contradictoire','Planification',site)
            continue
        try:
            due=date.fromisoformat(r['echeance'])
            closing=date.fromisoformat(r['cloture']) if r['cloture'] else None
            plan, actual=int(r['prevu']),int(r['reel'])
            if min(plan,actual)<0 or not ot:
                raise ValueError
        except ValueError:
            issue('Interventions',ot,'Échéance ou champ invalide','Planification',site)
            continue
        facts[ot]=dict(**{**r,'id_ot':ot,'site':site,'prevu':plan,'reel':actual},
                       heures=0,rapproche=False,a_temps=bool(closing and closing<=due))
    times=read('heures',folder)
    by_order=defaultdict(list)
    for r in times:
        ot=norm(r['id_ot'])
        if ot not in facts:
            issue('Heures',ot,'OT écarté' if ot in seen else 'Heures orphelines','Gestion des temps')
            continue
        try:
            date.fromisoformat(r['date_saisie'])
            hours=int(r['heures'])
            if hours<0: raise ValueError
        except ValueError:
            issue('Heures',ot,'Saisie invalide','Gestion des temps',facts[ot]['site'])
            continue
        by_order[ot].append(dict(date=r['date_saisie'],h=hours))
    for ot,r in facts.items():
        r['heures']=sum(x['h'] for x in by_order[ot])
        r['rapproche']=bool(by_order[ot])
        if not r['rapproche'] or r['heures']!=r['reel']:
            issue('Rapprochement',ot,'Écart de saisie' if r['rapproche'] else 'Saisie absente',
                  'Gestion des temps',r['site'])
    return dict(etat='À contrôler' if any(r['statut']!='Écarté' for r in issues) else 'Validé',
                manque=[],ot=list(facts.values()),rejets=issues,sites=sites,pointages=by_order,
                periode=MONTHS,actualisation=max(x['date_saisie'] for x in times))


def summary(model,month,cutoff,contract='',site=''):
    assert not model['manque'], 'Une source obligatoire manque'
    scoped=[r for r in model['ot'] if r['echeance']<=cutoff
            and (not site or r['site']==site)
            and (not contract or model['sites'][r['site']]['contrat']==contract)]
    due=[r for r in scoped if r['echeance'].startswith(month)]
    backlog=[r for r in scoped if not r['cloture'] or r['cloture']>cutoff]
    n=len(due)
    timely=sum(r['a_temps'] for r in due)
    return dict(mois=month,arret=cutoff,dus=n,a_temps=timely,
                sla=round(100*timely/n,4) if n else None,arriere=len(backlog),
                non_rapproches=sum(not any(x['date']<=cutoff for x in model['pointages'][r['id_ot']]) for r in due))


def export(model):
    dump('controle',dict(etat=model['etat'],par_regle=dict(Counter(x['motif'] for x in model['rejets']))))
    write('fait_ot',model['ot'],OUT)
    write('cas_a_traiter',model['rejets'],OUT)
    write('clotures',[summary(model,m,d) for m,d in zip(MONTHS,['2026-01-31','2026-02-28',CUTOFF])],OUT)
    write('dim_date',[dict(date=(date(2026,1,1)+timedelta(days=i)).isoformat(),
                          mois=(date(2026,1,1)+timedelta(days=i)).strftime('%Y-%m')) for i in range(90)],OUT)
