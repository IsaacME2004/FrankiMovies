from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash
from config_server import Config

app = Flask(__name__)
app.config.from_object(Config)
mysql = MySQL(app)
columnas_pelicula = "id, titulo, genero, precio_renta, precio_compra, cantidad, poster, trailer, sinopsis, duracion, anio"

# consultar y consultar_uno evitan repetir el cursor en cada SELECT:
# antes cada consulta necesitaba cursor, execute, fetchall o fetchone
# y close; ahora es una sola línea. consultar trae varias filas y
# consultar_uno trae una sola fila. Solo sirven para SELECT, los


def consultar(sql, valores=None):
    cur = mysql.connection.cursor()
    cur.execute(sql, valores)
    filas = cur.fetchall()
    cur.close()
    return filas



def consultar_uno(sql, valores=None):
    cur = mysql.connection.cursor()
    cur.execute(sql, valores)
    fila = cur.fetchone()
    cur.close()
    return fila


def pelicula_desde_fila(fila):
    return {
        "id": fila[0],
        "titulo": fila[1],
        "genero": fila[2],
        "precio_renta": fila[3],
        "precio_compra": fila[4],
        "cantidad": fila[5],
        "poster": fila[6],
        "trailer": fila[7],
        "sinopsis": fila[8],
        "duracion": fila[9],
        "anio": fila[10],
    }


def todas_las_peliculas():
    filas = consultar("SELECT " + columnas_pelicula + " FROM peliculas ORDER BY titulo")
    peliculas = []
    for fila in filas:
        peliculas.append(pelicula_desde_fila(fila))
    return peliculas


def pelicula_por_id(id):
    fila = consultar_uno(
        "SELECT " + columnas_pelicula + " FROM peliculas WHERE id = %s", (id,)
    )
    if fila is None:
        return None
    return pelicula_desde_fila(fila)


def detalles_carrito():
    carrito = session.get("carrito", [])
    detalles = []
    total = 0
    if len(carrito) == 0:
        return detalles, total
    ids = []
    for item in carrito:
        ids.append(item["id"])
    marcadores = ",".join(["%s"] * len(ids))
    sql = (
        "SELECT "
        + columnas_pelicula
        + " FROM peliculas WHERE id in ("
        + marcadores
        + ")"
    )
    filas = consultar(sql, tuple(ids))
    peliculas = {}
    for fila in filas:
        pelicula = pelicula_desde_fila(fila)
        peliculas[pelicula["id"]] = pelicula
    for item in carrito:
        pelicula = peliculas.get(item["id"])
        if pelicula is None:
            continue
        if item["tipo"] == "compra":
            precio = pelicula["precio_compra"]
        else:
            precio = pelicula["precio_renta"]
        total = total + precio
        detalles.append({"pelicula": pelicula, "tipo": item["tipo"], "precio": precio})
    return detalles, total

@app.route("/")
def inicio():
    peliculas = todas_las_peliculas()
    # destacadas: las 3 primeras películas que ya tienen póster
    destacadas = []
    for p in peliculas:
        if p["poster"]:
            destacadas.append(p)
        if len(destacadas) == 3:
            break
    if not destacadas and peliculas:
        destacadas = [peliculas[0]]
    return render_template("inicio.html", peliculas=peliculas, destacadas=destacadas)

@app.route("/catalogo")
def catalogo():
    q = request.args.get("q", "").lower()
    genero = request.args.get("genero", "")
    sql = "SELECT " + columnas_pelicula + " FROM peliculas"
    condiciones = []
    valores = []
    if q:
        condiciones.append("titulo LIKE %s")
        valores.append("%" + q + "%")
    if genero:
        condiciones.append("genero = %s")
        valores.append(genero)
    if condiciones:
        sql = sql + " WHERE " + " AND ".join(condiciones)
    sql = sql + " ORDER BY titulo"
    filas = consultar(sql, valores)
    resultado = []
    for fila in filas:
        resultado.append(pelicula_desde_fila(fila))
    return render_template("catalogo.html", peliculas=resultado, q=q)


@app.route("/pelicula/<int:id>")
def detalle(id):
    pelicula = pelicula_por_id(id)
    if pelicula is None:
        return "Película no encontrada", 404
    return render_template("detalle.html", pelicula=pelicula)


