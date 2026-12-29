"""Reproducible, local-only processing for Project 02. Outputs contain aggregates only."""
from __future__ import annotations
import argparse, hashlib, json, re, shutil, sqlite3, tempfile, unicodedata
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent
FIELDS = ['Região','UF','Data Finalização','Tempo Resposta','Nome Fantasia','Grupo Problema','Problema',
          'Respondida','Situação','Avaliação Reclamação','Nota do Consumidor']
UF = set('AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO'.split())
STATUS = {'resolvida':'Resolvida','nao resolvida':'Não resolvida','nao avaliada':'Sem avaliação'}
ISSUES = {
 'nao entrega / demora na entrega do produto':'Não entrega / demora na entrega do produto',
 'produto entregue incompleto / diferente do pedido':'Produto entregue incompleto / diferente do pedido',
 'produto entregue incompleto / diferente do pedido / danificado':'Produto entregue incompleto / diferente do pedido / danificado',
 'demora na montagem / montagem incorreta / incompleta':'Demora na montagem / montagem incorreta / incompleta',
}
KEYS = ['mes','uf','motivo']
COUNT = ['casos','resolvidas','nao_resolvidas','sem_avaliacao','avaliadas']
OUT_COLS = KEYS + COUNT + ['taxa_nao_resolvidas_pct','cobertura_avaliacao_pct','amostra_pequena']
CATALOG = {
 '2026-08': 'https://www.consumidor.gov.br/pages/publicacao/externo/20260900000010980/download',
 '2026-09': 'https://www.consumidor.gov.br/pages/publicacao/externo/20261000000011035/download',
}
def norm(v):
    return ' '.join(''.join(x for x in unicodedata.normalize('NFKD',str(v)) if not unicodedata.combining(x)).lower().split())
def require(cond,msg):
    if not bool(cond): raise ValueError(msg)
def ratio(a,b):
    return 100*a/b.replace(0,np.nan)
def stats(c, group):
    c=c.copy()
    out=c.groupby(group,dropna=False,sort=True).agg(casos=('resultado','size'),
        resolvidas=('resultado',lambda x:(x=='Resolvida').sum()),
        nao_resolvidas=('resultado',lambda x:(x=='Não resolvida').sum()),
        sem_avaliacao=('resultado',lambda x:(x=='Sem avaliação').sum())).reset_index()
    out['avaliadas']=out.resolvidas+out.nao_resolvidas
    out['taxa_nao_resolvidas_pct']=ratio(out.nao_resolvidas,out.avaliadas)
    out['cobertura_avaliacao_pct']=ratio(out.avaliadas,out.casos)
    out['amostra_pequena']=out.avaliadas<30
    return out
