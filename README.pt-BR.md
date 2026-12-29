# Mercado Livre | Análise de reclamações de entrega

Estudo independente de portfólio, desenvolvido com assistência de IA e revisado por meio de prática e interpretação. Não é trabalho contratado pelo Mercado Livre.

![Gráficos executivos](results/dashboard.png)

## Pergunta de negócio
Qual motivo de entrega concentra mais avaliações não resolvidas e qual ação merece um teste piloto?

## Resultados
Dados públicos do Consumidor.gov.br, reclamações finalizadas em agosto e setembro de 2026: 3.731 casos de entrega, 1.157 resolvidos, 441 não resolvidos e 2.133 sem avaliação. Entre 1.598 avaliadas, a taxa de não resolução foi 27,60%; a cobertura de avaliação foi 42,83%. Atraso ou não entrega concentrou 281 dos 441 casos não resolvidos (63,72%), maior volume nos dois meses. Não é uma medida da taxa de atraso dos pedidos.

## Processo
Python/pandas para importar, limpar, validar e agregar os CSVs; SQLite para conferir contagens e consultas SQL; visualização em Power BI e relatórios Excel/PDF. Onze testes automatizados passaram. O painel de três páginas foi reaberto e validado visualmente no Windows, incluindo os filtros de mês, UF e motivo. O PBIX com fontes locais não é distribuído; há referências de M e DAX para reconstrução.

## Recomendação
Testar comunicação proativa sobre atrasos e via rápida de resolução, comparando com atendimento usual em grupo de controle. A eficácia não foi medida.

## Limites e reprodução
Não são dados internos de pedidos, nem amostra representativa de todos os compradores. O índice oficial de solução inclui não avaliadas como resolvidas; a taxa deste projeto exclui esses casos. Não há ID único confiável. O histórico Procon-SP tem outro universo e não foi combinado com as reclamações mensais. Consulte [README em inglês](README.md), [fontes](FONTES.md), [dicionário](DICIONARIO.md) e [testes](TESTES.md). Apenas agregados de alto nível são distribuídos. Os scripts baixam as fontes oficiais localmente e verificam integridade.
