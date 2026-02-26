import json
from typing import Dict, Any, Optional, List

from html_renderer import generar_html_cytoscape
from data_processor import procesar_excel_a_cytoscape

def _apply_custom_icons_to_elements(
    elements_json: str, 
    iconos_por_nodo: Optional[Dict[str, str]]
) -> str:
    """Aplica estilos de íconos personalizados al JSON de elementos de Cytoscape."""
    if not iconos_por_nodo:
        return elements_json
        
    elements: List[Dict[str, Any]] = json.loads(elements_json)
    id_to_el = {el["data"]["id"]: el for el in elements if "data" in el and "id" in el["data"]}
    
    for node_id, icon_path in iconos_por_nodo.items():
        if node_id in id_to_el:
            el = id_to_el[node_id]
            el["style"] = el.get("style", {})
            el["style"]["background-image"] = icon_path
            el["style"]["background-fit"] = "cover"
            el["style"]["shape"] = "ellipse"
            
    return json.dumps(elements)


def generar_grafo_imei_cyto_plus_modular(
    ruta_excel: str,
    ruta_salida_html: str,
    icono_por_defecto_imei: str = "icons/imei.png",
    icono_por_defecto_numero: str = "icons/numero.png",
    iconos_por_nodo: Optional[Dict[str, str]] = None,
    modo_flexible: bool = False
):
    """
    Función orquestadora que llama a los módulos de datos y de renderizado.
    """
    print("="*60)
    print(f"🔍 EJECUTANDO GENERADOR MODULAR (Flexible={modo_flexible})")
    print("="*60)

    # 1. Procesar datos
    data_result = procesar_excel_a_cytoscape(ruta_excel, modo_flexible)
    
    if data_result is None:
        return

    elements_json = data_result["elements_json"]
    
    # Mostrar estadísticas del procesamiento
    print(f"\n📊 Estadísticas del procesamiento:")
    print(f"   - Nodos totales: {data_result.get('total_nodos', 0)}")
    print(f"   - Relaciones agrupadas: {data_result.get('total_relaciones', 0)}")
    
    # 2. Aplicar íconos personalizados
    elements_json_final = _apply_custom_icons_to_elements(elements_json, iconos_por_nodo)

    # 3. Generar HTML
    html_content = generar_html_cytoscape(
        elements_json=elements_json_final,
        icono_imei=icono_por_defecto_imei,
        icono_numero=icono_por_defecto_numero,
        iconos_por_nodo=iconos_por_nodo
    )

    # 4. Escribir archivo
    try:
        with open(ruta_salida_html, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"\n✅ Archivo HTML modular generado: {ruta_salida_html}")
        print("="*60)
        print("🎯 CARACTERÍSTICAS IMPLEMENTADAS:")
        print("   ✓ Relaciones agrupadas por par (IMEI-Número)")
        print("   ✓ Contador de vinculaciones en las aristas")
        print("   ✓ Ancho de arista proporcional al número de relaciones")
        print("   ✓ Tooltips con resumen de fechas")
        print("   ✓ Doble clic en arista para ver detalles")
        print("="*60)
    except Exception as e:
        print(f"❌ Error al escribir HTML: {e}")

if __name__ == "__main__":
    # Configura tus rutas aquí
    ruta_excel_entrada = r"C:\Users\percy\Desktop\PyVinculos\IMEI.xlsx"
    ruta_html_salida = r"C:\Users\percy\Desktop\PyVinculos\reporte_vinculaciones.html"

    iconos_personalizados = {}  # Agrega aquí íconos personalizados si lo deseas

    # Ejecutar generador
    generar_grafo_imei_cyto_plus_modular(
        ruta_excel=ruta_excel_entrada,
        ruta_salida_html=ruta_html_salida,
        icono_por_defecto_imei="icons/imei.png",
        icono_por_defecto_numero="icons/numero.png",
        iconos_por_nodo=iconos_personalizados,
        modo_flexible=False
    )