def read_month(path):
    m=re.search(r'\d{4}-\d{2}',path.name)
    require(m is not None,f'Nome sem AAAA-MM: {path.name}')
    month=m.group()
    raw=pd.read_csv(path,sep=';',encoding='utf-8-sig',dtype=str)
    require(set(FIELDS).issubset(raw.columns),'Esquema incompatível: '+str(set(FIELDS)-set(raw.columns)))
    dates=pd.to_datetime(raw['Data Finalização'],format='%Y-%m-%d',errors='raise')
    require(dates.notna().all() and dates.dt.strftime('%Y-%m').eq(month).all(),'Datas fora do mês declarado')
    expected=pd.Period(month).days_in_month
    require(dates.dt.day.nunique()==expected, 'Arquivo não cobre todos os dias do mês')
    company=raw['Nome Fantasia'].map(norm).eq('mercado livre')
    ml=raw.loc[company,FIELDS].copy()
    require(len(ml)>0,'Sem Mercado Livre')
    state=ml['Situação'].map(norm)
    require(state.isin(['finalizada avaliada','finalizada nao avaliada']).all(),'Situação não prevista')
    evaluation=ml['Avaliação Reclamação'].map(norm)
    require(evaluation.isin(STATUS).all(),'Avaliação não prevista: '+str(evaluation[~evaluation.isin(STATUS)].unique()))
    require((state.eq('finalizada nao avaliada')==evaluation.eq('nao avaliada')).all(),'Situação e avaliação contraditórias')
    selected=ml['Grupo Problema'].map(norm).eq('entrega do produto')
    labels=ml.groupby(['Grupo Problema','Problema'],dropna=False).size().reset_index(name='casos')
    labels['selecionado']=labels['Grupo Problema'].map(norm).eq('entrega do produto')
    labels['mes']=month
    c=ml.loc[selected].copy()
    require(len(c)>0,'Sem grupo Entrega do Produto')
    p=c['Problema'].map(norm)
    require(p.isin(ISSUES).all(),'Revisar novo rótulo de entrega: '+str(p[~p.isin(ISSUES)].unique()))
    require(c['UF'].isin(UF).all(),'UF não reconhecida')
    days=pd.to_numeric(c['Tempo Resposta'],errors='raise')
    rating=pd.to_numeric(c['Nota do Consumidor'],errors='raise')
    require(days.dropna().ge(0).all() and days.dropna().mod(1).eq(0).all(),'Prazo inválido')
    require(rating.dropna().between(1,5).all() and rating.dropna().mod(1).eq(0).all(),'Nota inválida')
    require(c['Respondida'].isin(['S','N']).all(),'Respondida desconhecida')
    out=pd.DataFrame({'mes':month,'uf':c.UF,'motivo':p.map(ISSUES),'resultado':evaluation.loc[c.index].map(STATUS),
                      'tempo_resposta':days,'nota':rating,'respondida':c.Respondida.eq('S')})
    dup=int(raw.duplicated().sum())
    audit={'mes':month,'arquivo':path.name,'url':CATALOG.get(month,''),'sha256_csv':hashlib.sha256(path.read_bytes()).hexdigest(),
           'colunas':list(raw.columns),'linhas_origem':len(raw),'mercado_livre_finalizadas':len(ml),'entrega':len(out),
           'datas_min':str(dates.min().date()),'datas_max':str(dates.max().date()),
           'linhas_identicas_sem_chave_todas_empresas':dup,'chave_unica':None}
    return out.reset_index(drop=True),labels,audit

def distributions(c):
    frames=[]
    for field,metric in [('tempo_resposta','Tempo de resposta (dias)'),('nota','Nota do consumidor')]:
        df=c.groupby(KEYS+[field],dropna=False).size().reset_index(name='quantidade').rename(columns={field:'valor'})
        df['metrica']=metric
        frames.append(df[KEYS+['metrica','valor','quantidade']])
    return pd.concat(frames,ignore_index=True)

def metric_summary(c,group):
    rows=[]
    for key, d in c.groupby(group,sort=True):
        key=(key,) if not isinstance(key,tuple) else key
        row=dict(zip(group,key))
        for field, prefix in [('tempo_resposta','dias_resposta'),('nota','nota')]:
            s=d[field].dropna()
            row.update({prefix+'_n':len(s),prefix+'_ausentes':len(d)-len(s),prefix+'_media':s.mean(),
                        prefix+'_mediana':s.median() if len(s) else np.nan,
                        prefix+'_q1':s.quantile(.25) if len(s) else np.nan,
                        prefix+'_q3':s.quantile(.75) if len(s) else np.nan,
                        prefix+'_desvio_padrao':s.std(ddof=1) if len(s)>1 else np.nan})
        row['respondidas']=int(d.respondida.sum())
        rows.append(row)
    return pd.DataFrame(rows)

def write_csv(d,path):
    d.to_csv(path,index=False,encoding='utf-8-sig',float_format='%.6f')

