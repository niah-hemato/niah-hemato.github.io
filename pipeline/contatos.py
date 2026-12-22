# Reaproveita e-mail/telefone institucional de um mesmo centro entre estudos. Uso: python3 contatos.py [estudos.json]
import json,re,sys,unicodedata,collections
P=sys.argv[1] if len(sys.argv)>1 else 'estudos.json'
def nz(s):return re.sub(r'\s+',' ',re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower())).strip()
GEN=re.compile(r'^(research site|clinical trial site|(gsk|novartis) investigati\w+ site|site)$')
R=[('hc_fmusp',r'(hospital (d[ae]s? )?clinicas.*(fmusp|usp|universidade de sao paulo|medicina da u s p)|hcfmusp|hc da fmusp|clinical hospital of medicine school at sao paulo|university of sao paulo medical school)','sao paulo'),
 ('hc_fmrp',r'(clinicas.*(ribeirao|fmrp)|fmrp|hospital de clinicas de ribeirao)',None),('hemocentro_rp',r'hemocentro de ribeirao',None),
 ('icesp',r'(icesp|instituto do cancer do estado)',None),('itaci',r'itaci',None),('unicamp',r'(unicamp|universidade estadual de campinas|state university of campinas)',None),
 ('hemorio',r'hemorio',None),('hemoes',r'(hemoes|marcos daniel)',None),('inca',r'(\binca\b|instituto nacional d[eo] cancer)',None),
 ('barretos_inf',r'infanto juvenil de barretos',None),('barretos',r'(pio xii|hospital de amor|cancer de barretos)',None),('hcpa',r'hospital de clinicas de porto alegre',None),
 ('erasto',r'erasto',None),('amaral',r'amaral carvalho',None),('einstein',r'einstein',None),('sirio_df',r'sirio libanes',r'brasilia'),('sirio_sp',r'sirio libanes',r'sao paulo'),
 ('idor_sp',r'(\bidor\b|d ?or de pesquisa|instituto dor|d or pesquisa)','sao paulo'),('idor_df',r'(\bidor\b|d ?or de pesquisa|instituto dor|d or pesquisa)','brasilia'),
 ('idor_ba',r'(\bidor\b|d ?or de pesquisa|instituto dor)','salvador'),('idor_rj',r'(\bidor\b|d ?or de pesquisa|instituto dor)','rio de janeiro'),
 ('bp',r'(beneficencia portuguesa|hospital bp|portuguesa de sao paulo)',None),('nove_julho',r'(nove de julho|9 de julho)',None),('paulistano',r'paulistano',None),
 ('accamargo',r'camargo',None),('famerp',r'(funfarme|famerp|faculdade regional de medicina)',None),('liga_natal',r'liga norte',None),('marcelina',r'marcelina',None),
 ('samaritano',r'samaritano',None),('imip',r'(imip|fernando figueira)',None),('multihemo',r'multihemo',None),('oswaldo',r'oswaldo cruz',None),
 ('unifesp',r'(unifesp|universidade federal de sao paulo)',None),('ufg',r'(goias|\bufg\b)',None),('sao_rafael',r'sao rafael',None),('uopeccan',r'uopeccan',None),
 ('sao_vicente_pf',r'sao vicente de paulo',None),('santa_rita_es',r'santa rita',None),('etica_ba',r'(etica|amo)',r'salvador'),('caxias',r'caxias',None),('americas_rj',r'americas',r'rio de janeiro'),
 ('mae_de_deus',r'hospital mae de deus',None),('cgi_poa',r'centro gaucho',None),('moinhos',r'moinhos',None),('oncomed',r'oncomed',None),('sao_lucas',r'sao lucas',None)]
def chave(c):
    n=nz(re.sub(r'\(\s*site[^)]*\)|site number\s*:\s*\w+|/id#\s*\d+','',c['nome'],flags=re.I));cid=nz(c.get('cidade'))
    if GEN.match(n):return None
    for k,rx,city in R:
        if re.search(rx,n) and (city is None or city in cid or (city=='sao paulo' and cid in('sp',''))):return k
    return n+'|'+cid
def celular(t):
    d=re.sub(r'\D','',t or '');d=d[2:] if d.startswith('55') and len(d)>11 else d
    return len(d)==11 and d[2]=='9'
