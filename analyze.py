import pandas as pd
import json

file_path = "ÁREA MISSIONÁRIA SAGRADA FAMÍLIAJAPIIM 2(1-364).xlsx"

try:
    excel_file = pd.ExcelFile(file_path)
    print("Sheet names:", excel_file.sheet_names)
    
    for sheet in excel_file.sheet_names:
        df = pd.read_excel(file_path, sheet_name=sheet)
        print(f"\n--- SHEET: {sheet} ---")
        print(f"Shape: {df.shape}")
        print("Columns:", list(df.columns))
        print(df.head(10))
        print("\nInfo:")
        print(df.info())
        print("\nMissing values:")
        print(df.isnull().sum())
        print("\nDescribe numerical:")
        print(df.describe(include='all'))
except Exception as e:
    print("Error:", e)