@app.route("/registro", methods=["GET", "POST"])
def registro():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellidos = request.form.get("apellidos", "").strip()
        correo = request.form.get("correo", "").strip()
        password = request.form.get("password", "")
        confirmar = request.form.get("confirmar", "")
        terminos = request.form.get("terminos")
        if (
            nombre == ""
            or apellidos == ""
            or correo == ""
            or password == ""
            or confirmar == ""
        ):
            flash("Faltan datos, llena todos los campos.", "error")
            return render_template("registro.html")
        if "@" not in correo:
            flash("El correo no es válido.", "error")
            return render_template("registro.html")
        if len(password) < 8:
            flash("La contraseña debe tener al menos 8 caracteres.", "error")
            return render_template("registro.html")
        if password != confirmar:
            flash("Las contraseñas no coinciden.", "error")
            return render_template("registro.html")
        if terminos is None:
            flash("Tienes que aceptar los términos y condiciones.", "error")
            return render_template("registro.html")
        existe = consultar_uno("SELECT id FROM usuarios WHERE correo = %s", (correo,))
        if existe is not None:
            flash("Ese correo ya está registrado.", "error")
            return render_template("registro.html")
        password_hash = generate_password_hash(password)
        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO usuarios (nombre, apellidos, correo, password, nivel) VALUES (%s, %s, %s, %s, 'usuario')",
            (nombre, apellidos, correo, password_hash),
        )
        mysql.connection.commit()
        cur.close()
        flash("Cuenta creada, ahora inicia sesión.", "exito")
        return redirect(url_for("login"))
    return render_template("registro.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        correo = request.form.get("correo", "").strip()
        password = request.form.get("password", "")
        if correo == "" or password == "":
            flash("Escribe tu correo y tu contraseña.", "error")
            return render_template("login.html")
        fila = consultar_uno(
            "SELECT id, nombre, correo, password, nivel FROM usuarios WHERE correo = %s",
            (correo,),
        )
        if fila is None or not check_password_hash(fila[3], password):
            flash("Correo o contraseña incorrectos.", "error")
            return render_template("login.html")
        session["usuario_id"] = fila[0]
        session["nombre"] = fila[1]
        session["correo"] = fila[2]
        session["nivel"] = fila[4]
        flash("Bienvenido.", "exito")
        return redirect(url_for("perfil"))
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("inicio"))


@app.route("/perfil")
def perfil():
    if "usuario_id" not in session:
        flash("Primero inicia sesión.", "error")
        return redirect(url_for("login"))
    fila = consultar_uno(
        "SELECT Nombre, apellidos, correo, nivel, fecha_registro FROM usuarios WHERE id = %s",
        (session["usuario_id"],),
    )
    if fila is None:
        session.clear()
        return redirect(url_for("login"))
    usuario = {
        "nombre": fila[0],
        "apellidos": fila[1],
        "correo": fila[2],
        "nivel": fila[3],
        "fecha_registro": fila[4],
    }
    compras = consultar(
        "SELECT p.titulo, r.tipo, r.fecha, r.estado FROM rentas AS r JOIN peliculas AS p ON r.pelicula_id = p.id WHERE r.usuario_id = %s ORDER BY r.fecha DESC",
        (session["usuario_id"],),
    )
    return render_template("perfil.html", usuario=usuario, compras=compras)


@app.route("/carrito")
def carrito():
    if "usuario_id" not in session:
        flash("Primero inicia sesión para ver tu carrito.", "error")
        return redirect(url_for("login"))
    detalles, total = detalles_carrito()
    return render_template("carrito.html", detalles=detalles, total=total)


@app.route("/carrito/agregar/<int:id>/<tipo>")
def agregar_carrito(id, tipo):
    if "usuario_id" not in session:
        flash("Primero inicia sesión.", "error")
        return redirect(url_for("login"))
    if tipo != "renta" and tipo != "compra":
        return redirect(url_for("catalogo"))
    pelicula = pelicula_por_id(id)
    if pelicula is None:
        return "Película no encontrada", 404
    if pelicula["cantidad"] <= 0:
        flash("No hay copias disponibles de esa película.", "error")
        return redirect(url_for("catalogo"))
    carrito = session.get("carrito", [])
    nuevo = {"id": id, "tipo": tipo}
    if nuevo not in carrito:
        carrito.append(nuevo)
        session["carrito"] = carrito
        flash("Película agregada al carrito.", "exito")
    else:
        flash("Esa película ya está en tu carrito.", "error")
    return redirect(url_for("carrito"))


@app.route("/carrito/quitar/<int:id>/<tipo>")
def quitar_carrito(id, tipo):
    if "usuario_id" not in session:
        return redirect(url_for("login"))
    carrito = session.get("carrito", [])
    nuevo_carrito = []
    for item in carrito:
        if item["id"] != id or item["tipo"] != tipo:
            nuevo_carrito.append(item)
    session["carrito"] = nuevo_carrito
    return redirect(url_for("carrito"))


@app.route("/comprar", methods=["POST"])
def comprar():
    if "usuario_id" not in session:
        flash("Primero inicia sesión.", "error")
        return redirect(url_for("login"))
    detalles, total = detalles_carrito()
    if len(detalles) == 0:
        flash("Tu carrito está vacío.", "error")
        return redirect(url_for("carrito"))
    cur = mysql.connection.cursor()
    for item in detalles:
        cur.execute(
            "INSERT INTO rentas (usuario_id, pelicula_id, tipo) VALUES (%s, %s, %s)",
            (session["usuario_id"], item["pelicula"]["id"], item["tipo"]),
        )
        cur.execute(
            "UPDATE peliculas SET cantidad = cantidad - 1 WHERE id = %s",
            (item["pelicula"]["id"],),
        )
    mysql.connection.commit()
    cur.close()
    session["carrito"] = []
    return render_template("compra.html", detalles=detalles, total=total)


