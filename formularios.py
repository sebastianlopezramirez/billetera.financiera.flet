import flet as ft
# CORRECCIÓN AQUÍ: Importamos TODAS las funciones necesarias de crud
from crud import registrar_movimiento, obtener_categorias, registrar_prestamo, crear_categoria, obtener_historial_unificado

# --- FORMULARIO DE INGRESO ---
def abrir_formulario_ingreso(page, funcion_actualizar_saldo):
    campo_valor = ft.TextField(label="Valor", keyboard_type="number", prefix_text="$")
    campo_descripcion = ft.TextField(label="Descripción")

    datos_categorias = obtener_categorias()
    opciones_dropdown = [ft.dropdown.Option(cat[1]) for cat in datos_categorias]

    campo_categoria = ft.Dropdown(
        label="Categoría",
        options=opciones_dropdown,
        width=200
    )

    def guardar_click(e):
        if not campo_valor.value or not campo_categoria.value:
            campo_valor.error_text = "Requerido"
            page.update()
            return

        try:
            valor = float(campo_valor.value)
            exito, mensaje = registrar_movimiento(
                tipo="ingresos",
                fecha="2025-10-25",
                descripcion=campo_descripcion.value,
                nombre_categoria=campo_categoria.value,
                valor=valor
            )

            if exito:
                dlg_modal.open = False
                page.snack_bar = ft.SnackBar(ft.Text(f"¡Ingreso guardado! {mensaje}"), bgcolor="green")
                page.snack_bar.open = True
                funcion_actualizar_saldo()
                page.update()
            else:
                print(mensaje)

        except ValueError:
            campo_valor.error_text = "Solo números"
            page.update()

    dlg_modal = ft.AlertDialog(
        title=ft.Text("Nuevo Ingreso"),
        content=ft.Column([campo_valor, campo_descripcion, campo_categoria], height=200),
        actions=[
            ft.TextButton("Cancelar", on_click=lambda e: page.close(dlg_modal)),
            ft.ElevatedButton("Guardar", on_click=guardar_click, bgcolor="green", color="white")
        ],
    )
    page.open(dlg_modal)

# --- FORMULARIO DE GASTO ---
def abrir_formulario_gasto(page, funcion_actualizar_saldo):
    campo_valor = ft.TextField(label="Valor", keyboard_type="number", prefix_text="$")
    campo_descripcion = ft.TextField(label="Descripción")

    datos_categorias = obtener_categorias()
    opciones_dropdown = [ft.dropdown.Option(cat[1]) for cat in datos_categorias]

    campo_categoria = ft.Dropdown(
        label="Categoría del Gasto",
        options=opciones_dropdown,
        width=200
    )

    def guardar_click(e):
        if not campo_valor.value or not campo_categoria.value:
            campo_valor.error_text = "Requerido"
            page.update()
            return

        try:
            valor = float(campo_valor.value)
            exito, mensaje = registrar_movimiento(
                tipo="gastos",
                fecha="2025-10-25",
                descripcion=campo_descripcion.value,
                nombre_categoria=campo_categoria.value,
                valor=valor
            )

            if exito:
                dlg_modal.open = False
                page.snack_bar = ft.SnackBar(ft.Text(f"¡Gasto registrado! {mensaje}"), bgcolor="red")
                page.snack_bar.open = True
                funcion_actualizar_saldo()
                page.update()
            else:
                print(mensaje)

        except ValueError:
            campo_valor.error_text = "Solo números"
            page.update()

    dlg_modal = ft.AlertDialog(
        title=ft.Text("Nuevo Gasto"),
        content=ft.Column([campo_valor, campo_descripcion, campo_categoria], height=200),
        actions=[
            ft.TextButton("Cancelar", on_click=lambda e: page.close(dlg_modal)),
            ft.ElevatedButton("Guardar", on_click=guardar_click, bgcolor="red", color="white")
        ],
    )
    page.open(dlg_modal)

