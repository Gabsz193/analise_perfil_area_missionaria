import pandas as pd
import numpy as np
import os

file_path = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"

def run_analysis():
    if not os.path.exists(file_path):
        print(f"Erro: Arquivo '{file_path}' não encontrado.")
        return

    excel = pd.ExcelFile(file_path)
    df = pd.read_excel(file_path, sheet_name=excel.sheet_names[0])

    print("=== RESULTADOS APÓS HIGIENIZAÇÃO ===")
    print("\n📌 Comunidade (Sem contaminação de faixa etária):")
    print(df['Qual a sua comunidade?'].value_counts(dropna=False).to_string())

    print("\n📌 Faixa Etária (Consolidada):")
    print(df['Faixa etária'].value_counts(dropna=False).to_string())

    print("\n📌 Situação Ocupacional (Sem ponto e vírgula extra):")
    print(df['Situação ocupacional'].value_counts(dropna=False).to_string())

if __name__ == "__main__":
    run_analysis()