@app.route("/admin/peliculas")
def admin_peliculas():
    if session.get("nivel") != "admin":
        flash("No tienes permiso para ver esa página.", "error")
        return redirect(url_for("inicio"))
    peliculas = todas_las_peliculas()
    return render_template("admin_peliculas.html", peliculas=peliculas)


@app.route("/admin/peliculas/agregar", methods=["GET", "POST"])
def admin_agregar_pelicula():
    if session.get("nivel") != "admin":
        flash("No tienes permiso para ver esa página.", "error")
        return redirect(url_for("inicio"))
    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        sinopsis = request.form.get("sinopsis", "").strip()
        genero = request.form.get("genero", "")
        precio_renta = int(request.form.get("precio_renta") or 0)
        precio_compra = int(request.form.get("precio_compra") or 0)
        cantidad = int(request.form.get("cantidad") or 5)
        poster = request.form.get("poster", "").strip()
        trailer = request.form.get("trailer", "").strip()
        duracion = int(request.form.get("duracion") or 0)
        anio = int(request.form.get("anio") or 0)
        if titulo == "":
            flash("La película necesita un título.", "error")
            return render_template("pelicula_form.html", pelicula=None)
        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO peliculas (titulo, sinopsis, genero, precio_renta, precio_compra, cantidad, poster, trailer, duracion, anio) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                titulo,
                sinopsis,
                genero,
                precio_renta,
                precio_compra,
                cantidad,
                poster,
                trailer,
                duracion,
                anio,
            ),
        )
        mysql.connection.commit()
        cur.close()
        flash("Película agregada.", "exito")
        return redirect(url_for("admin_peliculas"))
    return render_template("pelicula_form.html", pelicula=None)


@app.route("/admin/peliculas/editar/<int:id>", methods=["GET", "POST"])
def admin_editar_pelicula(id):
    if session.get("nivel") != "admin":
        flash("No tienes permiso para ver esa página.", "error")
        return redirect(url_for("inicio"))
    pelicula = pelicula_por_id(id)
    if pelicula is None:
        return "Película no encontrada", 404
    if request.method == "POST":
        titulo = request.form.get("titulo", "").strip()
        sinopsis = request.form.get("sinopsis", "").strip()
        genero = request.form.get("genero", "")
        precio_renta = int(request.form.get("precio_renta") or 0)
        precio_compra = int(request.form.get("precio_compra") or 0)
        cantidad = int(request.form.get("cantidad") or 5)
        poster = request.form.get("poster", "").strip()
        trailer = request.form.get("trailer", "").strip()
        duracion = int(request.form.get("duracion") or 0)
        anio = int(request.form.get("anio") or 0)
        if titulo == "":
            flash("La película necesita un título.", "error")
            return render_template("pelicula_form.html", pelicula=pelicula)
        cur = mysql.connection.cursor()
        cur.execute(
            "UPDATE peliculas SET titulo = %s, sinopsis = %s, genero = %s, precio_renta = %s, precio_compra = %s, cantidad = %s, poster = %s, trailer = %s, duracion = %s, anio = %s WHERE id = %s",
            (
                titulo,
                sinopsis,
                genero,
                precio_renta,
                precio_compra,
                cantidad,
                poster,
                trailer,
                duracion,
                anio,
                id,
            ),
        )
        mysql.connection.commit()
        cur.close()
        flash("Película actualizada.", "exito")
        return redirect(url_for("admin_peliculas"))
    return render_template("pelicula_form.html", pelicula=pelicula)


@app.route("/admin/peliculas/eliminar/<int:id>", methods=["POST"])
def admin_eliminar_pelicula(id):
    if session.get("nivel") != "admin":
        flash("No tienes permiso para ver esa página.", "error")
        return redirect(url_for("inicio"))
    try:
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM peliculas WHERE id = %s", (id,))
        mysql.connection.commit()
        cur.close()
        flash("Película eliminada.", "exito")
    except Exception:
        mysql.connection.rollback()
        flash("No se puede eliminar porque ya tiene rentas o compras.", "error")
    return redirect(url_for("admin_peliculas"))


@app.route("/admin/usuarios")
def admin_usuarios():
    if session.get("nivel") != "admin":
        flash("No tienes permiso para ver esa página.", "error")
        return redirect(url_for("inicio"))
    usuarios = consultar(
        "SELECT id, nombre, apellidos, correo, nivel, fecha_registro FROM usuarios ORDER BY id"
    )
    return render_template("admin_usuarios.html", usuarios=usuarios)


@app.route("/admin/usuarios/nivel/<int:id>", methods=["POST"])
def admin_cambiar_nivel(id):
    if session.get("nivel") != "admin":
        flash("No tienes permiso para ver esa página.", "error")
        return redirect(url_for("inicio"))
    nivel = request.form.get("nivel", "")
    if nivel != "usuario" and nivel != "admin":
        return redirect(url_for("admin_usuarios"))
    cur = mysql.connection.cursor()
    cur.execute("UPDATE usuarios SET nivel = %s WHERE id = %s", (nivel, id))
    mysql.connection.commit()
    cur.close()
    flash("Nivel actualizado.", "exito")
    return redirect(url_for("admin_usuarios"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8088, debug=True)
