# NIAH — atualização semanal (ClinicalTrials.gov + ABHH). Uso: python3 atualiza.py merge|novo|encerrar|catalogo|validar|revisar ... (ver LEIAME.md)
import re
UF={'Sao Paulo':'SP','São Paulo':'SP','Rio de Janeiro':'RJ','Minas Gerais':'MG','Rio Grande do Sul':'RS','Rio Grande Do Sul':'RS','Paraná':'PR','Parana':'PR','Santa Catarina':'SC','Bahia':'BA','Pernambuco':'PE','Ceará':'CE','Ceara':'CE','Goiás':'GO','Goias':'GO','Distrito Federal':'DF','Espírito Santo':'ES','Espirito Santo':'ES','Rio Grande do Norte':'RN','Rio Grande Do Norte':'RN','Pará':'PA','Para':'PA','Maranhão':'MA','Maranhao':'MA','Paraíba':'PB','Paraiba':'PB','Piauí':'PI','Piaui':'PI','Alagoas':'AL','Sergipe':'SE','Amazonas':'AM','Mato Grosso':'MT','Mato Grosso do Sul':'MS','Mato Grosso Do Sul':'MS','Tocantins':'TO','Rondônia':'RO','Acre':'AC','Amapá':'AP','Roraima':'RR'}
CITYUF={'são paulo':'SP','sao paulo':'SP','barretos':'SP','campinas':'SP','ribeirão preto':'SP','ribeirao preto':'SP','são josé do rio preto':'SP','sao jose do rio preto':'SP','jaú':'SP','jau':'SP','santo andré':'SP','santo andre':'SP','sorocaba':'SP','botucatu':'SP','rio de janeiro':'RJ','niterói':'RJ','niteroi':'RJ','porto alegre':'RS','caxias do sul':'RS','passo fundo':'RS','ijuí':'RS','ijui':'RS','curitiba':'PR','londrina':'PR','cascavel':'PR','belo horizonte':'MG','juiz de fora':'MG','uberlândia':'MG','uberlandia':'MG','salvador':'BA','recife':'PE','fortaleza':'CE','brasília':'DF','brasilia':'DF','goiânia':'GO','goiania':'GO','florianópolis':'SC','florianopolis':'SC','joinville':'SC','itajaí':'SC','itajai':'SC','blumenau':'SC','natal':'RN','vitória':'ES','vitoria':'ES','belém':'PA','belem':'PA','são luís':'MA','sao luis':'MA','teresina':'PI','manaus':'AM','joão pessoa':'PB','joao pessoa':'PB','aracaju':'SE','maceió':'AL','maceio':'AL','cuiabá':'MT','cuiaba':'MT','campo grande':'MS','novo hamburgo':'RS','pelotas':'RS','santa maria':'RS','ribeirão preto ':'SP','são bernardo do campo':'SP','santos':'SP','bauru':'SP','marília':'SP','araçatuba':'SP','londrina ':'PR','feira de santana':'BA','ilhéus':'BA','ilheus':'BA'}
def ufof(s):
    st=(s.get('uf') or '').strip()
    if st in UF:return UF[st]
    if len(st)==2 and st.isupper():return st
    c=(s.get('city') or '').strip()
    if c in UF:return UF[c]
    if c.lower()=='curicica':return 'RJ'
    return CITYUF.get(c.lower(),'')
