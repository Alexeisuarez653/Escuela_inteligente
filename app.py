from flask import Flask, render_template, request, redirect, url_for
from models.alumnos_dao import obtener_todos_los_alumnos, insertar_alumno

app = Flask(__name__)

@app.route("/")
def index():
    alumnos = obtener_todos_los_alumnos()
    return render_template("index.html", alumnos=alumnos)

@app.route("/nuevo", methods=["GET", "POST"])
def nuevo_alumno():
    if request.method == "POST":
        matricula = request.form.get("matricula")
        nombre = request.form.get("nombre")
        carrera = request.form.get("carrera")
        semestre = request.form.get("semestre")

        if not (matricula and nombre and carrera and semestre):
            return "Faltan datos", 400

        insertar_alumno(
            matricula=matricula,
            nombre=nombre,
            carrera=carrera,
            semestre=int(semestre)
        )
        return redirect(url_for("index"))

    return render_template("nuevo_alumno.html")

if __name__ == "__main__":
    app.run(debug=True)