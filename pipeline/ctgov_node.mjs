// Baixa do ClinicalTrials.gov os estudos de hematologia RECRUTANDO com centro no Brasil
// (mesma consulta e mesmo formato de pipeline/ctgov_fetch.js) e grava pipeline/ctgov.json.
// Roda no GitHub Actions (.github/workflows/ctgov.yml), sem depender do computador do usuário.
import {writeFileSync} from 'node:fs';
const COND=['leukemia','lymphoma','myeloma','plasma cell','amyloidosis','Waldenstrom','myelodysplastic','myeloproliferative','myelofibrosis','polycythemia','thrombocythemia','mastocytosis','histiocytosis','aplastic anemia','hemoglobinuria','sickle cell','thalassemia','hemolytic','hemophilia','von Willebrand','coagulation','thrombocytopenia','thrombotic microangiopathy','hemolytic uremic','neutropenia','hematopoietic stem cell transplantation','graft versus host','cytomegalovirus','mucositis','hematologic','anemia','Castleman','mycosis fungoides','Sezary'].join(' OR ');
const base='https://clinicaltrials.gov/api/v2/studies?format=json&pageSize=200&countTotal=true&filter.overallStatus=RECRUITING&query.locn=Brazil&query.cond='+encodeURIComponent(COND);
let tok=null,total=null;const out=[];
do{const r=await fetch(base+(tok?'&pageToken='+tok:''),{headers:{'User-Agent':'NIAH-protocolos (GitHub Actions)'}});if(!r.ok)throw new Error('HTTP '+r.status);const j=await r.json();if(total===null)total=j.totalCount;
 for(const s of j.studies){const p=s.protocolSection,id=p.identificationModule,st=p.statusModule,d=p.designModule||{},el=p.eligibilityModule||{},sp=p.sponsorCollaboratorsModule||{},cl=p.contactsLocationsModule||{},co=p.conditionsModule||{};
  out.push({nct:id.nctId,acr:id.acronym||'',titulo:id.briefTitle||'',oficial:id.officialTitle||'',cond:co.conditions||[],fase:(d.phases||[]).join('/'),tipo:d.studyType||'',
   sponsor:(sp.leadSponsor||{}).name||'',classe:(sp.leadSponsor||{}).class||'',sec:(id.secondaryIdInfos||[]).map(x=>x.id),status:st.overallStatus,
   inicio:(st.startDateStruct||{}).date||'',fimPrim:(st.primaryCompletionDateStruct||{}).date||'',idadeMin:el.minimumAge||'',idadeMax:el.maximumAge||'',sexo:el.sex||'',elig:el.eligibilityCriteria||'',
   central:cl.centralContacts||[],oficiais:cl.overallOfficials||[],
   br:(cl.locations||[]).filter(l=>l.country==='Brazil').map(l=>({f:l.facility||'',city:l.city||'',uf:l.state||'',st:l.status||'',ct:l.contacts||[]}))});}
 tok=j.nextPageToken;}while(tok);
if(!out.length||out.length!==total)throw new Error(`download incompleto: ${out.length} de ${total}`);
writeFileSync('pipeline/ctgov.json',JSON.stringify({total,baixadoEm:new Date().toISOString(),studies:out}));
console.log('ok total='+total+' brRecrutando='+out.filter(x=>x.br.some(b=>b.st==='RECRUITING')).length);
