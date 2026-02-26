# test_excel.py
import pandas as pd

ruta_excel = r"C:\Users\Amoreno\Desktop\PyVinculos\IMEI.xlsx"

print("=== DIAGNÓSTICO DE LECTURA DE EXCEL ===\n")

# 1. Leer sin especificar dtype
print("1. Lectura normal:")
df1 = pd.read_excel(ruta_excel)
print(f"   IMEI tipo: {df1['IMEI'].dtype}")
print(f"   Primer IMEI: {df1['IMEI'].iloc[0]} (tipo: {type(df1['IMEI'].iloc[0])})")
print()

# 2. Leer forzando como string
print("2. Lectura como string:")
df2 = pd.read_excel(ruta_excel, dtype={'IMEI': str})
print(f"   IMEI tipo: {df2['IMEI'].dtype}")
print(f"   Primer IMEI: {df2['IMEI'].iloc[0]} (tipo: {type(df2['IMEI'].iloc[0])})")
print()

# 3. Convertir después
print("3. Conversión posterior:")
df3 = pd.read_excel(ruta_excel)
df3['IMEI'] = df3['IMEI'].astype(str)
print(f"   IMEI tipo: {df3['IMEI'].dtype}")
print(f"   Primer IMEI: {df3['IMEI'].iloc[0]} (tipo: {type(df3['IMEI'].iloc[0])})")
print()

print("=== SOLUCIÓN RECOMENDADA ===")
print("Usa la opción 3 en data_processor.py")