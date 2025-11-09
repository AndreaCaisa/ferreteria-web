from flask import Flask, render_template, request, redirect, url_for, session, flash
from server.db_connection import obtener_conexion
from server.services.usuario_service import (
    verificar_usuario, obtener_usuarios, agregar_usuario, eliminar_usuario,
    obtener_usuario_por_id, actualizar_usuario
)
from server.services.producto_service import (
    obtener_productos, agregar_producto, eliminar_producto,
    obtener_producto_por_id, actualizar_producto
)
from server.services.venta_service import registrar_venta, obtener_ventas
import os

# ---------------------------------------------------
# CONFIGURACIÓN INICIAL
# ---------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, 'templates')
STATIC_DIR = os.path.join(BASE_DIR, '..', 'client', 'static')

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
app.secret_key = 'clave_secreta_segura'

# ---------------------------------------------------
# RUTAS PRINCIPALES
# ---------------------------------------------------
@app.route('/')
def inicio():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    correo = request.form['correo']
    contrasena = request.form['contrasena']

    usuario = verificar_usuario(correo, contrasena)

    if usuario:
        session['id_usuario'] = usuario[0]
        session['usuario'] = usuario[1]
        session['rol'] = usuario[2]

        if usuario[2] == 'admin':
            return redirect(url_for('admin'))
        else:
            return redirect(url_for('cliente'))
    else:
        flash("Correo o contraseña incorrectos.", "error")
        return redirect(url_for('inicio'))

# ---------------------------------------------------
# REGISTRO DE USUARIOS (CLIENTE)
# ---------------------------------------------------
@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        contrasena = request.form['contrasena']
        rol = 'cliente'

        conexion = obtener_conexion()
        with conexion.cursor() as cursor:
            # Verificar si el correo ya existe
            cursor.execute("SELECT * FROM usuarios WHERE correo = %s", (correo,))
            existente = cursor.fetchone()

            if existente:
                flash("⚠️ Ya existe un usuario con ese correo.", "error")
                conexion.close()
                return redirect(url_for('registro'))

            cursor.execute(
                "INSERT INTO usuarios (nombre, correo, contrasena, rol) VALUES (%s, %s, %s, %s)",
                (nombre, correo, contrasena, rol)
            )
            conexion.commit()
        conexion.close()

        flash("✅ Registro exitoso. Ahora puedes iniciar sesión.", "success")
        return redirect(url_for('inicio'))

    return render_template('registro.html')

# ---------------------------------------------------
# RECUPERAR CONTRASEÑA
# ---------------------------------------------------
@app.route('/recuperar', methods=['GET', 'POST'])
def recuperar_contrasena():
    if request.method == 'POST':
        correo = request.form['correo']

        conexion = obtener_conexion()
        with conexion.cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM usuarios WHERE correo = %s", (correo,))
            usuario = cursor.fetchone()

        if usuario:
            mensaje = f"""
            Hola {usuario['nombre']},
            Tu usuario es: {usuario['correo']}
            Tu contraseña es: {usuario['contrasena']}
            """
            print("📧 Correo enviado a:", correo)
            print(mensaje)
            flash("📧 Se enviaron tus datos al correo (simulado).", "success")
        else:
            flash("❌ No existe una cuenta con ese correo.", "error")

        conexion.close()
        return redirect(url_for('recuperar_contrasena'))

    return render_template('recuperar.html')

# ---------------------------------------------------
# PANEL ADMINISTRADOR
# ---------------------------------------------------
@app.route('/admin')
def admin():
    if 'rol' in session and session['rol'] == 'admin':
        return render_template('admin.html', nombre=session['usuario'])
    return redirect(url_for('inicio'))

# ---------------------------------------------------
# PANEL CLIENTE
# ---------------------------------------------------
@app.route('/cliente')
def cliente():
    if 'rol' in session and session['rol'] == 'cliente':
        productos = obtener_productos()
        return render_template('cliente.html', nombre=session['usuario'], productos=productos)
    return redirect(url_for('inicio'))