GERAL='Documento de identidade, CPF e cartão SUS ou do convênio'
LEV={'mm':['Relatório médico com diagnóstico e cada linha de tratamento (drogas, datas, melhor resposta, progressão)','Eletroforese/imunofixação de proteínas séricas e urinárias e cadeias leves livres recentes','Último mielograma, citogenética/FISH e exames de imagem'],
 'lma':['Relatório médico com tratamentos e respostas','Mielograma, imunofenotipagem, cariótipo e painel molecular','Hemograma, função renal e hepática recentes'],
 'lla':['Relatório médico com tratamentos e respostas','Mielograma, imunofenotipagem (incluindo CD19/CD22), DRM, cariótipo e biologia molecular','Hemograma, função renal e hepática recentes'],
 'linf':['Relatório médico com tratamentos prévios (esquemas, datas, respostas)','Laudo anatomopatológico e imuno-histoquímica; bloco de parafina, se disponível','PET-CT ou TC recentes, hemograma, função renal e hepática, sorologias'],
 'llc':['Relatório médico com tratamentos prévios e motivo da troca','Imunofenotipagem, FISH del(17p)/TP53 e IGHV, se disponíveis','Exames de imagem e hemograma recentes'],
 'smd':['Relatório médico e histórico transfusional','Mielograma, cariótipo, painel molecular e IPSS-R/IPSS-M','Hemograma, reticulócitos, ferritina, B12 e folato'],
 'nmp':['Relatório médico com tratamentos prévios','Biópsia de medula, JAK2/CALR/MPL ou BCR-ABL1','Hemograma e exames recentes'],
 'hpn':['Relatório médico com tratamento atual','Citometria de HPN','Hemograma, reticulócitos, LDH, cartão de vacinação'],
 'falc':['Relatório médico com genótipo e lista de crises dos últimos 12 meses','Eletroforese de hemoglobina ou HPLC','Histórico de hidroxiureia e transfusões'],
 'pti':['Relatório médico com tratamentos prévios e respostas','Contagens de plaquetas recentes'],
 'hemo':['Relatório médico com tipo e gravidade','Dosagem de fator, pesquisa de inibidor','Histórico de sangramentos e profilaxia'],
 'aiha':['Relatório médico com tratamentos prévios','Coombs direto, hemograma, reticulócitos, LDH, haptoglobina, bilirrubinas'],
 'tma':['Relatório médico','Hemograma, LDH, haptoglobina, esquizócitos, função renal, ADAMTS13 se disponível'],
 'hdfn':['Relatório obstétrico com história de gestações anteriores','Tipagem, pesquisa e titulação de anticorpos irregulares, Doppler fetal'],
 'tcth':['Relatório médico com doença de base, tipo de TCTH e data','Exames recentes conforme o estudo']}
ENC_CT='Fale com o centro brasileiro listado (investigador principal ou contato do centro). Quando o centro não tiver contato próprio no ClinicalTrials.gov, use o contato central do patrocinador e informe a cidade de interesse.'
def tit(x):return (x['acr']+' — ' if x['acr'] and x['acr'].lower() not in x['titulo'].lower() else '')+x['titulo']
def fmtdate(s):
    if not s:return ''
    return s if len(s)==10 else s+('-01' if len(s)==7 else '')
FASE=lambda f:{'PHASE1':'Fase 1','PHASE2':'Fase 2','PHASE3':'Fase 3','PHASE4':'Fase 4','PHASE1/PHASE2':'Fase 1/2','PHASE2/PHASE3':'Fase 2/3','EARLY_PHASE1':'Fase 0','NA':'Não se aplica'}.get(f,f or ('Observacional' ))

# ======================= atualização semanal =======================
import json,sys,os,datetime,collections
D=os.environ.get('NIAH_DIR','.')
HOJE=datetime.date.today().isoformat()
TS=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def L(p):return json.load(open(os.path.join(D,p)))
def W(p,o):json.dump(o,open(os.path.join(D,p),'w'),ensure_ascii=False)

def centros_ct(x):
    cen=[]
    for s in x['br']:
        if s['st']!='RECRUITING':continue
        ct=s['ct'];pi=[c.get('name','') for c in ct if c.get('role')=='PRINCIPAL_INVESTIGATOR']
        cc=[c for c in ct if c.get('role')!='PRINCIPAL_INVESTIGATOR' and (c.get('email') or c.get('phone'))]
        loc=[c for c in cc if not re.search(r'call cent|clinical ?trials|inquir|centre|center',c.get('name',''),re.I)]
        c0=loc[0] if loc else None
        cen.append({'nome':s['f'] or 'Centro do estudo','cidade':s['city'] or '','uf':ufof(s),'pi':', '.join(pi),'contato':(c0 or {}).get('name',''),'email':(c0 or {}).get('email',''),'tel':(c0 or {}).get('phone',''),'whats':'','obs':'' if c0 else 'Sem contato próprio no ClinicalTrials.gov: use o contato central'})
    return cen

