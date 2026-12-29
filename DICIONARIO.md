# Dicionário dos dados
## Fonte mensal oficial
CSV finalizadas AAAA-MM, 19 colunas: Região, UF, Cidade, Sexo, Faixa Etária, Data Finalização, Tempo Resposta, Nome Fantasia, Segmento de Mercado, Área, Assunto, Grupo Problema, Problema, Como Comprou Contratou, Procurou Empresa, Respondida, Situação, Avaliação Reclamação, Nota do Consumidor. Usamos apenas atributos necessários; cidade, sexo e idade não aparecem nas saídas. Não há chave de reclamação no exportado. Não desduplicamos linhas iguais sem chave confiável, pois podem ser reclamações distintas. Evitamos arquivos de mesmo mês e conferimos o intervalo de datas de finalização.
- Nome Fantasia: filtro exato normalizado Mercado Livre. Situação finalizada avaliada ou não avaliada; valida coerência com Avaliação Reclamação.
- Grupo Problema: rótulo oficial Entrega do Produto (inclui montagem). Problema: quatro rótulos, normalizando espaços/acentos; nova categoria interrompe para revisão.
- UF: unidade federativa; mês: mês de Data Finalização, não de abertura.
- Tempo Resposta: dias (nulo quando não informado). Nota do Consumidor: 1 a 5, nulo se ausente.
- Respondida: S/N; resposta não equivale a solução.
## Tabelas agregadas
| Tabela | Grão / campos |
|---|---|
| fato_entrega | mês, UF, motivo; casos, resolvidas, nao_resolvidas, sem_avaliacao, avaliadas; taxas em percentual 0–100, amostra_pequena (avaliadas < 30). |
| dim_mes / dim_uf / dim_motivo | chaves únicas das dimensões |
| distribuicao | mês, UF, motivo, métrica (prazo/nota), valor (nulo quando ausente), quantidade; permite mediana ponderada e média por filtros, não associação entre nota e prazo individual. |
| prioridades | agregação por motivo, parcela e Pareto acumulado de não resolvidas. |
| por_mes / por_uf / motivo_mes | agregações marginais, ranking por volume não resolvido em cada mês. |
| metricas_motivo_mes / metricas_totais | n e ausentes, média, mediana, Q1, Q3, desvio-padrão amostral para prazo e nota; respondidas. |
| revisar_rotulos | mês/grupo/rótulo/casos, selecionado true/false. Todas as categorias do Mercado Livre, audita cobertura do filtro oficial. |
| historico_sp | ano, empresa, reclamações fundamentadas, índice atendidas, cobertura municipal e fonte; não atendidas %, variações, estimativas arredondadas de atendidas e não atendidas. |
| auditoria.json | origem, mês, colunas, hashes SHA-256 dos CSVs, linhas antes/depois, linhas idênticas sem chave. |
## Fórmulas
Casos = resolvidas + não resolvidas + sem avaliação. Avaliadas = resolvidas + não resolvidas.
Taxa analítica não resolvidas = 100 × não resolvidas / avaliadas. Cobertura avaliação = 100 × avaliadas / casos. Divisão zero: NULL / NA, não zero.
Índice oficial solução = 100 × (resolvidas + sem avaliação) / casos. Não confundir com taxa analítica.
Pareto = acumulado de não resolvidas ordenado por volume, depois casos e motivo. Amostra pequena é alerta de interpretação, não exclusão automática.

## Revisão do filtro no período
19.140 casos Mercado Livre total (todos os motivos), 3.731 selecionados (19,49%). Agosto: 1.919/9.652; Setembro: 1.812/9.488. Fora do grupo oficial, revisão por termos entrega/extravio/frete/rastreio encontrou cobrança adicional não informada (frete/montagem/taxas: 35 em agosto e 61 em setembro) e não entrega de contrato/documentação (2 e 6). Esses não descrevem diretamente entrega física e foram excluídos. Outros motivos de logística potencialmente classificados fora do grupo permanecem uma limitação; não reclassificamos sem justificar.