# ---------------------------------------------------
# CRUD DE PRODUCTOS (ADMIN)
# ---------------------------------------------------
@app.route('/admin/productos')
def lista_productos():
    if 'rol' in session and session['rol'] == 'admin':
        productos = obtener_productos()
        return render_template('productos.html', productos=productos, nombre=session['usuario'])
    return redirect(url_for('inicio'))

@app.route('/admin/productos/agregar', methods=['POST'])
def agregar():
    nombre = request.form['nombre']
    descripcion = request.form['descripcion']
    precio = request.form['precio']
    stock = request.form['stock']
    imagen_file = request.files['imagen']

    if imagen_file and imagen_file.filename != '':
        imagen_nombre = imagen_file.filename
        ruta_imagen = os.path.join(app.static_folder, 'images', imagen_nombre)
        imagen_file.save(ruta_imagen)
    else:
        imagen_nombre = None

    agregar_producto(nombre, descripcion, precio, stock, imagen_nombre)
    flash("✅ Producto agregado correctamente.")
    return redirect(url_for('lista_productos'))

@app.route('/admin/productos/eliminar/<int:id>')
def eliminar(id):
    eliminar_producto(id)
    flash("🗑️ Producto eliminado correctamente.")
    return redirect(url_for('lista_productos'))

@app.route('/admin/productos/editar/<int:id>')
def editar_producto(id):
    if 'rol' in session and session['rol'] == 'admin':
        producto = obtener_producto_por_id(id)
        return render_template('editar_producto.html', producto=producto, nombre=session['usuario'])
    return redirect(url_for('inicio'))

@app.route('/admin/productos/actualizar/<int:id>', methods=['POST'])
def actualizar_producto_ruta(id):
    nombre = request.form['nombre']
    descripcion = request.form['descripcion']
    precio = request.form['precio']
    stock = request.form['stock']
    imagen = request.form['imagen']
    actualizar_producto(id, nombre, descripcion, precio, stock, imagen)
    flash("✏️ Producto actualizado correctamente.")
    return redirect(url_for('lista_productos'))

# ---------------------------------------------------
# COMPRAS (CLIENTE)
# ---------------------------------------------------
@app.route('/cliente/comprar/<int:id>', methods=['POST'])
def comprar_producto(id):
    if 'rol' in session and session['rol'] == 'cliente':
        cantidad = int(request.form['cantidad'])
        precio = float(request.form['precio'])
        total = precio * cantidad
        id_usuario = session.get('id_usuario')
        registrar_venta(id_usuario, total)
        return "<h3>✅ Compra registrada con éxito</h3><a href='/cliente'>Volver</a>"
    return redirect(url_for('inicio'))

@app.route('/cliente/producto/<int:id>')
def detalle_producto(id):
    if 'rol' in session and session['rol'] == 'cliente':
        producto = obtener_producto_por_id(id)
        if producto:
            return render_template('detalle_producto.html', producto=producto, nombre=session['usuario'])
        else:
            return "<h3>Producto no encontrado</h3><a href='/cliente'>Volver</a>"
    return redirect(url_for('inicio'))
from server.services.venta_service import registrar_venta_con_detalle, obtener_venta_por_id, obtener_detalle_por_venta
from decimal import Decimal

