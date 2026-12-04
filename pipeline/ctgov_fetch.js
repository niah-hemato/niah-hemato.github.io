// Rodar no navegador com uma aba aberta em https://clinicaltrials.gov/ (mesma origem da API).
// Baixa os estudos de hematologia RECRUTANDO com centro no Brasil e salva ctgov_AAAA-MM-DD.json na pasta Downloads.
await (async()=>{
const COND=['leukemia','lymphoma','myeloma','plasma cell','amyloidosis','Waldenstrom','myelodysplastic','myeloproliferative','myelofibrosis','polycythemia','thrombocythemia','mastocytosis','histiocytosis','aplastic anemia','hemoglobinuria','sickle cell','thalassemia','hemolytic','hemophilia','von Willebrand','coagulation','thrombocytopenia','thrombotic microangiopathy','hemolytic uremic','neutropenia','hematopoietic stem cell transplantation','graft versus host','cytomegalovirus','mucositis','hematologic','anemia','Castleman','mycosis fungoides','Sezary'].join(' OR ');
const base='https://clinicaltrials.gov/api/v2/studies?format=json&pageSize=200&countTotal=true&filter.overallStatus=RECRUITING&query.locn=Brazil&query.cond='+encodeURIComponent(COND);
let tok=null,total=null,out=[];
do{const r=await fetch(base+(tok?'&pageToken='+tok:''));if(!r.ok)throw new Error('HTTP '+r.status);const j=await r.json();if(total===null)total=j.totalCount;
 for(const s of j.studies){const p=s.protocolSection,id=p.identificationModule,st=p.statusModule,d=p.designModule||{},el=p.eligibilityModule||{},sp=p.sponsorCollaboratorsModule||{},cl=p.contactsLocationsModule||{},co=p.conditionsModule||{};
  out.push({nct:id.nctId,acr:id.acronym||'',titulo:id.briefTitle||'',oficial:id.officialTitle||'',cond:co.conditions||[],fase:(d.phases||[]).join('/'),tipo:d.studyType||'',
   sponsor:(sp.leadSponsor||{}).name||'',classe:(sp.leadSponsor||{}).class||'',sec:(id.secondaryIdInfos||[]).map(x=>x.id),status:st.overallStatus,
   inicio:(st.startDateStruct||{}).date||'',fimPrim:(st.primaryCompletionDateStruct||{}).date||'',idadeMin:el.minimumAge||'',idadeMax:el.maximumAge||'',sexo:el.sex||'',elig:el.eligibilityCriteria||'',
   central:cl.centralContacts||[],oficiais:cl.overallOfficials||[],
   br:(cl.locations||[]).filter(l=>l.country==='Brazil').map(l=>({f:l.facility||'',city:l.city||'',uf:l.state||'',st:l.status||'',ct:l.contacts||[]}))});}
 tok=j.nextPageToken;}while(tok);
const blob=new Blob([JSON.stringify({total,baixadoEm:new Date().toISOString(),studies:out})],{type:'application/json'});
const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='ctgov_'+new Date().toISOString().slice(0,10)+'.json';document.body.appendChild(a);a.click();
return 'ok total='+total+' baixados='+out.length+' brRecrutando='+out.filter(x=>x.br.some(b=>b.st==='RECRUITING')).length;
})()
