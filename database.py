import sqlite3

def inicializar_base_datos():
    # Conectamos (o creamos) el archivo de base de datos
    conexion = sqlite3.connect("billetera.db")
    cursor = conexion.cursor()

    # Activamos las claves foráneas (para que las relaciones funcionen)
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Tabla CATEGORIAS
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categorias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL UNIQUE
    )
    """)

    # 2. Tabla INGRESOS
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ingresos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha DATE NOT NULL,
        descripcion TEXT,
        categoria_id INTEGER,
        valor DECIMAL(10, 2) NOT NULL,
        FOREIGN KEY (categoria_id) REFERENCES categorias (id)
    )
    """)

    # 3. Tabla GASTOS
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS gastos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha DATE NOT NULL,
        descripcion TEXT,
        categoria_id INTEGER,
        valor DECIMAL(10, 2) NOT NULL,
        FOREIGN KEY (categoria_id) REFERENCES categorias (id)
    )
    """)

    # 4. Tabla PRESTAMOS (Incluye tasa y cuotas)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prestamos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha DATE NOT NULL,
        descripcion TEXT,
        categoria_id INTEGER,
        valor DECIMAL(10, 2) NOT NULL,
        tasa_interes DECIMAL(5, 2),
        numero_cuotas INTEGER,
        FOREIGN KEY (categoria_id) REFERENCES categorias (id)
    )
    """)

    # --- DATOS INICIALES (SEMILLA) ---
    # Insertamos algunas categorías por defecto si no existen
    categorias_iniciales = [
        ("Casa",), ("Carro",), ("Mercado",),
        ("Bancos",), ("Disfrute",), ("Plataforma",)
    ]

    try:
        cursor.executemany("INSERT OR IGNORE INTO categorias (nombre) VALUES (?)", categorias_iniciales)
    except Exception as e:
        print(f"Error insertando categorías: {e}")

    # Guardamos cambios y cerramos
    conexion.commit()
    conexion.close()
    print("Base de datos inicializada correctamente.")

# Este bloque permite probar el archivo ejecutándolo directamente
if __name__ == "__main__":
    inicializar_base_datos()