const months=[['2026-03','Mars 2026'],['2026-02','Février 2026'],['2026-01','Janvier 2026']];
const ends={'2026-03':'31','2026-02':'28','2026-01':'31'};
let month=months[0][0],mode='close',contract='',site='',detail='all',source='',shown=[];
function scope(key){
  contract=data.sites[key].contrat;site=key;detail='all';show(1);
}
function draw(){
  const cutoff=month+'-'+(mode==='close'?ends[month]:'15');
  const sites=Object.keys(data.sites).filter(s=>!contract||data.sites[s].contrat===contract);
  $('filters').innerHTML=select('Période','mois',months,month,'month=this.value;draw()')+
    select('Arrêté','mode',[['close','Fin de mois'],['open','Provisoire au 15']],mode,'mode=this.value;draw()')+
    select('Contrat','contrat',[['','Tous les contrats'],'Est','Ouest'],contract,"contract=this.value;site='';draw()")+
    select('Site','site',[['','Tous les sites'],...sites],site,'site=this.value;draw()')+
    '<button onclick="location.reload()">Réinitialiser</button>';
  $('stamp').innerHTML='Arrêté du '+date(cutoff)+' &nbsp; '+pill(mode==='open'?'Provisoire':data.etat,'warn');
  tabs(['Bilan mensuel','Interventions','Contrôles du lot']);
  const inScope=s=>sites.includes(s)&&(!site||site===s);
  const scopeOT=data.ot.filter(x=>inScope(x.site)&&x.echeance<=cutoff).map(x=>{
    const p=data.pointages[x.id_ot].filter(t=>t.date<=cutoff);
    const open=!x.cloture||x.cloture>cutoff;
    return {...x,heures:sum(p,'h'),rapproche:p.length>0,open,cloture:open?'':x.cloture,
      cause:open?'En attente à la date d’arrêté':x.cause};
  });
  const backlog=scopeOT.filter(x=>x.open),due=scopeOT.filter(x=>x.echeance.startsWith(month));
  const n=due.length,late=due.filter(x=>!x.a_temps),missing=due.filter(x=>!x.rapproche).length;
  const rejects=data.rejets.filter(r=>(!site&&!contract)||inScope(r.site));
  const kpis=`<div class="kpis">${kpi('Respect des délais',pct(n-late.length,n),(n-late.length)+' à temps sur '+n+' dus')}${kpi('OT hors délai',late.length,backlog.length+' en arriéré cumulé')}${kpi('Charge saisie',sum(due,'heures')+' h',(sum(due,'heures')-sum(due,'prevu'))+' h par rapport au prévu')}${kpi('Sans pointage',pct(missing,n),missing+' OT non rapproché(s)')}</div>`;
  let html='';
  if(page===0){
    const overview=sites.filter(inScope).map(s=>{
      const list=due.filter(x=>x.site===s),timely=list.filter(x=>x.a_temps).length;
      return {site:s,count:list.length,timely,ratio:list.length?timely/list.length:null}
    }).sort((a,b)=>(a.ratio??2)-(b.ratio??2));
    const chart=overview.map(({site:s,count,timely,ratio})=>bar(`<button class="plain" onclick="scope('${s}')">${s} · ${timely}/${count}</button>`,ratio, pct(timely,count),count&&ratio*100<data.sites[s].seuil)).join('');
    const priority=late.sort((a,b)=>data.sites[a.site].priorite.localeCompare(data.sites[b.site].priorite));
    html=kpis+'<div class="split">'+card('Respect par site','<small>Cliquez sur un site pour retrouver les ordres de travail.</small><div class="bars">'+chart+'</div><small>Orange si le taux passe sous le seuil du site. Échéance incluse.</small>',pill('SLA'))+
      '<div class="stack">'+card('Priorités de rattrapage',priority.length?priority.slice(0,3).map(x=>`<div class="line"></div><div class="row"><b>${x.site} · ${x.id_ot}</b>${pill(data.sites[x.site].priorite,data.sites[x.site].priorite==='Haute'?'warn':'')}</div><p>${x.cause}</p><small>Échéance le ${date(x.echeance)} · ${x.open?'Ouvert':'Clos le '+date(x.cloture)}</small>`).join(''):'<p>Aucun retard sur la sélection.</p>',`<button class="plain" onclick="detail='late';show(1)">Voir les ${late.length} OT →</button>`)+
      card('Qualité et fraîcheur',`<p>Dernière saisie reçue le ${date(data.actualisation)}. ${rejects.length} contrôles à consulter sur le lot complet de la sélection.</p><p><button class="plain" onclick="show(2)">Examiner les écarts →</button></p>`)+'</div></div>';
  } else if(page===1){
    const list=({all:due,late,backlog})[detail];
    shown=list.map(x=>({contrat:data.sites[x.site].contrat,site:x.site,ot:x.id_ot,echeance:x.echeance,cloture:x.cloture,prevu:x.prevu,saisi:x.heures,etat:x.open?'Ouvert':x.a_temps?'À temps':'Tardif',cause:x.cause}));
    html=kpis+card('Ordres de travail · '+list.length,table(['Contrat','Site','Ordre','Échéance','Clôture','Prévu','Saisi','État','Motif'],shown.map(x=>[x.contrat,x.site,x.ot,date(x.echeance),date(x.cloture),x.prevu+' h',x.saisi+' h',pill(x.etat,x.etat==='À temps'?'ok':'warn'),x.cause||'—'])),`<div class="row">${select('Liste','detail',[['all','Dus sur la période'],['late','Hors délai'],['backlog','Arriéré cumulé']],detail,'detail=this.value;draw()')}<button onclick="download('interventions',shown)" ${list.length?'':'disabled'}>Exporter CSV</button></div>`);
  } else {
    shown=rejects.filter(x=>!source||x.source===source);
    html='<div class="banner warn">Contrôles sur les trois mois du lot, indépendamment de l’arrêté. Pour inclure les cas sans site, sélectionner tous les contrats et sites.</div>'+
      card('File de suivi · '+shown.length,table(['Source','Ordre','Motif','Site','Responsable','Statut'],shown.map(r=>[r.source,r.id_ot,r.motif,r.site||'Non affecté',r.responsable,pill(r.statut,r.statut==='Écarté'?'ok':'warn')])),
      `<div class="row">${select('Source','source',[['','Toutes'],...uniq(data.rejets,'source')],source,'source=this.value;draw()')}<button class="primary" onclick="download('suivi',shown)" ${shown.length?'':'disabled'}>Exporter CSV</button></div>`)
  }
  $('view').innerHTML=html;
}
draw();
