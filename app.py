from flask import (Flask, render_template, request, redirect, url_for, jsonify, flash)
from models.alumnos_dao import (
    obtener_todos_los_alumnos,
    insertar_alumno,
    actualizar_qr_alumno,
    obtener_alumno_por_matricula,   
)
from models.registros_dao import( insertar_registro, 
obtener_registros_por_alumno, obtener_ultimos_registros)
import qrcode
import os

app = Flask(__name__)
app.secret_key = "007agent" 
@app.route("/")
def index():
    alumnos = obtener_todos_los_alumnos()
    ultimos = obtener_ultimos_registros()
    return render_template("index.html", alumnos=alumnos, ultimos = ultimos)

@app.route("/nuevo", methods=["GET", "POST"])
def nuevo_alumno():
    if request.method == "POST":
        matricula = request.form.get("matricula")
        nombre = request.form.get("nombre")
        carrera = request.form.get("carrera")
        semestre = request.form.get("semestre")

        if not (matricula and nombre and carrera and semestre):
            return "Faltan datos", 400

        id_alumno = insertar_alumno(
            matricula=matricula,
            nombre=nombre,
            carrera=carrera,
            semestre=int(semestre)
        )

        qr_data = matricula
        img = qrcode.make(qr_data)

        qr_folder = os.path.join(app.root_path, "static", "qrcodes")
        os.makedirs(qr_folder, exist_ok=True)

        qr_filename = f"alumno_{id_alumno}.png"
        qr_path = os.path.join(qr_folder, qr_filename)
        img.save(qr_path)

        actualizar_qr_alumno(id_alumno, qr_filename)

        return redirect(url_for("index"))

    return render_template("nuevo_alumno.html")


@app.route("/acceso/<int:id_alumno>")
def registrar_acceso(id_alumno):
    """
    Simula la validación del alumno y registra un acceso en la bitácora.
    Por ahora solo graba un registro tipo 'ACCESO' y regresa al listado.
    Después esto se disparará al leer el QR.
    """
    insertar_registro(id_alumno=id_alumno, tipo="ACCESO", lugar="Entrada principal")
    return redirect(url_for("index"))
@app.route("/historial/<int:id_alumno>")
def historial_accesos(id_alumno):
    registros = obtener_registros_por_alumno(id_alumno)
    # Si no hay registros, igual pasamos la lista vacía
    return render_template("historial.html", registros=registros)
@app.route("/scan")
def scan_qr():
    # Página que usa la cámara para leer el QR
    return render_template("scan.html")


@app.route("/api/scan", methods=["POST"])
def api_scan():
    data = request.get_json()
    matricula = data.get("matricula")

    if not matricula:
        return jsonify({"ok": False, "message": "Matrícula no recibida"}), 400

    alumno = obtener_alumno_por_matricula(matricula)

    if not alumno:
        return jsonify({"ok": False, "message": "Alumno no encontrado"}), 404

    # Registrar acceso
    insertar_registro(
        id_alumno=alumno["id_alumno"],
        tipo="ACCESO",
        lugar="Escaneo QR"
    )

    return jsonify({
        "ok": True,
        "message": "Acceso registrado correctamente",
        "alumno": {
            "id": alumno["id_alumno"],
            "matricula": alumno["matricula"],
            "nombre": alumno["nombre"],
            "carrera": alumno["carrera"],
            "semestre": alumno["semestre"],
        }
    })
if __name__ == "__main__":
    app.run(debug=True, port = 5001)