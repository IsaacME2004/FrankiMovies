from flask import Flask, render_template, request

app = Flask(__name__)


@app.route("/")
def inicio():
    return render_template("inicio.html")


PELICULAS = [
    {
        "id": 1,
        "titulo": "Ejemplo Uno",
        "genero": "accion",
        "precio_renta": 50,
        "precio_compra": 120,
        "poster": "",
        "sinopsis": "Sinopsis de ejemplo.",
        "duracion": 120,
        "anio": 2024,
    },
    {
        "id": 2,
        "titulo": "Ejemplo Dos",
        "genero": "comedia",
        "precio_renta": 40,
        "precio_compra": 100,
        "poster": "",
        "sinopsis": "Otra sinopsis.",
        "duracion": 95,
        "anio": 2023,
    },
]


@app.route("/catalogo")
def catalog():
    q = request.args.get("q", "").lower()
    genero = request.args.get("genero", "")
    resultado = PELICULAS
    if q:
        resultado = [p for p in resultado if p["titulo"].lower()]
    if genero:
        resultado = [p for p in resultado if p["genero"] == genero]
    return render_template("catalog.html", peliculas=resultado, q=q)


@app.route("/pelicula/<int:id>")
def detalle(id):
    pelicula = None
    for p in PELICULAS:
        if p["id"] == id:
            pelicula = p
    return render_template("detalle.html", pelicula=pelicula)


@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/registro")
def registro():
    return render_template("registro.html")


@app.route("/perfil")
def perfil():
    return render_template("perfil.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8088, debug=True)
