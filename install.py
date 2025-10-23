# init_smartcoffee.py
import sqlite3

def init_db():
    conn = sqlite3.connect("smartcoffee.db")
    conn.execute("PRAGMA foreign_keys = ON")

    conn.executescript("""
    -- ===============================================
    -- TABLAS PRINCIPALES (Clientes, Productos, Pedidos)
    -- ===============================================

    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        puntos INTEGER DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        tipo TEXT NOT NULL,
        precio REAL NOT NULL
    );

    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id INTEGER NOT NULL,
        total REAL DEFAULT 0,
        fecha TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (cliente_id) REFERENCES clientes(id)
    );

    CREATE TABLE IF NOT EXISTS pedido_productos (
        pedido_id INTEGER,
        producto_id INTEGER,
        cantidad INTEGER DEFAULT 1,
        FOREIGN KEY (pedido_id) REFERENCES pedidos(id),
        FOREIGN KEY (producto_id) REFERENCES productos(id)
    );

    -- ===============================================
    -- TABLAS DE LOGÍSTICA (Ubicaciones y Rutas)
    -- ===============================================

    CREATE TABLE IF NOT EXISTS ubicaciones (
        id INTEGER PRIMARY KEY,
        nombre TEXT NOT NULL,
        tipo TEXT CHECK(tipo IN ('cafeteria', 'cliente')),
        lat REAL,
        lon REAL
    );

    CREATE TABLE IF NOT EXISTS rutas (
        origen INTEGER,
        destino INTEGER,
        distancia REAL NOT NULL,
        FOREIGN KEY (origen) REFERENCES ubicaciones(id),
        FOREIGN KEY (destino) REFERENCES ubicaciones(id)
    );
    """)

    # -----------------------------------------------
    # Datos base
    # -----------------------------------------------

    conn.executemany(
        "INSERT OR REPLACE INTO clientes (nombre, email, puntos) VALUES (?, ?, ?)",
        [
            ("Fulano", "fulano@correo.com", 10),
            ("Mengano", "mengano@correo.com", 20),
            ("Zutano", "zutano@correo.com", 5),
            ("Ana", "ana@correo.com", 30),
        ],
    )

    conn.executemany(
        "INSERT OR REPLACE INTO productos (nombre, tipo, precio) VALUES (?, ?, ?)",
        [
            ("Espresso", "bebida", 1.8),
            ("Capuccino", "bebida", 2.5),
            ("Latte", "bebida", 2.8),
            ("Croissant", "comida", 1.6),
            ("Tostada", "comida", 1.2),
        ],
    )

    # Crear pedidos
    conn.execute("INSERT OR REPLACE INTO pedidos (cliente_id, total) VALUES (1, 4.3)")
    conn.execute("INSERT OR REPLACE INTO pedidos (cliente_id, total) VALUES (2, 3.4)")

    conn.executemany(
        "INSERT  OR REPLACE INTO pedido_productos (pedido_id, producto_id, cantidad) VALUES (?, ?, ?)",
        [
            (1, 1, 1),  # Espresso
            (1, 4, 1),  # Croissant
            (2, 2, 1),  # Capuccino
            (2, 5, 1),  # Tostada
        ],
    )

    # -----------------------------------------------
    # Datos de ubicaciones y rutas (para grafos)
    # -----------------------------------------------

    conn.executemany(
        "INSERT OR REPLACE INTO ubicaciones (id, nombre, tipo, lat, lon) VALUES (?, ?, ?, ?, ?)",
        [
            (1, "SmartCoffee Central", "cafeteria", 0.0, 0.0),
            (2, "Cliente A", "cliente", 1.0, 1.5),
            (3, "Cliente B", "cliente", -1.0, 2.0),
            (4, "Cliente C", "cliente", 2.0, 2.0),
            (5, "Cliente D", "cliente", -3.5, 3.5),
            (6, "Cliente E", "cliente", -0.5, 0.5),
            (7, "Cliente F", "cliente", -1.0, 0.5),
            (8, "Cliente G", "cliente", 1.5, 3.5),
            (9, "Cliente H", "cliente", 3.5, 1.5),
            (10, "SmartCoffe Arapiles", "cafeteria", -1.5, 3.5),
        ],
    )

    conn.executemany(
        "INSERT OR REPLACE INTO rutas (origen, destino, distancia) VALUES (?, ?, ?)",
        [
            (1, 2, 2.0),
            (1, 3, 2.5),
            (1, 4, 3.0),
            (2, 3, 1.5),
            (2, 4, 2.2),
            (3, 5, 2.8),
            (3, 10, 0.5),
            (4, 5, 3.0),
            (5, 1, 4.0),
            (5, 6, 3.4),
            (6, 7, 4.5),
            (6, 8, 1.0),
            (6, 4, 2.5),
            (7, 3, 4.5),
            (7, 2, 3.0),
            (7, 5, 2.0),
            (7, 8, 2.5),
            (8, 2, 3.5),
            (8, 3, 0.5),
            (9, 5, 0.5),
            (9, 8, 4.5),
            (9, 8, 4.5),
            (10, 5, 4.5),
            (10, 3, 1.5),
            (10, 2, 4.5),
        ],
    )

    conn.commit()
    conn.close()
    print("✅ Base de datos 'smartcoffee.db' creada con éxito.")

if __name__ == "__main__":
    init_db()