@app.route('/cliente/confirmar_compra', methods=['POST'])
def confirmar_compra():
    if 'rol' not in session or session['rol'] != 'cliente':
        return redirect(url_for('inicio'))

    id_usuario = session.get('id_usuario')

    # Recolectar cantidades del formulario
    items = []  # (id_producto, cantidad, precio_unitario)
    total_calculado = Decimal('0.00')

    # iterar todas las keys del form que empiezan con 'cantidad_'
    for key, value in request.form.items():
        if key.startswith('cantidad_'):
            try:
                id_producto = int(key.split('_')[1])
                cantidad = int(value) if value and int(value) > 0 else 0
            except:
                continue
            if cantidad <= 0:
                continue

            # obtener precio y stock actual del producto
            conexion = obtener_conexion()
            with conexion.cursor() as cursor:
                cursor.execute("SELECT precio, stock FROM productos WHERE id = %s", (id_producto,))
                fila = cursor.fetchone()
            conexion.close()

            if not fila:
                flash(f"Producto con id {id_producto} no encontrado.", "error")
                return redirect(url_for('cliente'))

            precio_unitario = float(fila[0])
            stock = int(fila[1])

            if cantidad > stock:
                flash(f"No hay stock suficiente del producto id {id_producto}. Stock disponible: {stock}", "error")
                return redirect(url_for('cliente'))

            items.append((id_producto, cantidad, precio_unitario))
            total_calculado += Decimal(str(cantidad * precio_unitario))

    if not items:
        flash("No seleccionaste ningún producto.", "error")
        return redirect(url_for('cliente'))

    try:
        venta_id = registrar_venta_con_detalle(id_usuario, items)
    except Exception as e:
        flash("Ocurrió un error al procesar la compra: " + str(e), "error")
        return redirect(url_for('cliente'))

    flash("✅ Compra registrada correctamente.")
    return redirect(url_for('factura', id=venta_id))

@app.route('/cliente/factura/<int:id>')
def factura(id):
    if 'rol' not in session or session['rol'] != 'cliente':
        return redirect(url_for('inicio'))

    venta = obtener_venta_por_id(id)
    detalles = obtener_detalle_por_venta(id)

    if not venta:
        return "<h3>Factura no encontrada</h3><a href='/cliente'>Volver</a>"

    return render_template('factura.html', venta=venta, detalles=detalles)

# ---------------------------------------------------
# VER VENTAS (ADMIN)
# ---------------------------------------------------
@app.route('/admin/ventas')
def lista_ventas():
    if 'rol' in session and session['rol'] == 'admin':
        ventas = obtener_ventas()
        return render_template('ventas.html', ventas=ventas, nombre=session['usuario'])
    return redirect(url_for('inicio'))

# ---------------------------------------------------
# CRUD DE USUARIOS (ADMIN)
# ---------------------------------------------------
@app.route('/admin/usuarios', methods=['GET', 'POST'])
def admin_usuarios():
    if 'rol' not in session or session['rol'] != 'admin':
        return redirect(url_for('inicio'))

    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        contrasena = request.form['contrasena']
        rol = request.form['rol']
        agregar_usuario(nombre, correo, contrasena, rol)
        flash("✅ Usuario agregado correctamente.")
        return redirect(url_for('admin_usuarios'))

    usuarios = obtener_usuarios()
    return render_template('admin_usuarios.html', usuarios=usuarios, nombre=session['usuario'])

@app.route('/admin/usuarios/editar/<int:id>', methods=['GET', 'POST'])
def editar_usuario(id):
    if 'rol' not in session or session['rol'] != 'admin':
        return redirect(url_for('inicio'))

    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        contrasena = request.form['contrasena']
        rol = request.form['rol']
        actualizar_usuario(id, nombre, correo, contrasena, rol)
        flash("✏️ Usuario actualizado correctamente.")
        return redirect(url_for('admin_usuarios'))

    usuario = obtener_usuario_por_id(id)
    return render_template('editar_usuario.html', usuario=usuario, nombre=session['usuario'])

@app.route('/admin/usuarios/eliminar/<int:id>')
def eliminar_usuario_route(id):
    if 'rol' not in session or session['rol'] != 'admin':
        return redirect(url_for('inicio'))

    eliminar_usuario(id)
    flash("🗑️ Usuario eliminado correctamente.")
    return redirect(url_for('admin_usuarios'))

# ---------------------------------------------------
# CIERRE DE SESIÓN
# ---------------------------------------------------
@app.route('/logout')
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "info")
    return redirect(url_for('inicio'))

# ---------------------------------------------------
# EJECUCIÓN
# ---------------------------------------------------
if __name__ == '__main__':
    app.run(debug=True)