def build_db(db,fact,hist,dist,metric,labels):
    with sqlite3.connect(db) as con:
        con.execute("PRAGMA foreign_keys=ON")
        con.executescript("""
        CREATE TABLE dim_mes(mes TEXT PRIMARY KEY);
        CREATE TABLE dim_uf(uf TEXT PRIMARY KEY);
        CREATE TABLE dim_motivo(motivo TEXT PRIMARY KEY);
        CREATE TABLE fato_entrega(mes TEXT REFERENCES dim_mes,uf TEXT REFERENCES dim_uf,
          motivo TEXT REFERENCES dim_motivo,casos INTEGER NOT NULL CHECK(casos>=0),
          resolvidas INTEGER NOT NULL CHECK(resolvidas>=0),nao_resolvidas INTEGER NOT NULL CHECK(nao_resolvidas>=0),
          sem_avaliacao INTEGER NOT NULL CHECK(sem_avaliacao>=0),avaliadas INTEGER NOT NULL CHECK(avaliadas>=0),
          taxa_nao_resolvidas_pct REAL,cobertura_avaliacao_pct REAL,amostra_pequena INTEGER,
          PRIMARY KEY(mes,uf,motivo),CHECK(casos=resolvidas+nao_resolvidas+sem_avaliacao),
          CHECK(avaliadas=resolvidas+nao_resolvidas));
        """)
        for d in KEYS: con.executemany(f'INSERT INTO dim_{d} VALUES (?)',[(v,) for v in sorted(fact[d].unique())])
        for name,d in [('fato_entrega',fact),('historico_sp',hist),('distribuicao',dist),('metricas_motivo_mes',metric),('revisar_rotulos',labels)]:
            d.to_sql(name,con,if_exists='append',index=False)
        con.executescript((ROOT/'consultas.sql').read_text(encoding='utf-8'))
        s=pd.read_sql_query('SELECT SUM(casos) casos,SUM(resolvidas) resolvidas,SUM(nao_resolvidas) nao_resolvidas,SUM(sem_avaliacao) sem_avaliacao,SUM(avaliadas) avaliadas FROM fato_entrega',con)
        require(s.iloc[0].tolist()==fact[COUNT].sum().tolist(),'Divergência SQL/Pandas')
        p=pd.read_sql_query('SELECT motivo,casos,nao_resolvidas,avaliadas FROM v_prioridades ORDER BY motivo',con)
        x=fact.groupby('motivo')[['casos','nao_resolvidas','avaliadas']].sum().reset_index()
        pd.testing.assert_frame_equal(p,x,check_dtype=False)
        require(con.execute('PRAGMA integrity_check').fetchone()[0]=='ok','Banco inválido')
        require(not con.execute('PRAGMA foreign_key_check').fetchall(),'FK inválida')

