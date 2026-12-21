// Baixa a lista de estudos clínicos da ABHH (https://www.abhh.com.br/pesquisa-clinica/buscar-index.php)
// e grava pipeline/abhh.json = {baixadoEm, total, recrutando, estudos:[{chave,registro,titulo,status}], abertos:[{chave,registro,titulo}]}.
// "abertos" já está no formato que atualiza.py merge espera (abhh_lista.json).
// Status "desconhecido" (página sem o texto de status) entra em "abertos" por segurança: na dúvida, o estudo fica.
// Roda no GitHub Actions (.github/workflows/abhh.yml), sem depender do computador do usuário.
import {writeFileSync} from 'node:fs';
const BASE='https://www.abhh.com.br/pesquisa-clinica/';
const UA={'User-Agent':'Mozilla/5.0 (NIAH-protocolos; GitHub Actions)'};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function get(url){
  for(let i=0;i<3;i++){
    try{const r=await fetch(url,{headers:UA});if(!r.ok)throw new Error('HTTP '+r.status+' '+url);
      const b=Buffer.from(await r.arrayBuffer());let t=new TextDecoder('utf-8').decode(b);
      if(t.includes('\ufffd'))t=new TextDecoder('latin1').decode(b);return t}
    catch(e){if(i===2)throw e;await sleep(3000)}}
}
const txt=h=>h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/gi,' ').replace(/<[^>]+>/g,' ').replace(/&nbsp;/g,' ').replace(/&amp;/g,'&').replace(/&#(\d+);/g,(_,n)=>String.fromCharCode(n)).replace(/\s+/g,' ').trim();
function status(t){
  if(/recrutamento\s+finalizado|recrutamento\s+encerrado/i.test(t))return 'encerrado';
  if(/recrutando|aceitando pacientes/i.test(t))return 'recrutando';
  return 'desconhecido';
}
const lista=await get(BASE+'buscar-index.php');
writeFileSync('pipeline/abhh_lista.html',lista);
const re=/estudo-aberto\.php\?chave=([0-9a-zA-Z]+)/g;const pos=[];let m;
while((m=re.exec(lista)))if(!pos.some(p=>p.chave===m[1]))pos.push({chave:m[1],i:m.index});
if(!pos.length)throw new Error('nenhum estudo encontrado em buscar-index.php');
const estudos=[];
for(let n=0;n<pos.length;n++){
  const {chave,i}=pos[n];
  const seg=txt(lista.slice(i,n+1<pos.length?pos[n+1].i:lista.length).replace(/^[^>]*>/,''));
  let pag='',stPag='desconhecido',registro='',titulo='';
  try{pag=await get(BASE+'estudo-aberto.php?chave='+chave);const t=txt(pag);stPag=status(t);
    registro=(t.match(/NCT\s?\d{8}/i)||[''])[0].replace(/\s/g,'').toUpperCase();
    const h=pag.match(/<h[12][^>]*>([\s\S]*?)<\/h[12]>/i);titulo=h?txt(h[1]):''}catch(e){console.log('falha na página',chave,e.message)}
  const stLista=status(seg);
  estudos.push({chave,registro,titulo:titulo||seg.slice(0,200),statusLista:stLista,statusPagina:stPag});
  await sleep(500);
}
// Se uma fonte dá o mesmo status para todos os estudos, o texto vem de menu/filtro e não do estudo: ignorar essa fonte.
const confiavel=k=>new Set(estudos.map(e=>e[k])).size>1;
const okPag=confiavel('statusPagina'),okLista=confiavel('statusLista');
for(const e of estudos){
  const p=okPag?e.statusPagina:'desconhecido',l=okLista?e.statusLista:'desconhecido';
  // só é "encerrado" se nenhuma fonte confiável disser "recrutando"
  e.status=(p==='recrutando'||l==='recrutando')?'recrutando':(p==='encerrado'||l==='encerrado')?'encerrado':'desconhecido';
}
console.log('status da página confiável:',okPag,'| status da lista confiável:',okLista);
const abertos=estudos.filter(e=>e.status!=='encerrado').map(({chave,registro,titulo})=>({chave,registro,titulo}));
const out={baixadoEm:new Date().toISOString(),total:estudos.length,recrutando:estudos.filter(e=>e.status==='recrutando').length,
  desconhecido:estudos.filter(e=>e.status==='desconhecido').length,estudos,abertos};
writeFileSync('pipeline/abhh.json',JSON.stringify(out,null,1));
console.log(`ok total=${out.total} recrutando=${out.recrutando} desconhecido=${out.desconhecido} abertos=${abertos.length}`);
