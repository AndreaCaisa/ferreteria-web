import MySQLdb

def obtener_conexion():
    conexion = MySQLdb.connect(
        host='localhost',
        user='root',         # usuario por defecto en XAMPP
        passwd='',           # normalmente sin contraseña
        db='ferreteria.2_db'   # nombre de la base de datos
    )
    return conexion
