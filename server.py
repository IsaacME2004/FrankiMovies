from flask import Flask, render_template

app = Flask(__name__)


@app.route("/")
def inicio():
    return render_template("inicio.html")


@app.route("/catalogo")
def catalog():
    return render_template("catalog.html")


@app.route("/pelicula/<int:id>")
def detalle(id):
    return render_template("detalle.html")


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
