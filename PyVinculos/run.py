# run.py
import sys
import os
import traceback

# Agregar el directorio actual al path de Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from main_generator import generar_grafo_imei_cyto_plus_modular
except ImportError as e:
    print(f"❌ Error de importación: {e}")
    print("📌 Verifica que todos los archivos estén en la misma carpeta:")
    print("   - data_processor.py")
    print("   - html_renderer.py")
    print("   - main_generator.py")
    sys.exit(1)

if __name__ == "__main__":
    try:
        # Configura tus rutas aquí
        ruta_excel_entrada = r"C:\Users\percy\Desktop\PyVinculos\IMEI.xlsx"
        ruta_html_salida = r"C:\Users\percy\Desktop\PyVinculos\reporte_vinculaciones.html"

        # Verificar que el archivo Excel existe
        if not os.path.exists(ruta_excel_entrada):
            print(f"❌ No se encuentra el archivo: {ruta_excel_entrada}")
            sys.exit(1)

        # Crear carpeta icons si no existe
        icons_dir = os.path.join(os.path.dirname(ruta_html_salida), "icons")
        os.makedirs(icons_dir, exist_ok=True)

        iconos_personalizados = {}  # Agrega aquí íconos personalizados si lo deseas

        print("📁 Iniciando generación del grafo...")
        print(f"📂 Excel: {ruta_excel_entrada}")
        print(f"📄 HTML: {ruta_html_salida}")
        print("-" * 60)

        # Ejecutar generador
        generar_grafo_imei_cyto_plus_modular(
            ruta_excel=ruta_excel_entrada,
            ruta_salida_html=ruta_html_salida,
            icono_por_defecto_imei="icons/imei.png",
            icono_por_defecto_numero="icons/numero.png",
            iconos_por_nodo=iconos_personalizados,
            modo_flexible=False
        )
        
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        print("\n📋 Detalles del error:")
        traceback.print_exc()
        sys.exit(1)