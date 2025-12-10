import flet as ft
from database import inicializar_base_datos
from crud import calcular_saldo_total
from formularios import (
    abrir_formulario_ingreso,
    abrir_formulario_gasto,
    abrir_formulario_prestamo,
    abrir_gestion_categorias,
    abrir_historial
)
from reportes import generar_excel

def main(page: ft.Page):
    # --- 1. CONFIGURACIÓN INICIAL ---
    print("Iniciando base de datos...")
    inicializar_base_datos()

    page.title = "Billetera Financiera"
    page.theme_mode = ft.ThemeMode.DARK
    page.window_width = 390
    page.window_height = 844
    page.window_resizable = True
    page.padding = 20
    page.vertical_alignment = ft.MainAxisAlignment.START

    # --- 2. SISTEMA DE ARCHIVOS (EXCEL) ---
    def guardar_archivo_resultado(e: ft.FilePickerResultEvent):
        if e.path:
            try:
                archivo = generar_excel(ruta_archivo=e.path)
                page.snack_bar = ft.SnackBar(ft.Text(f"Guardado en: {archivo}"), bgcolor="green")
                page.snack_bar.open = True
                page.update()
            except Exception as ex:
                page.snack_bar = ft.SnackBar(ft.Text(f"Error: {ex}"), bgcolor="red")
                page.snack_bar.open = True
                page.update()

    selector_archivo = ft.FilePicker(on_result=guardar_archivo_resultado)
    page.overlay.append(selector_archivo)

    # --- 3. COMPONENTES VISUALES ---

    # Texto del saldo (Centro de la dona)
    # Aumenté un poco el tamaño de letra (30) ya que ahora habrá más espacio
    txt_saldo_valor = ft.Text("$ 0.00", size=30, weight="bold", color="black")

    # Gráfica de Pastel
    # CAMBIOS DE TAMAÑO AQUÍ:
    grafica_pastel = ft.PieChart(
        sections=[],
        sections_space=0,
        center_space_radius=110, # Antes 70. Hacemos el hueco más grande para el texto.
        width=320,               # Antes 250. Gráfica más ancha.
        height=320               # Antes 250. Gráfica más alta.
    )

    # --- 4. LÓGICA DE ACTUALIZACIÓN ---
    def actualizar_datos():
        saldo, total_ingresos, total_gastos, total_prestamos = calcular_saldo_total()

        txt_saldo_valor.value = f"$ {saldo:,.2f}"
        if saldo >= 0:
            txt_saldo_valor.color = "green"
        else:
            txt_saldo_valor.color = "red"

        if total_ingresos == 0 and total_gastos == 0 and total_prestamos == 0:
            grafica_pastel.sections = [
                ft.PieChartSection(100, color=ft.colors.BLUE_GREY_700, radius=20, title="")
            ]
        else:
            grafica_pastel.sections = [
                ft.PieChartSection(
                    total_ingresos,
                    color="green",
                    radius=30, # Un poco más gruesa la línea
                    title="Ing",
                    title_style=ft.TextStyle(size=12, color="black", weight="bold")
                ),
                ft.PieChartSection(
                    total_gastos,
                    color="red",
                    radius=30,
                    title="Gas",
                    title_style=ft.TextStyle(size=12, color="black", weight="bold")
                ),
                ft.PieChartSection(
                    total_prestamos,
                    color="yellow",
                    radius=30,
                    title="Pre",
                    title_style=ft.TextStyle(size=12, color="black", weight="bold")
                )
            ]

        grafica_pastel.update()
        txt_saldo_valor.update()
        page.update()

    # --- 5. INTERFAZ GRÁFICA (LAYOUT) ---

    # Botones Superiores
    def click_informes(e):
        selector_archivo.save_file(
            dialog_title="Guardar Reporte Excel",
            file_name="Reporte_Financiero.xlsx",
            allowed_extensions=["xlsx"]
        )

    btn_categorias = ft.ElevatedButton("Categorías", color="black", bgcolor="white", width=110,
                                       on_click=lambda e: abrir_gestion_categorias(page))

    btn_historial = ft.ElevatedButton("Historial", color="white", bgcolor="blue", width=110,
                                      on_click=lambda e: abrir_historial(page))

    btn_informes = ft.IconButton(ft.Icons.SAVE_ALT, tooltip="Descargar Excel", on_click=click_informes)

    fila_superior = ft.Row(
        controls=[btn_categorias, btn_historial, btn_informes],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )

    # Contenedor Central (Stack)
    contenedor_grafica = ft.Container(
        content=ft.Stack(
            controls=[
                grafica_pastel,
                ft.Column(
                    [
                        ft.Text("SALDO", size=14, weight="bold", color="grey"),
                        txt_saldo_valor
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                )
            ],
            alignment=ft.alignment.center,
            width=320, # Ajustado al nuevo tamaño de la gráfica
            height=320
        ),
        alignment=ft.alignment.center,
        padding=ft.padding.only(top=10, bottom=10)
    )

    # Botones Inferiores
    btn_ingreso = ft.IconButton(ft.Icons.ADD_CIRCLE, icon_color="green", icon_size=55, # Botones un poco más grandes
                                on_click=lambda e: abrir_formulario_ingreso(page, actualizar_datos))

    btn_gasto = ft.IconButton(ft.Icons.REMOVE_CIRCLE, icon_color="red", icon_size=55,
                              on_click=lambda e: abrir_formulario_gasto(page, actualizar_datos))

    btn_prestamo = ft.IconButton(ft.Icons.MONETIZATION_ON, icon_color="yellow", icon_size=55,
                                 on_click=lambda e: abrir_formulario_prestamo(page, actualizar_datos))

    fila_inferior = ft.Row(
        [
            ft.Column([btn_ingreso, ft.Text("Ingreso")], horizontal_alignment="center"),
            ft.Column([btn_gasto, ft.Text("Gasto")], horizontal_alignment="center"),
            ft.Column([btn_prestamo, ft.Text("Préstamo")], horizontal_alignment="center"),
        ],
        alignment=ft.MainAxisAlignment.SPACE_AROUND
    )

    # --- ARMADO DE LA PÁGINA ---
    page.add(
        # ESTE ES EL ESPACIO EXTRA PARA BAJAR LOS BOTONES (SafeArea manual)
        ft.Container(height=40),

        fila_superior,
        ft.Divider(height=20, color="transparent"),
        contenedor_grafica,
        ft.Container(expand=True),
        fila_inferior,
        ft.Container(height=20)
    )

    actualizar_datos()

if __name__ == "__main__":
    # Recuerda usar host="0.0.0.0" solo si vas a probar desde el celular via WiFi
    ft.app(target=main) # Si da error en local, usa solo ft.app(target=main)