def campos_ct(e,x):
    e['ctLink']='https://clinicaltrials.gov/study/'+x['nct']
    if x.get('classe'):e['patrocinadorTipo']=x['classe']
    e['contatoCentral']=[{'nome':c.get('name',''),'tel':c.get('phone',''),'email':c.get('email','')} for c in x['central']]
    e['responsaveis']=[{'nome':o.get('name',''),'afil':o.get('affiliation',''),'papel':o.get('role','')} for o in x['oficiais']]
    e['conclusaoPrevista']=fmtdate(x['fimPrim']);e['idadeCT']=' a '.join([v for v in [x['idadeMin'],x['idadeMax']] if v])
    e['rebec']=next((s for s in x['sec'] if s.upper().startswith('RBR')),e.get('rebec',''))
    if 'ClinicalTrials.gov' not in e.setdefault('fontes',[]):e['fontes'].append('ClinicalTrials.gov')

def br_recrutando(x):return x['status']=='RECRUITING' and any(s['st']=='RECRUITING' for s in x['br'])

def merge(ctfile,abhhfile):
    """Atualiza estudos.json SEM remover nenhum estudo. Gera relatorio.json com o que precisa de decisão."""
    E=L('estudos.json');F=L(ctfile);CT={x['nct']:x for x in F['studies']}
    AB=L(abhhfile) if abhhfile else None   # lista [{chave,registro,titulo}] dos estudos recrutando na ABHH, ou None se não foi possível ler
    abnct={a['registro'] for a in AB if a.get('registro')} if AB is not None else set()
    abch={a['chave'] for a in AB} if AB is not None else set()
    R={'data':HOJE,'ct_total_api':F.get('total'),'ct_baixados':len(CT),'ct_br_recrutando':sum(br_recrutando(x) for x in CT.values()),
       'atualizados':[],'criterios_mudaram':[],'sumiram_da_busca':[],'nao_recrutando_br':[],'novos_ct':[],'novos_abhh':[],'saiu_da_abhh':[]}
    porNct=collections.defaultdict(list)
    for e in E:
        if e.get('registro'):porNct[e['registro']].append(e)
    for n,es in porNct.items():
        x=CT.get(n)
        if x is None:
            if 'ClinicalTrials.gov' in sum([e.get('fontes',[]) for e in es],[]):R['sumiram_da_busca'].append(n)
            continue
        if not br_recrutando(x):
            R['nao_recrutando_br'].append(n);continue   # não atualiza nem remove; decisão fica para a revisão
        for e in es:
            antes=e.get('eligCT')
            campos_ct(e,x);e['eligCT']=x['elig']
            if e['id'].startswith('ct-'):
                cen=centros_ct(x)
                man=[c for c in e.get('centros',[]) if c.get('manual')]   # centros informados pelo usuário: sempre mantidos
                if cen:e['centros']=cen+[c for c in man if c['nome'] not in {k['nome'] for k in cen}]      # nunca zera a lista de centros
            if antes and antes.strip()!=x['elig'].strip():R['criterios_mudaram'].append(e['id'])
            e['atualizado']=TS;R['atualizados'].append(e['id'])
    IGN=L('ignorados.json') if os.path.exists(os.path.join(D,'ignorados.json')) else {}
    for n,x in CT.items():
        if n not in porNct and n not in IGN and br_recrutando(x):
            R['novos_ct'].append({'nct':n,'titulo':x['titulo'],'cond':x['cond'],'fase':x['fase'],'tipo':x['tipo'],'idade':x['idadeMin']+' '+x['idadeMax'],'na_abhh':n in abnct})
    if AB is not None:
        for e in E:
            ch=e['link'].split('chave=')[-1] if 'abhh.com.br' in e.get('link','') else None
            if ch and ch not in abch:R['saiu_da_abhh'].append(e['id'])
            if e.get('registro') in abnct and 'ABHH' not in e.setdefault('fontes',[]):e['fontes'].append('ABHH')
        conhecidos={e['link'].split('chave=')[-1] for e in E if 'abhh.com.br' in e.get('link','')}|set(porNct)
        R['novos_abhh']=[a for a in AB if a['chave'] not in conhecidos and a.get('registro') not in conhecidos]
    else:R['abhh']='não lida nesta execução'
    W('estudos.json',E);W('relatorio.json',R)
    M=L('meta.json') if os.path.exists(os.path.join(D,'meta.json')) else {}
    M['ctConsultaEm']=F.get('baixadoEm',TS)
    if AB is not None:M['abhhConsultaEm']=TS
    W('meta.json',M)
    print(json.dumps({k:(v if not isinstance(v,list) else len(v)) for k,v in R.items()},ensure_ascii=False))
    for k in('novos_ct','novos_abhh','sumiram_da_busca','nao_recrutando_br','saiu_da_abhh','criterios_mudaram'):
        if R[k]:print(k,':',json.dumps(R[k],ensure_ascii=False)[:3000])