INST=re.compile(r'(pesq|research|recrut|nucleo|captacao|centro|estudos|ensaio|trial|protocol|contato|atendimento|terapia|upc|crc|clinicalresearch|oncologia|hematologia)',re.I)
LIVRE=re.compile(r'@(gmail|yahoo|hotmail|outlook|live|uol|bol|terra|icloud)\.',re.I)
def pessoal(email,c):
    """Só reaproveita e-mail institucional: domínio da instituição e nome de setor (pesquisa, recrutamento, núcleo...), nunca e-mail de pessoa."""
    return bool(LIVRE.search(email)) or not INST.search(email.split('@')[0])
E=json.load(open(P));B=collections.defaultdict(lambda:{'email':None,'tel':None})
for e in E:
    for c in e['centros']:
        if c.get('fonteContato','').startswith('Reaproveitado'):continue
        k=chave(c)
        if not k:continue
        if c.get('email') and not pessoal(c['email'],c) and not B[k]['email']:B[k]['email']=(c['email'],e.get('sigla') or e['registro'])
        if c.get('tel') and not celular(c['tel']) and not B[k]['tel']:B[k]['tel']=(c['tel'],e.get('sigla') or e['registro'])
n=collections.Counter()
for e in E:
    src='ABHH' if e['id'].startswith('abhh') else 'ClinicalTrials.gov'
    for c in e['centros']:
        if (c.get('email') or c.get('tel')) and not c.get('fonteContato'):c['fonteContato']=('Informado pelo usuário' if c.get('manual') else src)
        k=chave(c)
        if not k:continue
        add=[]
        if not c.get('email') and B[k]['email']:c['email']=B[k]['email'][0];add.append(('e-mail',B[k]['email'][1]))
        if not c.get('tel') and B[k]['tel']:c['tel']=B[k]['tel'][0];add.append(('telefone',B[k]['tel'][1]))
        if add:
            c['fonteContato']=(c.get('fonteContato','')+'; ' if c.get('fonteContato') else '')+'Reaproveitado de outro estudo do mesmo centro: '+', '.join(f'{a} ({b})' for a,b in add)
            n['centros']+=1;n['emails']+=any(a=='e-mail' for a,_ in add);n['tels']+=any(a=='telefone' for a,_ in add)
import os
W=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'contatos_web.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'contatos_web.json')) else {}
for e in E:
    for c in e['centros']:
        k=chave(c);w=W.get(k) if k else None
        if not w:continue
        if w.get('listados') is not None:
            c['noSite']='listado' if (e.get('registro') in w['listados'] or e['id'] in w['listados']) else 'não listado'
            if w.get('paginaEstudos'):c['siteUrl']=w['paginaEstudos']
        add=[]
        # contato específico do estudo publicado no site da instituição: substitui tudo
        es=(w.get('estudos') or {}).get(e.get('registro') or '') or (w.get('estudos') or {}).get(e['id'])
        if es:
            for f in ('email','tel','contato'):
                if es.get(f):c[f]=es[f]
            c['fonteContato']=es.get('fonte') or w.get('fonte','');n['web_estudo']+=1;continue
        # contato institucional verificado no site da instituição (substitui=True): troca o que não veio do ClinicalTrials.gov nesta semana
        if w.get('substitui') and not (c.get('fonteContato','').startswith('ClinicalTrials.gov') and not c.get('fonteContato','').startswith('ClinicalTrials.gov; Reaproveitado')):
            for f,lab in (('email','e-mail'),('tel','telefone')):
                if w.get(f) and c.get(f)!=w[f]:c[f]=w[f];add.append(lab)
            if add or w.get('email') or w.get('tel'):c['fonteContato']=w['fonte'];n['web_inst']+=1
            continue
        if not c.get('email') and w.get('email'):c['email']=w['email'];add.append('e-mail')
        if not c.get('tel') and w.get('tel'):c['tel']=w['tel'];add.append('telefone')
        if add:c['fonteContato']=(c.get('fonteContato','')+'; ' if c.get('fonteContato') else '')+' e '.join(add)+': '+w['fonte'];n['web']+=1
json.dump(E,open(P,'w'),ensure_ascii=False)
tot=sum(len(e['centros']) for e in E);sem=sum(1 for e in E for c in e['centros'] if not c.get('email') and not c.get('tel'))
gen=sum(1 for e in E for c in e['centros'] if chave(c) is None)
print(dict(n),'| centros-estudo',tot,'| ainda sem e-mail e sem telefone',sem,'| genéricos (sem nome do centro)',gen)