# --- FORMULARIO DE PRÉSTAMO ---
def abrir_formulario_prestamo(page, funcion_actualizar_saldo):
    campo_valor = ft.TextField(label="Valor del Préstamo", keyboard_type="number", prefix_text="$")
    campo_descripcion = ft.TextField(label="Descripción (Ej. Banco X)")
    campo_tasa = ft.TextField(label="Tasa %", keyboard_type="number", width=130)
    campo_cuotas = ft.TextField(label="Cuotas", keyboard_type="number", width=130)

    fila_extras = ft.Row([campo_tasa, campo_cuotas], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

    datos_categorias = obtener_categorias()
    opciones_dropdown = [ft.dropdown.Option(cat[1]) for cat in datos_categorias]
    campo_categoria = ft.Dropdown(label="Entidad / Categoría", options=opciones_dropdown, width=200)

    def guardar_click(e):
        if not campo_valor.value or not campo_tasa.value or not campo_cuotas.value:
            campo_valor.error_text = "Todos los campos son obligatorios"
            page.update()
            return

        try:
            valor = float(campo_valor.value)
            tasa = float(campo_tasa.value)
            cuotas = int(campo_cuotas.value)

            # Ahora sí encontrará esta función porque la importamos arriba
            exito, mensaje = registrar_prestamo(
                fecha="2025-10-25",
                descripcion=campo_descripcion.value,
                nombre_categoria=campo_categoria.value,
                valor=valor,
                tasa=tasa,
                cuotas=cuotas
            )

            if exito:
                dlg_modal.open = False
                # Texto negro para que se vea bien sobre fondo amarillo
                page.snack_bar = ft.SnackBar(
                    ft.Text(f"¡Préstamo creado! {mensaje}", color="black"),
                    bgcolor="yellow"
                )
                page.snack_bar.open = True
                funcion_actualizar_saldo()
                page.update()
            else:
                print(mensaje)

        except ValueError:
            campo_valor.error_text = "Verifica los números"
            page.update()

    dlg_modal = ft.AlertDialog(
        title=ft.Text("Nuevo Préstamo"),
        content=ft.Column([
            campo_valor,
            campo_descripcion,
            fila_extras,
            campo_categoria
        ], height=280),
        actions=[
            ft.TextButton("Cancelar", on_click=lambda e: page.close(dlg_modal)),
            ft.ElevatedButton("Guardar", on_click=guardar_click, bgcolor="yellow", color="black")
        ],
    )
    page.open(dlg_modal)

# --- GESTIÓN DE CATEGORÍAS ---
# --- GESTIÓN DE CATEGORÍAS ---
def abrir_gestion_categorias(page):
    campo_nombre = ft.TextField(label="Nueva Categoría")

    def guardar_click(e):
        if not campo_nombre.value:
            return

        exito, mensaje = crear_categoria(campo_nombre.value)

        if exito:
            page.snack_bar = ft.SnackBar(ft.Text(mensaje), bgcolor="green")
            page.snack_bar.open = True
            page.update()
            # Cambio aquí: cerrar el dialogo específico, no usar dlg.open = False
            page.close(dlg)
        else:
            campo_nombre.error_text = mensaje
            page.update()

    dlg = ft.AlertDialog(
        title=ft.Text("Agregar Categoría"),
        content=campo_nombre,
        actions=[
            ft.TextButton("Cancelar", on_click=lambda e: page.close(dlg)),
            ft.ElevatedButton("Guardar", on_click=guardar_click)
        ]
    )


    page.open(dlg)
# Importa esto al inicio: from crud import ..., obtener_historial_unificado

def abrir_historial(page):
    datos = obtener_historial_unificado()

    # Creamos las filas de la tabla visual
    filas = []
    for fila in datos:
        tipo, fecha, desc, valor = fila

        # Color del texto según el tipo
        if tipo == "Ingreso": color = "green"
        elif tipo == "Gasto": color = "red"
        else: color = "yellow"

        filas.append(ft.DataRow(cells=[
            ft.DataCell(ft.Text(tipo, color=color)),
            ft.DataCell(ft.Text(f"${valor:,.0f}")),
            ft.DataCell(ft.Text(desc)),
        ]))

    # Tabla completa
    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Tipo")),
            ft.DataColumn(ft.Text("Valor")),
            ft.DataColumn(ft.Text("Detalle")),
        ],
        rows=filas,
        border=ft.border.all(1, "grey"),
        column_spacing=20
    )

    dlg = ft.AlertDialog(
        title=ft.Text("Últimos 50 Movimientos"),
        content=ft.Column([tabla], height=400, scroll="auto"), # Scroll por si hay muchos
        actions=[ft.TextButton("Cerrar", on_click=lambda e: page.close(dlg))]
    )
    page.open(dlg)