# Fontes e rastreabilidade
Acesso: 28/12/2026. Dados públicos oficiais, uso analítico independente.

| Fonte | Período | Arquivo e verificação |
|---|---|---|
| [Consumidor.gov.br – dados abertos](https://www.consumidor.gov.br/pages/dadosabertos/externo/) | Finalizações de agosto 2026 | [ZIP oficial](https://www.consumidor.gov.br/pages/publicacao/externo/20260900000010980/download), finalizadas_2026-08.csv, 13.521.623 bytes ZIP, 132.719.015 CSV. SHA-256 ZIP f21f7cf222507df335eae3f20a46fae6c34e5c66cf8ad27a4852b668e4967c50 |
| [Consumidor.gov.br – dados abertos](https://www.consumidor.gov.br/pages/dadosabertos/externo/) | Finalizações de setembro 2026 | [ZIP oficial](https://www.consumidor.gov.br/pages/publicacao/externo/20261000000011035/download), finalizadas_2026-09.csv, 12.448.793 bytes ZIP, 120.712.540 CSV. SHA-256 ZIP 6ab18defffa6fed60a2bcd43298abb6a3a34f34f968e2e0f54d71d3e2d04de95 |
| [Catálogo MJSP](https://dados.mj.gov.br/dataset/reclamacoes-do-consumidor-gov-br) | abril 2026 | [recurso oficial](https://dados.mj.gov.br/dataset/reclamacoes-do-consumidor-gov-br/resource/a0ca4dfd-5a15-4577-a981-c60fe503c6fe) URL CSV respondeu HTTP 503 nesta coleta; não utilizado. |
| [Procon-SP – Cadastro Estadual 2024](https://www.procon.sp.gov.br/wp-content/uploads/2025/03/Fundacao-Procon-SP-CRF-2024-Cadastro-Estadual-SP.pdf#page=12) | 2024 | página 12: total 6.049, índice atendidas 30,5%; 71 Procons municipais. |
| [Procon-SP – Cadastro Estadual 2025](https://www.procon.sp.gov.br/wp-content/uploads/2026/03/Fundacao-Procon-SP-CRF-2025-16.03.2026.pdf#page=11) | 2025 | página 11: total 5.026, índice atendidas 31,2%; 126 Procons municipais. |
| [Consumidor.gov.br – metodologia FAQ](https://www.consumidor.gov.br/pages/conteudo/publico/1) | seção indicadores | Período de finalização; indicador oficial considera não avaliadas como resolvidas. |

A licença do conjunto no catálogo MJSP é Creative Commons Atribuição; o portal de dados abertos não expôs licença específica na resposta direta dos ZIPs. Mantemos atribuição a Senacon/MJSP e links para os dados. Não distribuímos os CSVs brutos ou ZIPs originais, somente agregados selecionados. Procon-SP é referenciado sem reproduzir o relatório.

O arquivo saida/auditoria.json registra SHA-256 dos CSVs, esquema, intervalo de datas e contagens. Codificação UTF-8 com BOM, separador ponto e vírgula. Cada export contempla todos os dias de um mês distinto de finalização. Sem identificador de reclamação, linhas idênticas registradas não são removidas; motivo dos dados não pode ser confundido com ordem/entrega única. 
