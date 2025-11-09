from server.db_connection import obtener_conexion

def registrar_venta(id_usuario, total):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO ventas (id_usuario, fecha, total) VALUES (%s, NOW(), %s)",
        (id_usuario, total)
    )
    conexion.commit()
    venta_id = cursor.lastrowid
    conexion.close()
    return venta_id


def registrar_venta_con_detalle(id_usuario, items):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        total = sum(cantidad * precio for (_, cantidad, precio) in items)

        cursor.execute(
            "INSERT INTO ventas (id_usuario, fecha, total) VALUES (%s, NOW(), %s)",
            (id_usuario, total)
        )
        venta_id = cursor.lastrowid

        for id_producto, cantidad, precio in items:
            subtotal = round(cantidad * precio, 2)
            cursor.execute(
                "INSERT INTO detalle_venta (id_venta, id_producto, cantidad, subtotal) VALUES (%s, %s, %s, %s)",
                (venta_id, id_producto, cantidad, subtotal)
            )
            cursor.execute(
                "UPDATE productos SET stock = stock - %s WHERE id = %s",
                (cantidad, id_producto)
            )

        conexion.commit()
        return venta_id
    except Exception as e:
        conexion.rollback()
        raise e
    finally:
        conexion.close()


def obtener_venta_por_id(venta_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("""
        SELECT v.id, v.id_usuario, v.fecha, v.total, u.nombre
        FROM ventas v
        JOIN usuarios u ON v.id_usuario = u.id
        WHERE v.id = %s
    """, (venta_id,))
    venta = cursor.fetchone()
    conexion.close()
    return venta


def obtener_detalle_por_venta(venta_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("""
        SELECT dv.id_producto, p.nombre, dv.cantidad,
               CAST(dv.subtotal AS DECIMAL(10,2)),
               CAST(p.precio AS DECIMAL(10,2))
        FROM detalle_venta dv
        JOIN productos p ON dv.id_producto = p.id
        WHERE dv.id_venta = %s
    """, (venta_id,))
    detalles = cursor.fetchall()
    conexion.close()
    return detalles


def obtener_ventas():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("""
        SELECT v.id, v.fecha, v.total, u.nombre
        FROM ventas v
        JOIN usuarios u ON v.id_usuario = u.id
        ORDER BY v.id DESC
    """)
    ventas = cursor.fetchall()
    conexion.close()

    ventas_convertidas = []
    for v in ventas:
        ventas_convertidas.append((
            v[0],
            v[1],
            float(v[2]),
            v[3]
        ))
    return ventas_convertidas
