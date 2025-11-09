from server.db_connection import obtener_conexion

# ----------------------------------------------------------
# Obtener todos los productos
# ----------------------------------------------------------
def obtener_productos():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre, descripcion, precio, stock, imagen FROM productos")
    productos = cursor.fetchall()
    conexion.close()
    return productos  # ✅ corregido (antes decía 'productoas')


# ----------------------------------------------------------
# Agregar producto (con imagen)
# ----------------------------------------------------------
def agregar_producto(nombre, descripcion, precio, stock, imagen):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO productos (nombre, descripcion, precio, stock, imagen) VALUES (%s, %s, %s, %s, %s)",
        (nombre, descripcion, precio, stock, imagen)
    )
    conexion.commit()
    conexion.close()


# ----------------------------------------------------------
# Eliminar producto por ID
# ----------------------------------------------------------
def eliminar_producto(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM productos WHERE id = %s", (id,))
    conexion.commit()
    conexion.close()


# ----------------------------------------------------------
# Obtener un producto específico por su ID
# ----------------------------------------------------------
def obtener_producto_por_id(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre, descripcion, precio, stock, imagen FROM productos WHERE id = %s", (id,))
    producto = cursor.fetchone()
    conexion.close()
    return producto


# ----------------------------------------------------------
# Actualizar producto (con o sin imagen nueva)
# ----------------------------------------------------------
def actualizar_producto(id, nombre, descripcion, precio, stock, imagen=None):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    if imagen:
        cursor.execute(
            "UPDATE productos SET nombre=%s, descripcion=%s, precio=%s, stock=%s, imagen=%s WHERE id=%s",
            (nombre, descripcion, precio, stock, imagen, id)
        )
    else:
        cursor.execute(
            "UPDATE productos SET nombre=%s, descripcion=%s, precio=%s, stock=%s WHERE id=%s",
            (nombre, descripcion, precio, stock, id)
        )

    conexion.commit()
    conexion.close()
