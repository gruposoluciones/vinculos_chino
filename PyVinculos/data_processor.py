import pandas as pd
import json
from typing import List, Dict, Any, Optional, Tuple

# Constantes para nombres de columnas esperados
COL_FECHA_HORA = "Fecha y Hora de Vinculación/Desvinculación"
COL_NUMERO = "Número de Servicio Móvil"
COL_IMEI = "IMEI"

def _find_columns(df: pd.DataFrame) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """Busca columnas por coincidencias parciales (Lógica de la versión flexible)."""
    
    def encontrar_columna(patrones):
        for patron in patrones:
            for col in df.columns:
                if patron.lower() in col.lower():
                    return col
        return None

    col_fecha_hora = encontrar_columna(["Fecha y Hora", "FechaHora", "Vinculación", "DateTime"])
    col_numero = encontrar_columna(["Número de Servicio Móvil", "Número", "Servicio", "Celular", "Mobile"])
    col_imei = encontrar_columna(["IMEI", "Imei"])
    
    return col_fecha_hora, col_numero, col_imei


def procesar_excel_a_cytoscape(
    ruta_excel: str,
    modo_flexible: bool = False
) -> Optional[Dict[str, Any]]:
    """
    Carga el Excel, valida/encuentra columnas y construye los elementos de Cytoscape.
    AHORA: Agrupa relaciones por par (IMEI-Número) y cuenta ocurrencias.
    """
    try:
        df = pd.read_excel(ruta_excel, dtype={COL_IMEI: str, COL_NUMERO: str})  # <--- FORZAR COMO STRING
    except FileNotFoundError:
        print(f"❌ No se encontró el Excel: {ruta_excel}")
        return None
    except Exception as e:
        # Si falla con columnas específicas, intentar sin especificar dtype
        try:
            df = pd.read_excel(ruta_excel)
            # Convertir columnas a string después de cargar
            if COL_IMEI in df.columns:
                df[COL_IMEI] = df[COL_IMEI].astype(str)
            if COL_NUMERO in df.columns:
                df[COL_NUMERO] = df[COL_NUMERO].astype(str)
        except Exception as e2:
            print(f"❌ Error al leer el Excel: {e2}")
            return None

    df.columns = df.columns.str.strip()
    
    col_fh, col_num, col_imei = None, None, None
    
    if modo_flexible:
        col_fh, col_num, col_imei = _find_columns(df)
    else:
        col_fh, col_num, col_imei = COL_FECHA_HORA, COL_NUMERO, COL_IMEI
    
    if not all(c in df.columns for c in [col_fh, col_num, col_imei] if c is not None):
        print("❌ FALTAN COLUMNAS ESENCIALES o no se pudieron identificar.")
        return None
        
    print(f"✅ Columnas usadas: Fecha/Hora='{col_fh}', Número='{col_num}', IMEI='{col_imei}'")

    # ============ CORRECCIÓN 1: LIMPIAR ESPACIOS ============
    df[col_imei] = df[col_imei].astype(str).str.strip()
    df[col_num] = df[col_num].astype(str).str.strip()

    # Limpiar valores nulos como 'nan'
    df[col_imei] = df[col_imei].replace('nan', pd.NA)
    df[col_num] = df[col_num].replace('nan', pd.NA)
    # ========================================================
    
    # Preparación de datos
    df["DateTime_Obj"] = pd.to_datetime(df[col_fh], errors="coerce")
    df["Fecha_Hora"] = df["DateTime_Obj"].dt.strftime("%d/%m/%Y %H:%M:%S")

    # Construir elementos Cytoscape
    elements: List[Dict[str, Any]] = []
    vistos_nodos: set = set()
    
    # Diccionario para contar relaciones por par (imei, numero)
    relaciones_agrupadas = {}

    # PRIMERO: Crear todos los nodos
    for numero in df[col_num].dropna().unique():
        df_num = df[df[col_num] == numero].sort_values(by="DateTime_Obj")
        fechas_lista = [f for f in df_num["Fecha_Hora"].tolist() if isinstance(f, str)]
        # Formatear fechas para el tooltip
        if fechas_lista:
            # Limitar a las últimas 10 fechas para no saturar
            fechas_mostrar = fechas_lista[-10:] if len(fechas_lista) > 10 else fechas_lista
            tooltip = f"📱 Número: {numero}\n📊 Total vinculaciones: {len(df_num)}\n📅 Últimas fechas:\n" + "\n".join(fechas_mostrar)
            if len(fechas_lista) > 10:
                tooltip += f"\n... y {len(fechas_lista) - 10} más"
        else:
            tooltip = f"📱 Número: {numero}\n📊 Sin fechas válidas"
            
        node_id = f"num_{numero}"
        
        if node_id not in vistos_nodos:
            elements.append({
                "data": {
                    "id": node_id, 
                    "label": f"N° {numero}", 
                    "tooltip": tooltip,
                    "total_registros": len(df_num)  # Guardar total de registros del número
                }, 
                "classes": "numero"
            })
            vistos_nodos.add(node_id)

    # Crear nodos IMEI
    for imei in df[col_imei].dropna().unique():
        df_imei = df[df[col_imei] == imei]
        node_id = f"imei_{imei}"
        
        # CORRECCIÓN: Verificar que imei es string antes de hacer slicing
        if isinstance(imei, str) and len(imei) > 16:
            imei_label = f"IMEI {imei[:16]}..."
        else:
            imei_label = f"IMEI {imei}"
            
        if node_id not in vistos_nodos:
            elements.append({
                "data": {
                    "id": node_id, 
                    "label": imei_label,
                    "tooltip": f"📱 IMEI: {imei}\n📊 Total vinculaciones: {len(df_imei)}",
                    "imei_completo": str(imei)  # Asegurar que es string
                }, 
                "classes": "imei"
            })
            vistos_nodos.add(node_id)

    # SEGUNDO: Agrupar relaciones por par (IMEI-Número) y contar
    relaciones_agrupadas = {}
    
    for _, row in df.iterrows():
        imei = row[col_imei]
        numero = row[col_num]
        
        if pd.isna(imei) or pd.isna(numero):
            continue
        
        # Asegurar que son strings
        imei = str(imei)
        numero = str(numero)
        
        imei_id = f"imei_{imei}"
        numero_id = f"num_{numero}"
        par_key = f"{imei_id}|{numero_id}"
        
        if par_key not in relaciones_agrupadas:
            relaciones_agrupadas[par_key] = {
                "imei_id": imei_id,
                "numero_id": numero_id,
                "timestamp": int(row["DateTime_Obj"].timestamp()) if not pd.isna(row["DateTime_Obj"]) else 0,
                "fechas": [],
                "contador": 0
            }
        
        # Agregar fecha y contar
        if not pd.isna(row["DateTime_Obj"]):
            fecha_str = row["DateTime_Obj"].strftime("%d/%m/%Y %H:%M:%S")
            relaciones_agrupadas[par_key]["fechas"].append(fecha_str)
        
        relaciones_agrupadas[par_key]["contador"] += 1
    
    # TERCERO: Crear las aristas (edges) con el contador y las fechas
    for par_key, relacion in relaciones_agrupadas.items():
        # Ordenar fechas cronológicamente
        fechas = sorted(relacion["fechas"])
        
        # Crear tooltip con resumen
        if fechas:
            fechas_mostrar = fechas[-10:] if len(fechas) > 10 else fechas
            tooltip = f"📊 Vinculaciones: {relacion['contador']}\n📅 Período: {fechas[0]} - {fechas[-1]}\n📌 Últimas fechas:\n" + "\n".join(fechas_mostrar)
            if len(fechas) > 10:
                tooltip += f"\n... y {len(fechas) - 10} más"
        else:
            tooltip = f"📊 Vinculaciones: {relacion['contador']}\n📅 Sin fechas registradas"
        
        elements.append({
            "data": {
                "source": relacion["imei_id"],
                "target": relacion["numero_id"],
                "timestamp": relacion["timestamp"],
                "contador": relacion["contador"],
                "label": f"{relacion['contador']}",
                "tooltip": tooltip,
                "fechas": fechas  # Guardar las primeras 5 fechas como muestra
            }
        })
        
    print(f"📊 Total nodos creados: {len(vistos_nodos)}")
    print(f"📊 Total relaciones agrupadas: {len(relaciones_agrupadas)}")
        
    return {
        "elements_json": json.dumps(elements),
        "col_imei": col_imei,
        "col_numero": col_num,
        "total_nodos": len(vistos_nodos),
        "total_relaciones": len(relaciones_agrupadas)
    }