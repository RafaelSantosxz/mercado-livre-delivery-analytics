# Registro de validação
Execução em 28/12/2026, ambiente Linux Python 3.12.16; pandas 2.2.3, NumPy 2.3.5, Matplotlib 3.10.8, XlsxWriter 3.3.5, ReportLab 4.4.10.

## Passou
- `python analise_dados.py`: 2 linhas, sem nulos/duplicatas na origem, resultados coincidem com indicadores originais.
- Coleta oficial: abril no MJSP HTTP 503 (não usado). Agosto e setembro via Consumidor.gov.br HTTP 200, CRC ZIP e SHA-256 documentados. CSV UTF-8 BOM, 19 campos. 394.120 e 358.865 linhas, todos os dias presentes. 9.652 e 9.488 Mercado Livre; 1.919 e 1.812 entregas.
- `python iniciar.py`: executou todos os passos e gerou saída validada. SQLite PRAGMA integrity_check = ok, foreign_key_check vazio e pandas/SQL reconciliados por total e motivo. 3.731 casos, 1.157 resolvidas, 441 não resolvidas, 2.133 sem avaliação, 1.598 avaliadas.
- `python -m unittest discover -s tests -v`: 11/11 (filtro, nulos/denominadores, mês inválido/incompleto/duplicado, UF/status/rótulo inválido, histogramas, insumos ausentes e reconciliação). Casos artificiais apenas em pastas temporárias; nenhum resultado artificial no pacote.
- Excel aberto com openpyxl: 11 abas, dois gráficos, cartões com valores conferidos. PDF 3 páginas A4 e texto conferido. PNGs íntegros. Originais do ZIP conferidos byte a byte.
- Fontes Procon 2024/2025 verificadas nas páginas de ranking oficiais.

## Limites e pendências
- A primeira execução Linux não permitiu abrir Power BI Desktop. Em seguida, o PBIX foi salvo e reaberto no Windows em 28/12/2026: três páginas, seis relações, indicadores reconciliados. Filtros testados: agosto (1.919 casos, 236 não resolvidos), setembro (1.812, 205), Bahia (316, 38), atraso/não entrega (2.340, 281); a limpeza restaurou 3.731. O PBIX não é distribuído nesta versão porque a portabilidade do refresh e os caminhos de origem não foram verificados em outro computador.
- O comando Windows `py` não existe no ambiente Linux; equivalente `python` executado com sucesso. Dependências deverão ser instaladas no Windows, incluindo compatibilidade da versão instalada.
- Só há dois meses consecutivos completos; setembro valida estabilidade do líder de agosto, sem generalizar. Não há identificador de reclamação, dados internos de pedidos ou controle experimental.
- Os relatórios agregados já estão completos; ainda assim, a recomendação de piloto é uma hipótese, sem impacto medido.
