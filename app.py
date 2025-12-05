from flask import (Flask, render_template, request, redirect, url_for, jsonify, flash,)
from models.alumnos_dao import (
    obtener_todos_los_alumnos,
    insertar_alumno,
    actualizar_qr_alumno,
    obtener_alumno_por_matricula,  
    eliminar_alumno, 
    obtener_alumno_por_id,
    obtener_ultimo_registro_por_alumno 
)
from models.registros_dao import( insertar_registro, 
obtener_registros_por_alumno, obtener_ultimos_registros)
import qrcode
import os
import re

CARRERAS_OPCIONES = [
    "Ingeniería en Informática",
    "Ingeniería en Transporte",
    "Ingeniería Ferroviaria",
    "Ingeniería Industrial",
    "Licenciatura en Ciencias de la Informática",
    "Licenciatura en Administración Industrial",
]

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
        matricula = request.form.get("matricula", "").strip()
        nombre = request.form.get("nombre", "").strip()
        carrera = request.form.get("carrera", "").strip()
        semestre = request.form.get("semestre", "").strip()

        # 0) Campos obligatorios
        if not (matricula and nombre and carrera and semestre):
            flash("Todos los campos son obligatorios.", "error")
            return redirect(url_for("nuevo_alumno"))

        # 1) Nombre mínimo 3 caracteres
        if len(nombre) < 3:
            flash("El nombre debe tener al menos 3 caracteres.", "error")
            return redirect(url_for("nuevo_alumno"))

        # 2) Carrera debe estar en la lista
        if carrera not in CARRERAS_OPCIONES:
            flash("Selecciona una carrera válida.", "error")
            return redirect(url_for("nuevo_alumno"))

        # 3) Matrícula: solo dígitos, longitud 5–20
        if not re.fullmatch(r"\d{5,20}", matricula):
            flash("La matrícula debe contener solo dígitos y tener entre 5 y 20 caracteres.", "error")
            return redirect(url_for("nuevo_alumno"))

        # 4) Matrícula única
        existente = obtener_alumno_por_matricula(matricula)
        if existente:
            flash("Ya existe un alumno registrado con esa matrícula.", "error")
            return redirect(url_for("nuevo_alumno"))

        # 5) Semestre numérico
        try:
            semestre_int = int(semestre)
        except ValueError:
            flash("El semestre debe ser un número entero.", "error")
            return redirect(url_for("nuevo_alumno"))

        # 6) Semestre en rango 1–12
        if semestre_int < 1 or semestre_int > 12:
            flash("El semestre debe estar entre 1 y 12.", "error")
            return redirect(url_for("nuevo_alumno"))

        # --- Si todo está bien: insertar y generar QR ---
        id_alumno = insertar_alumno(
            matricula=matricula,
            nombre=nombre,
            carrera=carrera,
            semestre=semestre_int
        )

        qr_data = matricula
        img = qrcode.make(qr_data)

        qr_folder = os.path.join(app.root_path, "static", "qrcodes")
        os.makedirs(qr_folder, exist_ok=True)

        qr_filename = f"alumno_{id_alumno}.png"
        qr_path = os.path.join(qr_folder, qr_filename)
        img.save(qr_path)

        actualizar_qr_alumno(id_alumno, qr_filename)

        flash("Alumno registrado correctamente.", "success")
        return redirect(url_for("index"))

    # GET → mostramos el formulario con las carreras disponibles
    return render_template("nuevo_alumno.html", carreras=CARRERAS_OPCIONES)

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

    # (Opcional) Si usas el campo estado:
    if alumno.get("estado") == "BLOQUEADO":
        return jsonify({
            "ok": False,
            "message": "El alumno está bloqueado. Acceso denegado."
        }), 403

    # 🔎 Buscar si YA tenía un registro antes (antes de guardar el nuevo)
    ultimo_previo = obtener_ultimo_registro_por_alumno(alumno["id_alumno"])

    # Registrar este nuevo acceso
    insertar_registro(
        id_alumno=alumno["id_alumno"],
        tipo="ACCESO",
        lugar="Escaneo QR"
    )

    respuesta = {
        "ok": True,
        "message": "Acceso registrado correctamente",
        "alumno": {
            "id": alumno["id_alumno"],
            "matricula": alumno["matricula"],
            "nombre": alumno["nombre"],
            "carrera": alumno["carrera"],
            "semestre": alumno["semestre"],
        },
        "tuvo_registro_previo": ultimo_previo is not None,
        "ultimo_registro_previo": None,
    }

    if ultimo_previo:
        respuesta["ultimo_registro_previo"] = {
            "fecha_hora": str(ultimo_previo["fecha_hora"]),
            "lugar": ultimo_previo["lugar"],
            "tipo": ultimo_previo["tipo"],
        }

    return jsonify(respuesta)
@app.route("/eliminar/<int:id_alumno>", methods=["POST"])
def eliminar_alumno_route(id_alumno):
    alumno = obtener_alumno_por_id(id_alumno)
    if not alumno:
        flash("Alumno no encontrado.", "error")
        return redirect(url_for("index"))

    # borrar también el archivo de QR en disco
    if alumno.get("qr_code"):
        qr_folder = os.path.join(app.root_path, "static", "qrcodes")
        qr_path = os.path.join(qr_folder, alumno["qr_code"])
        if os.path.exists(qr_path):
            os.remove(qr_path)

    eliminar_alumno(id_alumno)
    flash("Alumno eliminado correctamente.", "success")
    return redirect(url_for("index"))
if __name__ == "__main__":
    app.run(debug=True,host="0.0.0.0", port = 5001)