def novo(nct,doencas,ctfile):
    """Cria entradas (estruturado:false) para um NCT novo nas doenças indicadas. Depois: escrever crit/incl/excl e marcar estruturado:true."""
    E=L('estudos.json');x={y['nct']:y for y in L(ctfile)['studies']}[nct]
    for d in doencas:
        e={'id':'ct-'+nct+('-'+d if len(doencas)>1 else ''),'doenca':d,'sigla':x['acr'],'titulo':x['titulo'],'fase':FASE(x['fase']) if x['tipo']=='INTERVENTIONAL' else 'Observacional','patrocinador':x['sponsor'],
           'tipo':'Indústria' if x['classe']=='INDUSTRY' else 'Acadêmico','status':'Recrutando','registro':nct,'link':'https://clinicaltrials.gov/study/'+nct,'fimSelecao':'','crit':([{'k':'tipo_pc','t':'single','vals':['Mieloma múltiplo (inclui mieloma smoldering)']}] if d=='mm' else []),'estruturado':False,
           'incl':'','excl':'','centros':centros_ct(x),'encaminhar':ENC_CT,'levar':LEV.get(d,[])+[GERAL],'fonte':'ClinicalTrials.gov','fontes':[],'exemplo':False,'owner':None,'criado':TS,'eligCT':x['elig']}
        campos_ct(e,x);e['atualizado']=TS
        assert e['id'] not in {y['id'] for y in E},e['id'];E.append(e)
    W('estudos.json',E);print('criado',[('ct-'+nct+('-'+d if len(doencas)>1 else '')) for d in doencas])

def encerrar(ids,motivo):
    """Move entradas para encerrados.json. Só usar depois de confirmar, estudo a estudo, que não há recrutamento aberto no Brasil (ClinicalTrials.gov E ABHH)."""
    E=L('estudos.json');X=L('encerrados.json');ids=set(ids);sai=[e for e in E if e['id'] in ids]
    for e in sai:X.append({'id':e['id'],'doenca':e['doenca'],'sigla':e.get('sigla',''),'titulo':e['titulo'],'registro':e.get('registro',''),'link':e.get('link',''),'patrocinador':e.get('patrocinador',''),'fase':e.get('fase',''),'motivo':motivo,'encerradoEm':HOJE})
    W('estudos.json',[e for e in E if e['id'] not in ids]);W('encerrados.json',X);print('encerrados',[e['id'] for e in sai])