def run(data_dir:Path, target:Path):
    files=sorted(data_dir.glob('*.csv'))
    require(len(files)>0,'Nenhum CSV mensal. Baixe os arquivos oficiais descritos em README.md e execute novamente.')
    chunks=[]; audits=[]; labels=[]
    for path in files:
        c,l,a=read_month(path)
        require(a['mes'] not in {x['mes'] for x in audits},'Mais de um CSV para o mesmo mês')
        chunks.append(c); labels.append(l); audits.append(a)
    c=pd.concat(chunks,ignore_index=True)
    fact=stats(c,KEYS); dist=distributions(c); labels=pd.concat(labels,ignore_index=True)
    require(fact.casos.sum()==len(c),'Contagem divergente');
    require((fact.casos==fact.resolvidas+fact.nao_resolvidas+fact.sem_avaliacao).all(),'Partição divergente')
    for _,d in dist.groupby('metrica'): require(d.quantidade.sum()==len(c),'Distribuição divergente')
    hist=pd.read_csv(ROOT/'historico_sp.csv')
    hist['nao_atendidas_pct']=(100-hist.indice_atendidas_pct).round(1)
    hist['variacao_pct']=(hist.reclamacoes_fundamentadas.pct_change()*100).round(2)
    hist['diferenca_reclamacoes']=hist.reclamacoes_fundamentadas.diff().astype('Int64')
    hist['total_nao_atendidas_estimado']=(hist.reclamacoes_fundamentadas*hist.nao_atendidas_pct/100).round().astype(int)
    hist['total_atendidas_estimado']=(hist.reclamacoes_fundamentadas*hist.indice_atendidas_pct/100).round().astype(int)
    metrics=metric_summary(c,['mes','motivo'])
    reasons=stats(c,['motivo']).sort_values(['nao_resolvidas','casos','motivo'],ascending=[False,False,True])
    reasons['parcela_nao_resolvidas_pct']=reasons.nao_resolvidas/fact.nao_resolvidas.sum()*100 if fact.nao_resolvidas.sum() else np.nan
    reasons['pareto_acumulado_pct']=reasons.parcela_nao_resolvidas_pct.cumsum()
    monthly=stats(c,['mes']); byuf=stats(c,['uf']).sort_values('nao_resolvidas',ascending=False)
    month_reason=stats(c,['mes','motivo'])
    month_reason['ranking_volume']=month_reason.groupby('mes').nao_resolvidas.rank(method='dense',ascending=False).astype(int)
    tables={'fato_entrega':fact,'distribuicao':dist,'historico_sp':hist,'prioridades':reasons,'por_mes':monthly,
            'por_uf':byuf,'motivo_mes':month_reason,'metricas_motivo_mes':metrics,'metricas_totais':metric_summary(c,['mes']),
            'revisar_rotulos':labels,'dim_mes':fact[['mes']].drop_duplicates().sort_values('mes'),
            'dim_uf':fact[['uf']].drop_duplicates().sort_values('uf'),'dim_motivo':fact[['motivo']].drop_duplicates().sort_values('motivo')}
    target.parent.mkdir(parents=True,exist_ok=True)
    staging=Path(tempfile.mkdtemp(prefix='saida_tmp_',dir=target.parent))
    try:
        for n,d in tables.items():write_csv(d,staging/(n+'.csv'))
        build_db(staging/'analise.db',fact,hist,dist,metrics,labels)
        (staging/'auditoria.json').write_text(json.dumps({'status':'validado','meses':audits,'total_entrega':len(c),
            'reconciliacao':'pandas/SQLite: OK','duplicatas':'Sem identificador; não excluídas. Meses por finalização sem sobreposição.'},ensure_ascii=False,indent=2),encoding='utf-8')
        from reports import generate
        generate(tables,staging)
        # Replace only after all artifacts validate. Preserve older snapshot.
        if target.exists():
            previous=target.with_name(target.name+'_anterior')
            if previous.exists(): shutil.rmtree(previous)
            target.rename(previous)
        staging.rename(target)
    except BaseException:
        shutil.rmtree(staging,ignore_errors=True)
        raise
    print(f'Validado: {len(c):,} reclamações, {len(audits)} meses. Saída: {target}')
    print(reasons.to_string(index=False))
    print(monthly.to_string(index=False))
    return tables

def main():
    p=argparse.ArgumentParser();p.add_argument('--dados',type=Path,default=ROOT/'dados');p.add_argument('--saida',type=Path,default=ROOT/'saida')
    args=p.parse_args()
    marker=args.saida.with_name(args.saida.name+'_STATUS.txt')
    marker.parent.mkdir(parents=True,exist_ok=True)
    marker.write_text('EM PROCESSAMENTO: não use resultados anteriores até validar esta execução.',encoding='utf-8')
    try:
        run(args.dados,args.saida)
    except Exception as exc:
        marker.write_text('FALHOU: resultados existentes são anteriores e não representam esta execução. '+str(exc),encoding='utf-8')
        raise
    marker.write_text('VALIDADO: utilize os resultados desta execução.',encoding='utf-8')
if __name__=='__main__':main()
