"""Artificial fixtures created in temporary directories. Never used as portfolio evidence."""
import calendar, tempfile, unittest, sqlite3, zipfile, json
from pathlib import Path
import pandas as pd
import pipeline

class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.p=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def make(self,month='2026-02',mutator=None):
        rows=[]
        reason='Não entrega / demora na entrega do produto'
        for day in range(1,calendar.monthrange(*map(int,month.split('-')))[1]+1):
            rows.append({'Região':'SE','UF':'SP','Data Finalização':f'{month}-{day:02}', 'Tempo Resposta':'8',
              'Nome Fantasia':'Outra empresa','Grupo Problema':'Entrega do Produto','Problema':reason,'Respondida':'S',
              'Situação':'Finalizada avaliada','Avaliação Reclamação':'Não Resolvida','Nota do Consumidor':'2'})
        rows[0]['Nome Fantasia']='  Mercado Livre '
        rows[1].update({'Nome Fantasia':'Mercado Livre','Situação':'Finalizada não avaliada','Avaliação Reclamação':'Não Avaliada','Nota do Consumidor':None})
        rows[2].update({'Nome Fantasia':'Mercado Livre','Grupo Problema':'Cobrança / Contestação','Problema':'Dificuldade / atraso na devolução de valores pagos / reembolso'})
        rows.append(dict(rows[0])) # identical source rows are retained without unique ID
        if mutator:mutator(rows)
        path=self.p/f'{month}.csv';pd.DataFrame(rows).to_csv(path,index=False,sep=';',encoding='utf-8-sig')
        return path
    def test_exact_category_and_company(self):
        c,l,a=pipeline.read_month(self.make())
        self.assertEqual(len(c),3)
        self.assertEqual(a['mercado_livre_finalizadas'],4)
        self.assertEqual(a['linhas_identicas_sem_chave_todas_empresas'],1)
        self.assertEqual(c.resultado.value_counts().to_dict(),{'Não resolvida':2,'Sem avaliação':1})
        self.assertEqual(l.loc[~l.selecionado,'casos'].sum(),1)
    def test_denominators_and_nan(self):
        c,_,_=pipeline.read_month(self.make())
        out=pipeline.stats(c,['motivo']).iloc[0]
        self.assertEqual(out.taxa_nao_resolvidas_pct,100)
        self.assertAlmostEqual(out.cobertura_avaliacao_pct,200/3)
        un=pipeline.stats(c[c.resultado.eq('Sem avaliação')],['motivo']).iloc[0]
        self.assertTrue(pd.isna(un.taxa_nao_resolvidas_pct))
    def test_unknown_labels_fail(self):
        with self.assertRaisesRegex(ValueError,'novo rótulo'):pipeline.read_month(self.make(mutator=lambda x:x[0].update(Problema='Desconhecido')))
    def test_out_of_month_fail(self):
        with self.assertRaisesRegex(ValueError,'Datas fora'):pipeline.read_month(self.make(mutator=lambda x:x[5].update({'Data Finalização':'2026-01-31'})))
    def test_incomplete_month_fail(self):
        with self.assertRaisesRegex(ValueError,'todos os dias'):pipeline.read_month(self.make(mutator=lambda x:x.pop(5)))
    def test_inconsistent_status_fail(self):
        with self.assertRaisesRegex(ValueError,'contraditórias'):pipeline.read_month(self.make(mutator=lambda x:x[0].update({'Situação':'Finalizada não avaliada'})))
    def test_bad_uf_fail(self):
        with self.assertRaisesRegex(ValueError,'UF'):pipeline.read_month(self.make(mutator=lambda x:x[0].update(UF='XX')))
    def test_duplicate_month_fail(self):
        f=self.make()
        (self.p/'copy_2026-02.csv').write_bytes(f.read_bytes())
        with self.assertRaisesRegex(ValueError,'Mesmo mês|mesmo mês'):pipeline.run(self.p,self.p/'out')
        self.assertFalse((self.p/'out').exists())
    def test_distribution_totals(self):
        c,_,_=pipeline.read_month(self.make())
        dist=pipeline.distributions(c)
        self.assertTrue((dist.groupby('metrica').quantidade.sum()==3).all())
    def test_missing_inputs_no_overwrite(self):
        old=self.p/'out';old.mkdir();(old/'example.txt').write_text('previous')
        with self.assertRaisesRegex(ValueError,'Nenhum CSV'):pipeline.run(self.p,old)
        self.assertEqual((old/'example.txt').read_text(),'previous')
    def test_database_reconciliation(self):
        c,l,_=pipeline.read_month(self.make())
        fact=pipeline.stats(c,pipeline.KEYS)
        hist=pd.read_csv(pipeline.ROOT/'historico_sp.csv')
        db=self.p/'test.db'
        pipeline.build_db(db,fact,hist,pipeline.distributions(c),pipeline.metric_summary(c,['mes','motivo']),l)
        with sqlite3.connect(db) as con:
            self.assertEqual(con.execute('SELECT sum(casos),sum(nao_resolvidas) FROM fato_entrega').fetchone(),(3,2))
            self.assertEqual(con.execute('SELECT MAX(pareto_acumulado_pct) FROM v_prioridades').fetchone()[0],100.0)
if __name__=='__main__':unittest.main()
