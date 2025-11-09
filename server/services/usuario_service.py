from server.db_connection import obtener_conexion

# ----------------------------------------------------------
# Verificar inicio de sesión
# ----------------------------------------------------------
def verificar_usuario(correo, contrasena):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre, rol FROM usuarios WHERE correo = %s AND contrasena = %s", (correo, contrasena))
    usuario = cursor.fetchone()
    conexion.close()
    return usuario

# ----------------------------------------------------------
# Obtener todos los usuarios
# ----------------------------------------------------------
def obtener_usuarios():
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre, correo, rol FROM usuarios")
    usuarios = cursor.fetchall()
    conexion.close()
    return usuarios

# ----------------------------------------------------------
# Agregar nuevo usuario
# ----------------------------------------------------------
def agregar_usuario(nombre, correo, contrasena, rol):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("INSERT INTO usuarios (nombre, correo, contrasena, rol) VALUES (%s, %s, %s, %s)",
                   (nombre, correo, contrasena, rol))
    conexion.commit()
    conexion.close()

# ----------------------------------------------------------
# Eliminar usuario
# ----------------------------------------------------------
def eliminar_usuario(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM usuarios WHERE id = %s", (id,))
    conexion.commit()
    conexion.close()

# ----------------------------------------------------------
# Obtener usuario por ID
# ----------------------------------------------------------
def obtener_usuario_por_id(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("SELECT id, nombre, correo, contrasena, rol FROM usuarios WHERE id = %s", (id,))
    usuario = cursor.fetchone()
    conexion.close()
    return usuario

# ----------------------------------------------------------
# Actualizar usuario
# ----------------------------------------------------------
def actualizar_usuario(id, nombre, correo, contrasena, rol):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute("UPDATE usuarios SET nombre=%s, correo=%s, contrasena=%s, rol=%s WHERE id=%s",
                   (nombre, correo, contrasena, rol, id))
    conexion.commit()
    conexion.close()