def catalogo():
    """Lista as perguntas existentes (chave → definição) para reaproveitar em estudos novos: mesma chave = mesma definição."""
    C={}
    for e in L('estudos.json'):
        for c in e.get('crit',[]):
            if 'custom' in c:C.setdefault(c['k'],c['custom'])
    for k,v in sorted(C.items()):print(k,'|',v.get('t','single'),'|',v['q'],'|',v.get('o',''),'|',v.get('help',''))

def validar():
    E=L('estudos.json');Dd={};err=[]
    for e in E:
        if not e.get('estruturado',True):err.append('não estruturado: '+e['id'])
        if not e.get('centros'):err.append('sem centros: '+e['id'])
        if e.get('doenca')=='mm' and not any(c['k']=='tipo_pc' for c in e.get('crit',[])):err.append('neoplasia plasmocitária sem a pergunta tipo_pc (subtipo): '+e['id'])
        for c in e.get('crit',[]):
            if 'custom' in c:
                d=json.dumps(c['custom'],sort_keys=True,ensure_ascii=False)
                if Dd.setdefault(c['k'],d)!=d:err.append('definição diferente para a chave '+c['k']+' em '+e['id'])
                o=c['custom'].get('o')
                if o and c['t']!='num':err+=[f'valor fora das opções {e["id"]} {c["k"]} {v}' for v in c['vals'] if v not in o]
    ids=[e['id'] for e in E]
    if len(ids)!=len(set(ids)):err.append('ids duplicados')
    print('\n'.join(err) or 'ok',f'— {len(E)} entradas')
    return not err

SW=set('a o e de da do das dos em no na nos nas ou com sem por para que se um uma ao aos as os ja atual atualmente previo previa previos previas qualquer outro outra outros outras nao sim mais menos ate apos antes durante exceto ex incluindo pela pelo ultimos ultimas ultimo ultima dias dia semanas semana meses mes anos ano h horas vez vezes'.split())
def _tok(t):
    import unicodedata
    t=unicodedata.normalize('NFKD',t.lower());t=''.join(ch for ch in t if not unicodedata.combining(ch))
    return {w for w in re.findall(r'[a-z][a-z0-9]+',t) if w not in SW and len(w)>2}
