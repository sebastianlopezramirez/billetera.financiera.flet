import sqlite3

def conectar():
    return sqlite3.connect("billetera.db")

# --- CATEGORÍAS ---
def obtener_categorias():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre FROM categorias")
    resultados = cursor.fetchall()
    conn.close()
    return resultados

def obtener_id_categoria(nombre_categoria):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM categorias WHERE nombre = ?", (nombre_categoria,))
    resultado = cursor.fetchone()
    conn.close()
    return resultado[0] if resultado else None

def crear_categoria(nombre):
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO categorias (nombre) VALUES (?)", (nombre,))
        conn.commit()
        return True, "Categoría creada"
    except sqlite3.IntegrityError:
        return False, "Esa categoría ya existe"
    except Exception as e:
        return False, f"Error: {e}"
    finally:
        conn.close()

# --- MOVIMIENTOS ---
def registrar_movimiento(tipo, fecha, descripcion, nombre_categoria, valor):
    conn = conectar()
    cursor = conn.cursor()
    cat_id = obtener_id_categoria(nombre_categoria)
    if cat_id is None: return False, "Categoría no válida"

    try:
        query = f"INSERT INTO {tipo} (fecha, descripcion, categoria_id, valor) VALUES (?, ?, ?, ?)"
        cursor.execute(query, (fecha, descripcion, cat_id, valor))
        conn.commit()
        return True, "Registro exitoso"
    except Exception as e:
        return False, f"Error: {e}"
    finally:
        conn.close()

# --- PRÉSTAMOS ---
def registrar_prestamo(fecha, descripcion, nombre_categoria, valor, tasa, cuotas):
    conn = conectar()
    cursor = conn.cursor()
    cat_id = obtener_id_categoria(nombre_categoria)
    if cat_id is None: return False, "Categoría no válida"

    try:
        cursor.execute("""
            INSERT INTO prestamos (fecha, descripcion, categoria_id, valor, tasa_interes, numero_cuotas)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (fecha, descripcion, cat_id, valor, tasa, cuotas))
        conn.commit()
        return True, "Préstamo registrado"
    except Exception as e:
        return False, f"Error: {e}"
    finally:
        conn.close()

#calcular el saldo de prestamos

def calcular_saldo_total():
    conn = conectar()
    cursor = conn.cursor()

    # 1. Sumar Ingresos
    cursor.execute("SELECT SUM(valor) FROM ingresos")
    total_ingresos = cursor.fetchone()[0] or 0.0

    # 2. Sumar Gastos
    cursor.execute("SELECT SUM(valor) FROM gastos")
    total_gastos = cursor.fetchone()[0] or 0.0

    # 3. Sumar Préstamos
    cursor.execute("SELECT SUM(valor) FROM prestamos")
    total_prestamos = cursor.fetchone()[0] or 0.0

    conn.close()

    # Lógica: Saldo = (Ingresos + Préstamos) - Gastos
    saldo = (total_ingresos + total_prestamos) - total_gastos


    return saldo, total_ingresos, total_gastos, total_prestamos
    # Lógica de Negocio: El dinero disponible es (Lo que gano + Lo que me prestan) - Lo que gasto
    saldo = (total_ingresos + total_prestamos) - total_gastos

    return saldo, total_ingresos, total_gastos

def obtener_datos_completos():
    conn = conectar()
    cursor = conn.cursor()

    # 1. Ingresos
    cursor.execute("""
        SELECT i.fecha, i.descripcion, c.nombre, i.valor
        FROM ingresos i
        JOIN categorias c ON i.categoria_id = c.id
    """)
    lista_ingresos = cursor.fetchall()

    # 2. Gastos
    cursor.execute("""
        SELECT g.fecha, g.descripcion, c.nombre, g.valor
        FROM gastos g
        JOIN categorias c ON g.categoria_id = c.id
    """)
    lista_gastos = cursor.fetchall()

    # 3. Préstamos
    cursor.execute("""
        SELECT p.fecha, p.descripcion, c.nombre, p.valor, p.tasa_interes, p.numero_cuotas
        FROM prestamos p
        JOIN categorias c ON p.categoria_id = c.id
    """)
    lista_prestamos = cursor.fetchall()

    conn.close()
    return lista_ingresos, lista_gastos, lista_prestamos

# -obteenr el historial completo en el mismo celular
def obtener_historial_unificado():
    conn = conectar()
    cursor = conn.cursor()
    # Usamos UNION ALL para pegar las 3 tablas en una sola consulta
    cursor.execute("""
        SELECT 'Ingreso' as tipo, fecha, descripcion, valor FROM ingresos
        UNION ALL
        SELECT 'Gasto' as tipo, fecha, descripcion, valor FROM gastos
        UNION ALL
        SELECT 'Préstamo' as tipo, fecha, descripcion, valor FROM prestamos
        ORDER BY fecha DESC
        LIMIT 50
    """)
    datos = cursor.fetchall()
    conn.close()
    return datos