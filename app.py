from flask import (Flask, render_template, request, redirect, url_for, jsonify, flash, session, send_from_directory)
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps

from models.usuarios_dao import (
    obtener_usuario_por_nombre,
    crear_usuario
)
from models.alumnos_dao import (
    obtener_todos_los_alumnos,
    insertar_alumno,
    actualizar_qr_alumno,
    obtener_alumno_por_matricula,  
    eliminar_alumno, 
    obtener_alumno_por_id,
    obtener_ultimo_registro_por_alumno,
    actualizar_foto_alumno,
    obtener_alumnos_por_carrera
)
from models.registros_dao import( insertar_registro, 
obtener_registros_por_alumno, 
obtener_ultimos_registros,
contar_accesos_hoy,
accesos_por_dia_ultimos,
top_alumnos_ultimos_dias

)
import qrcode
import os
import re
import secrets

CARRERAS_OPCIONES = [
    "Ingeniería en Informática",
    "Ingeniería en Transporte",
    "Ingeniería Ferroviaria",
    "Ingeniería Industrial",
    "Licenciatura en Ciencias de la Informática",
    "Licenciatura en Administración Industrial",
]

app = Flask(__name__)
PHOTO_FOLDER = os.path.join(app.root_path, "private_photos")
os.makedirs(PHOTO_FOLDER, exist_ok=True)
app.secret_key = "007agent" 
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            flash("Debes iniciar sesión.", "error")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def rol_requerido(rol):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            user = session.get("user")
            if not user or user.get("rol") != rol:
                flash("No tienes permisos para esta acción.", "error")
                return redirect(url_for("index"))
            return f(*args, **kwargs)
        return wrapper
    return decorator
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        password = request.form.get("password", "")

        if not usuario or not password:
            flash("Usuario y contraseña son obligatorios.", "error")
            return redirect(url_for("login"))

        user = obtener_usuario_por_nombre(usuario)
        if not user:
            flash("Usuario o contraseña incorrectos.", "error")
            return redirect(url_for("login"))

        if not check_password_hash(user["password"], password):
            flash("Usuario o contraseña incorrectos.", "error")
            return redirect(url_for("login"))

        # Guardamos datos mínimos en sesión
        session["user"] = {
            "id": user["id_usuario"],
            "usuario": user["usuario"],
            "rol": user["rol"],
        }

        flash(f"Bienvenido, {user['usuario']}.", "success")
        return redirect(url_for("index"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("login"))
@app.route("/usuarios/nuevo", methods=["GET", "POST"])
@rol_requerido("ADMIN")
@login_required
def nuevo_usuario():
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        if not usuario or not password or not password2:
            flash("Todos los campos son obligatorios.", "error")
            return redirect(url_for("nuevo_usuario"))

        if len(usuario) < 3:
            flash("El usuario debe tener al menos 3 caracteres.", "error")
            return redirect(url_for("nuevo_usuario"))

        if len(password) < 6:
            flash("La contraseña debe tener al menos 6 caracteres.", "error")
            return redirect(url_for("nuevo_usuario"))

        if password != password2:
            flash("Las contraseñas no coinciden.", "error")
            return redirect(url_for("nuevo_usuario"))

        existente = obtener_usuario_por_nombre(usuario)
        if existente:
            flash("Ya existe un usuario con ese nombre.", "error")
            return redirect(url_for("nuevo_usuario"))

        password_hash = generate_password_hash(password)
        crear_usuario(usuario, password_hash, "VALIDADOR")

        flash("Usuario validador creado correctamente.", "success")
        return redirect(url_for("index"))

    return render_template("nuevo_usuario.html")
@app.route("/")
@login_required
def index():
    user = session.get("user")

    # Si es VALIDADOR, no ve alumnos ni QRs:
    if user["rol"] == "VALIDADOR":
        # Lo mandamos directo a la pantalla de escaneo
        return redirect(url_for("scan_qr"))

    # Si llegó aquí, es ADMIN
    carrera_filtro = request.args.get("carrera", "TODAS")

    if carrera_filtro == "TODAS":
        alumnos = obtener_todos_los_alumnos()
    else:
        alumnos = obtener_alumnos_por_carrera(carrera_filtro)

    ultimos = obtener_ultimos_registros()

    return render_template(
        "index.html",
        alumnos=alumnos,
        ultimos=ultimos,
        carreras=CARRERAS_OPCIONES,   # lista de carreras que ya usas
        carrera_filtro=carrera_filtro
    )
@app.route("/analiticas")
@rol_requerido("ADMIN")
@login_required
def analiticas():
    # Resumen de hoy
    resumen_hoy = contar_accesos_hoy()
    total_accesos_hoy = resumen_hoy["total_accesos"]
    alumnos_hoy = resumen_hoy["alumnos_distintos"]

    # Accesos por día (últimos 7 días)
    accesos_dias = accesos_por_dia_ultimos(7)
    labels_dias = [str(r["dia"]) for r in accesos_dias]
    valores_dias = [r["total"] for r in accesos_dias]

    # Top alumnos últimos 7 días
    top_alumnos = top_alumnos_ultimos_dias(7, 5)

    return render_template(
        "analiticas.html",
        total_accesos_hoy=total_accesos_hoy,
        alumnos_hoy=alumnos_hoy,
        labels_dias=labels_dias,
        valores_dias=valores_dias,
        top_alumnos=top_alumnos,
    )
@app.route("/nuevo", methods=["GET", "POST"])
@rol_requerido("ADMIN")
@login_required
def nuevo_alumno():
    if request.method == "POST":
        matricula = request.form.get("matricula", "").strip()
        nombre = request.form.get("nombre", "").strip()
        carrera = request.form.get("carrera", "").strip()
        semestre = request.form.get("semestre", "").strip()
        if not (matricula and nombre and carrera and semestre):
            flash("Todos los campos son obligatorios.", "error")
            return redirect(url_for("nuevo_alumno"))

     
        if len(nombre) < 3:
            flash("El nombre debe tener al menos 3 caracteres.", "error")
            return redirect(url_for("nuevo_alumno"))

      
        if carrera not in CARRERAS_OPCIONES:
            flash("Selecciona una carrera válida.", "error")
            return redirect(url_for("nuevo_alumno"))

       
        if not re.fullmatch(r"\d{5,20}", matricula):
            flash("La matrícula debe contener solo dígitos y tener entre 5 y 20 caracteres.", "error")
            return redirect(url_for("nuevo_alumno"))

        existente = obtener_alumno_por_matricula(matricula)
        if existente:
            flash("Ya existe un alumno registrado con esa matrícula.", "error")
            return redirect(url_for("nuevo_alumno"))
        try:
            semestre_int = int(semestre)
        except ValueError:
            flash("El semestre debe ser un número entero.", "error")
            return redirect(url_for("nuevo_alumno"))
        if semestre_int < 1 or semestre_int > 8:
            flash("El semestre debe estar entre 1 y 8.", "error")
            return redirect(url_for("nuevo_alumno"))
        foto = request.files.get("foto")
        foto_filename = None

        if foto and foto.filename:
            ext = foto.filename.rsplit(".", 1)[-1].lower()
            if ext not in ("jpg", "jpeg", "png"):
                flash("La foto debe ser JPG o PNG.", "error")
                return redirect(url_for("nuevo_alumno"))

            random_name = secrets.token_hex(16)
            foto_filename = f"{random_name}.{ext}"

            ruta_foto = os.path.join(PHOTO_FOLDER, foto_filename)
            foto.save(ruta_foto)

        id_alumno = insertar_alumno(
            matricula=matricula,
            nombre=nombre,
            carrera=carrera,
            semestre=semestre_int
        )


        if foto_filename:
            actualizar_foto_alumno(id_alumno, foto_filename)

        #Generar QR 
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

    return render_template("nuevo_alumno.html", carreras=CARRERAS_OPCIONES)
@app.route("/historial/<int:id_alumno>")
def historial_accesos(id_alumno):
    registros = obtener_registros_por_alumno(id_alumno)
    # Si no hay registros, igual se pasa la lista vacía
    return render_template("historial.html", registros=registros)
@app.route("/scan")
def scan_qr():
    # Página que usa la cámara para leer el QR
    return render_template("scan.html")


@app.route("/api/scan", methods=["POST"])
def api_scan():
    data = request.get_json() or {}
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

    # Si tiene foto, construimos la URL para verla
    foto_url = None
    if alumno.get("foto"):
        foto_url = url_for("ver_foto", filename=alumno["foto"])

    return jsonify({
        "ok": True,
        "message": "Acceso registrado correctamente",
        "alumno": {
            "id": alumno["id_alumno"],
            "matricula": alumno["matricula"],
            "nombre": alumno["nombre"],
            "carrera": alumno["carrera"],
            "semestre": alumno["semestre"],
            "foto_url": foto_url,
        }
    })
@app.route("/foto/<filename>")
@login_required
def ver_foto(filename):
    return send_from_directory(PHOTO_FOLDER, filename)
@app.route("/eliminar/<int:id_alumno>", methods=["POST"])
@rol_requerido("ADMIN")
@login_required
def eliminar_alumno_route(id_alumno):
    alumno = obtener_alumno_por_id(id_alumno)
    if not alumno:
        flash("Alumno no encontrado.", "error")
        return redirect(url_for("index"))
    if alumno.get("foto"):
        foto_path = os.path.join(PHOTO_FOLDER, alumno["foto"])
        if os.path.exists(foto_path):
            os.remove(foto_path)
    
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