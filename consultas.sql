-- SQLite: use analise.db. Run these definitions once; examples below are SELECTs.
CREATE VIEW IF NOT EXISTS v_prioridades AS
WITH totals AS (
 SELECT m.motivo,SUM(f.casos) casos,SUM(f.resolvidas) resolvidas,SUM(f.nao_resolvidas) nao_resolvidas,
        SUM(f.sem_avaliacao) sem_avaliacao,SUM(f.avaliadas) avaliadas
 FROM fato_entrega f JOIN dim_motivo m ON f.motivo=m.motivo GROUP BY m.motivo
)
SELECT *,100.0*nao_resolvidas/NULLIF(avaliadas,0) taxa_nao_resolvidas_pct,
 100.0*avaliadas/NULLIF(casos,0) cobertura_avaliacao_pct,
 CASE WHEN avaliadas<30 THEN 1 ELSE 0 END amostra_pequena,
 100.0*SUM(nao_resolvidas) OVER(ORDER BY nao_resolvidas DESC,casos DESC,motivo ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) /
 NULLIF(SUM(nao_resolvidas) OVER(),0) pareto_acumulado_pct
FROM totals;

CREATE VIEW IF NOT EXISTS v_estabilidade AS
WITH mensal AS (
 SELECT mes,motivo,SUM(nao_resolvidas) nao_resolvidas,SUM(avaliadas) avaliadas
 FROM fato_entrega GROUP BY mes,motivo
)
SELECT *,DENSE_RANK() OVER(PARTITION BY mes ORDER BY nao_resolvidas DESC) AS ranking_volume,
 100.0*nao_resolvidas/NULLIF(avaliadas,0) AS taxa_nao_resolvidas_pct
FROM mensal;
CREATE VIEW IF NOT EXISTS v_uf AS
SELECT u.uf,SUM(f.casos) casos,SUM(f.nao_resolvidas) nao_resolvidas,SUM(f.avaliadas) avaliadas,
  100.0*SUM(f.nao_resolvidas)/NULLIF(SUM(f.avaliadas),0) taxa_nao_resolvidas_pct,
  100.0*SUM(f.avaliadas)/NULLIF(SUM(f.casos),0) cobertura_avaliacao_pct
FROM dim_uf u JOIN fato_entrega f USING(uf) GROUP BY u.uf;

-- Execute separately:
-- SELECT * FROM v_prioridades ORDER BY nao_resolvidas DESC;
-- SELECT * FROM v_estabilidade ORDER BY mes,ranking_volume,motivo;
-- SELECT * FROM v_uf ORDER BY nao_resolvidas DESC;
-- SELECT ano,reclamacoes_fundamentadas,indice_atendidas_pct FROM historico_sp ORDER BY ano;
-- SELECT * FROM metricas_motivo_mes ORDER BY mes,motivo;
