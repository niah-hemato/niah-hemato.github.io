/* NIAH fora do Claude: substitui claude.use('db'|'user'|'sample') pelo Supabase. Sem IA. */
(function(){
  const C=window.NIAH_CONFIG||{},U=(C.SUPABASE_URL||'').replace(/\/$/,''),K=C.SUPABASE_ANON_KEY||'';
  const TK='niah_sessao';
  // retorno do link de acesso (#access_token=...)
  if(/access_token=/.test(location.hash)){const p=new URLSearchParams(location.hash.slice(1));
    try{localStorage.setItem(TK,JSON.stringify({t:p.get('access_token'),exp:Date.now()+(+p.get('expires_in')||3600)*1000}))}catch(e){}
    history.replaceState(null,'',location.pathname+location.search)}
  function sess(){try{const s=JSON.parse(localStorage.getItem(TK)||'null');return s&&s.exp>Date.now()?s.t:null}catch(e){return null}}
  function email(){const t=sess();if(!t)return null;try{return JSON.parse(atob(t.split('.')[1].replace(/-/g,'+').replace(/_/g,'/'))).email||null}catch(e){return null}}
  const H=(x)=>{const t=sess(),h={apikey:K,'Content-Type':'application/json'};if(t)h.Authorization='Bearer '+t;return Object.assign(h,x||{})};
  const T=U+'/rest/v1/buscas';
  async function req(url,o){const r=await fetch(url,o);if(!r.ok)throw new Error('db '+r.status);return r.status===204?null:r.json().catch(()=>null)}
  // gravações passam por funções do banco (a tabela não aceita escrita direta); leitura só para o administrador
  const RPC=(fn,args)=>req(U+'/rest/v1/rpc/'+fn,{method:'POST',headers:H(),body:JSON.stringify(args)});
  const LOC={};
  window.NIAH_API={ok:!!(U&&K),rpc:RPC,ler:(tab,q)=>req(U+'/rest/v1/'+tab+'?'+(q||'select=*'),{headers:H()})};
  function snap(rows){return {docs:(rows||[]).map(r=>({id:r.id,data:()=>r.data})),metadata:{fromCache:false}}}
  const buscas={
    doc:id=>({
      // se a função ainda não existir no banco, grava do jeito antigo
      set:async d=>{LOC[id]=Object.assign({},d);try{await RPC('registrar_busca',{p_id:id,p_data:d})}catch(e){await req(T,{method:'POST',headers:H({Prefer:'resolution=merge-duplicates'}),body:JSON.stringify({id,data:LOC[id]})})}},
      update:async d=>{LOC[id]=Object.assign({},LOC[id]||{},d);try{await RPC('registrar_busca',{p_id:id,p_data:d})}catch(e){await req(T+'?id=eq.'+encodeURIComponent(id),{method:'PATCH',headers:H(),body:JSON.stringify({data:LOC[id]})})}},
      delete:async()=>{await req(T+'?id=eq.'+encodeURIComponent(id),{method:'DELETE',headers:H()})}
    }),
    get:async()=>snap(await req(T+'?select=id,data',{headers:H()})),
    onSnapshot:(cb,err)=>{let on=true;const go=async()=>{if(!on)return;try{cb(snap(await req(T+'?select=id,data',{headers:H()})))}catch(e){err&&err(e)}};go();const i=setInterval(go,30000);return()=>{on=false;clearInterval(i)}}
  };
  const vazio={doc:()=>({set:async()=>{},update:async()=>{},delete:async()=>{}}),add:async()=>{},get:async()=>snap([]),onSnapshot:cb=>{cb(snap([]));return()=>{}}};
  window.claude={use:async n=>{
    if(n==='db')return U&&K?{collection:c=>c==='buscas'?buscas:vazio}:null;
    if(n==='user'){const e=email();return e?{id:async()=>e,isOwner:async()=>!!C.OWNER_EMAIL&&e.toLowerCase()===C.OWNER_EMAIL.toLowerCase()}:null}
    return null}};
  // acesso do administrador: abrir o site com ?admin
  if(/[?&]admin\b/.test(location.search))addEventListener('DOMContentLoaded',()=>{
    const b=document.createElement('div');b.style.cssText='position:fixed;bottom:12px;right:12px;background:#fff;border:1px solid #ccc;border-radius:8px;padding:10px;font:14px system-ui;z-index:99;box-shadow:0 2px 8px #0002';
    const e=email();
    b.innerHTML=e?`Administrador: ${e} · <a href="#" id="sair">sair</a>`:`<label>E-mail do administrador <input id="adm" type="email" style="width:220px"></label> <button id="env" type="button">Enviar link de acesso</button> <span id="admMsg"></span>`;
    document.body.appendChild(b);
    if(e)b.querySelector('#sair').onclick=ev=>{ev.preventDefault();localStorage.removeItem(TK);location.reload()};
    else b.querySelector('#env').onclick=async()=>{const m=b.querySelector('#admMsg');try{await req(U+'/auth/v1/otp?redirect_to='+encodeURIComponent(location.origin+location.pathname+'?admin'),{method:'POST',headers:{apikey:K,'Content-Type':'application/json'},body:JSON.stringify({email:b.querySelector('#adm').value.trim()})});m.textContent='Link enviado; abra o e-mail neste aparelho.'}catch(x){m.textContent='Não foi possível enviar.'}};
  });
})();