def revisar():
    """Checagem semanal obrigatória: perguntas repetidas ou não aninhadas dentro de cada doença.
    Lista (1) pares de perguntas da mesma doença com texto parecido (possível duplicata ou mesma pergunta com prazos diferentes → usar t:'tempo' com min por estudo);
    (2) perguntas condicionais ('Se ...' ou opção 'Não se aplica') sem custom.dep; (3) chave com mais de uma definição.
    Pares já revisados e mantidos de propósito ficam em pipeline/revisados.json e não reaparecem."""
    E=L('estudos.json');Q={}
    try:
        H=open(os.path.join(D,'index.html')).read()
        for k,q in re.findall(r"\{k:'(\w+)',t:'\w+',q:'([^']+)'",H):Q.setdefault(k,q)
        m=re.search(r"const DEP=\{(.*?)\};",H,re.S);Dep0={k:{'p':p} for k,p in re.findall(r"(\w+):\{p:'(\w+)'",m.group(1))} if m else {}
    except Exception:Dep0={}
    Dd={};Dep=dict(Dep0);Op={}
    for e in E:
        for c in e.get('crit',[]):
            cu=c.get('custom')
            if cu:Q[c['k']]=cu['q'];Dd.setdefault(c['k'],set()).add(json.dumps(cu,sort_keys=True,ensure_ascii=False));Dep[c['k']]=cu.get('dep') or Dep0.get(c['k']);Op[c['k']]=cu.get('o') or []
    try:ok={tuple(sorted(p)) for p in json.load(open(os.path.join(D,'pipeline','revisados.json')))}
    except Exception:ok=set()
    rep=[];novos=[]
    por={}
    for e in E:
        for c in e.get('crit',[]):por.setdefault(e['doenca'],{}).setdefault(c['k'],set()).add(e['id'])
    for dz,ks in sorted(por.items()):
        ks=sorted(ks);T={k:_tok(Q.get(k,k)) for k in ks}
        for i,a in enumerate(ks):
            for b in ks[i+1:]:
                A,B=T[a],T[b]
                if len(A)<2 or len(B)<2:continue
                if (Dep.get(a) or {}).get('p')==b or (Dep.get(b) or {}).get('p')==a:continue
                inter=len(A&B);jac=inter/len(A|B);cont=inter/min(len(A),len(B))
                if (jac>=0.5 or (cont>=0.8 and min(len(A),len(B))>=2)) and (a,b) not in ok:
                    rep.append(f'[{dz}] parecidas: {a} «{Q.get(a,a)[:70]}» × {b} «{Q.get(b,b)[:70]}»');novos.append([a,b])
        for k in ks:
            q=Q.get(k,'');cond=q.startswith('Se ') or any(str(o).startswith('Não se aplica') for o in Op.get(k,[]))
            if cond and not Dep.get(k) and ('*cond',k) not in ok:rep.append(f'[{dz}] condicional sem dep: {k} «{q[:80]}»');novos.append(['*cond',k])
    rep+=[f'chave com {len(v)} definições: {k}' for k,v in Dd.items() if len(v)>1]
    # opção de lista (ex.: Tratamentos prévios) que repete uma pergunta própria da mesma doença
    try:
        H=open(os.path.join(D,'index.html')).read()
        mm=re.search(r"const MMD=\[([^\]]*)\]",H);MMD=re.findall(r"'([^']*)'",mm.group(1)) if mm else []
        for blk in re.split(r"\n\{id:'",H)[1:]:
            dz=blk.split("'",1)[0];blk=blk.split('\n{id:',1)[0]
            for qk,ol in re.findall(r"\{k:'(\w+)',t:'multi',q:'[^']*',(?:help:'[^']*',)?o:(\[[^\]]*\]|MMD)",blk):
                ops=MMD if ol=='MMD' else re.findall(r"'([^']*)'",ol)
                for o in ops:
                    To=_tok(o)
                    if not To:continue
                    for k in por.get(dz,{}):
                        if k==qk or (Dep.get(k) or {}).get('p')==qk:continue
                        Tq=_tok(Q.get(k,''))
                        if Tq and To<=Tq and len(Tq)<=len(To)+2 and ('*opc',dz+':'+o+'→'+k) not in ok:
                            rep.append(f"[{dz}] opção «{o}» de {qk} repete a pergunta {k} «{Q.get(k,'')[:60]}»");novos.append(['*opc',dz+':'+o+'→'+k])
    except Exception as x:rep.append(f'checagem de opções repetidas falhou: {x}')

    for e in E:
        if e.get('doenca')=='linf' and not any(c['k']=='sub' for c in e.get('crit',[])) and ('*semsub',e['id']) not in ok:
            rep.append(f"[linf] estudo sem pergunta de subtipo (aceitaria linfoma B, T e Hodgkin): {e['id']}");novos.append(['*semsub',e['id']])
    print('\n'.join(rep) or 'ok — nenhuma pergunta repetida/não aninhada pendente')
    if '--aceitar' in sys.argv:
        json.dump(sorted(ok|{tuple(p) for p in novos}),open(os.path.join(D,'pipeline','revisados.json'),'w'),ensure_ascii=False);print('pares registrados em pipeline/revisados.json')
    return not rep

if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='merge':merge(a[1],a[2] if len(a)>2 and a[2]!='-' else None)
    elif a[0]=='novo':novo(a[1],a[2].split(','),a[3])
    elif a[0]=='encerrar':encerrar(a[1].split(','),a[2])
    elif a[0]=='catalogo':catalogo()
    elif a[0]=='revisar':sys.exit(0 if revisar() else 1)
    elif a[0]=='validar':sys.exit(0 if validar() else 1)
