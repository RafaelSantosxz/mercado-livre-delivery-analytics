"""Reconstrução das aulas 1 a 5. Execute com py analise_dados.py."""
from pathlib import Path
import pandas as pd

pasta = Path(__file__).resolve().parent
df = pd.read_csv(pasta / "historico_sp.csv").sort_values("ano")
print(df.shape, df.columns)
df.info()
print(df.isna().sum())
print("Duplicatas:", df.duplicated().sum())
assert df["ano"].is_unique and df["indice_atendidas_pct"].between(0, 100).all()
volume = df["reclamacoes_fundamentadas"]
df["nao_atendidas_pct"] = (100 - df["indice_atendidas_pct"]).round(1)
df["variacao_pct"] = (volume.pct_change() * 100).round(2)
df["diferenca_reclamacoes"] = volume.diff().astype("Int64")
df["total_nao_atendidas_estimado"] = (volume * df["nao_atendidas_pct"] / 100).round().astype(int)
print(df.drop(columns="fonte").to_string(index=False))
df.to_csv(pasta / "indicadores_anuais.csv", index=False, encoding="utf-8-sig")
