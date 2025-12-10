import openpyxl
from openpyxl.styles import Font, PatternFill
from crud import obtener_datos_completos

# CORRECCIÓN: Añadimos el parámetro ruta_archivo=None
def generar_excel(ruta_archivo=None):
    print("Iniciando generación de Excel...")

    # 1. Obtener datos
    try:
        datos_ingresos, datos_gastos, datos_prestamos = obtener_datos_completos()
    except Exception as e:
        print(f"Error trayendo datos: {e}")
        raise e

    # 2. Crear Excel
    libro = openpyxl.Workbook()

    # Hoja Ingresos
    hoja1 = libro.active
    hoja1.title = "Ingresos"
    hoja1.append(["Fecha", "Descripción", "Categoría", "Valor"])
    for row in datos_ingresos: hoja1.append(row)

    # Hoja Gastos
    hoja2 = libro.create_sheet("Gastos")
    hoja2.append(["Fecha", "Descripción", "Categoría", "Valor"])
    for row in datos_gastos: hoja2.append(row)

    # Hoja Préstamos
    hoja3 = libro.create_sheet("Préstamos")
    hoja3.append(["Fecha", "Descripción", "Entidad", "Valor", "Tasa", "Cuotas"])
    for row in datos_prestamos: hoja3.append(row)

    # 3. Guardar
    # Si nos pasaron una ruta (desde el celular), guardamos ahí
    if ruta_archivo:
        libro.save(ruta_archivo)
        return ruta_archivo
    else:
        # Comportamiento por defecto (para pruebas en PC)
        nombre = "Reporte_Financiero.xlsx"
        libro.save(nombre)
        return nombre