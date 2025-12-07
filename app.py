from flask import (Flask, render_template, request, redirect, url_for, jsonify, flash, session, send_from_directory)
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps

from models.usuarios_dao import (
    obtener_usuario_por_nombre,
    crear_usuario,
    obtener_usuario_por_id,
    actualizar_usuario,
    obtener_todos_usuarios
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
    obtener_alumnos_por_carrera,
    obtener_alumno_por_id,
    actualizar_alumno,
    obtener_alumno_por_nombre,
    obtener_alumno_por_nombre_excluyendo_id
)
from models.registros_dao import( insertar_registro, 
obtener_registros_por_alumno, 
obtener_ultimos_registros,
contar_accesos_hoy,
accesos_por_dia_ultimos,
top_alumnos_ultimos_dias

)
from io import BytesIO
from flask import send_file
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib import colors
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

        # Guarda TODO en la sesión
        session["user"] = {
            "id_usuario": user["id_usuario"],
            "usuario": user["usuario"],
            "rol": user["rol"],
        }

        flash(f"Bienvenido, {user['usuario']}.", "success")
        return redirect(url_for("index"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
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

@login_required
@app.route("/", methods=["GET"])
def index():
    user = session.get("user")

    if not user:
        return redirect(url_for("login"))

    if user["rol"] == "VALIDADOR":
        return redirect(url_for("scan_qr"))
    carrera_sel = request.args.get("carrera", "").strip()

    if carrera_sel:
        alumnos = obtener_alumnos_por_carrera(carrera_sel)
    else:
        alumnos = obtener_todos_los_alumnos()

    ultimos = obtener_ultimos_registros()

    return render_template(
        "index.html",
        alumnos=alumnos,
        ultimos=ultimos,
        carreras=CARRERAS_OPCIONES,
        carrera_sel=carrera_sel,
        user=user,
    )
@app.route("/analiticas")
@rol_requerido("ADMIN")
@login_required
def analiticas():

    resumen_hoy = contar_accesos_hoy()
    total_accesos_hoy = resumen_hoy["total_accesos"]
    alumnos_hoy = resumen_hoy["alumnos_distintos"]

  
    accesos_dias = accesos_por_dia_ultimos(7)
    labels_dias = [str(r["dia"]) for r in accesos_dias]
    valores_dias = [r["total"] for r in accesos_dias]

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

     
        if not (matricula and nombre and carrera and semestre):
            flash("Todos los campos son obligatorios.", "error")
            return redirect(url_for("nuevo_alumno"))

        if len(nombre) < 3:
            flash("El nombre debe tener al menos 3 caracteres.", "error")
            return redirect(url_for("nuevo_alumno"))

        existente_nombre = obtener_alumno_por_nombre(nombre)
        if existente_nombre:
            flash("Ya existe un alumno registrado con ese nombre.", "error")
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

        #Genera QR 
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
 
    return render_template("historial.html", registros=registros)
@app.route("/scan")
def scan_qr():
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

    insertar_registro(
        alumno["id_alumno"],
        "ACCESO",
        "Escaneo QR"
    )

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
@app.route("/alumno/<int:id_alumno>/qr_pdf")
def exportar_qr(id_alumno):
  
    alumno = obtener_alumno_por_id(id_alumno)
    if not alumno:
        flash("Alumno no encontrado.", "error")
        return redirect(url_for("index"))


    qr_filename = alumno.get("qr_code")
    if not qr_filename:
        flash("Este alumno aún no tiene QR generado.", "error")
        return redirect(url_for("index"))

    qr_path = os.path.join(app.root_path, "static", "qrcodes", qr_filename)

   
    buffer_pdf = BytesIO()
    c = canvas.Canvas(buffer_pdf, pagesize=letter)
    page_w, page_h = letter

    
    card_w = 85 * mm   
    card_h = 54 * mm  

    card_x = (page_w - card_w) / 2   
    card_y = (page_h - card_h) / 2  


    c.setFillColorRGB(0.96, 0.98, 1.0)  
    c.roundRect(card_x, card_y, card_w, card_h, 6 * mm, stroke=0, fill=1)

    c.setLineWidth(1)
    c.setStrokeColorRGB(0.80, 0.88, 0.98)
    c.roundRect(card_x, card_y, card_w, card_h, 6 * mm, stroke=1, fill=0)

   
    header_h = 12 * mm
    c.setFillColorRGB(0.12, 0.32, 0.64)  
    c.roundRect(card_x, card_y + card_h - header_h, card_w, header_h,
                6 * mm, stroke=0, fill=1)


    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 12)
    c.drawCentredString(
    card_x + card_w / 2,
    card_y + card_h - header_h + 5 * mm,
    "Validador de acceso · UPIICSA"
)


    c.setFont("Helvetica", 8)
    c.drawCentredString(
    card_x + card_w / 2,
    card_y + card_h - header_h + 2 * mm,
    "Pase de alumno"
)

  
    text_margin_x = card_x + 6 * mm
    text_top_y = card_y + card_h - header_h - 4 * mm

    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(text_margin_x, text_top_y,
                 alumno["nombre"])
    c.setFont("Helvetica", 8.5)
    y = text_top_y - 10
    c.setFillColorRGB(0.20, 0.25, 0.35)
    c.drawString(text_margin_x, y,
                 f"Matrícula: {alumno['matricula']}")
    y -= 9
    c.drawString(text_margin_x, y,
                 f"Carrera: {alumno['carrera']}")
    y -= 9
    c.drawString(text_margin_x, y,
                 f"Semestre: {alumno['semestre']}°")

   
    try:
        from PIL import Image
        qr_img = Image.open(qr_path)

        qr_size = 30 * mm  
        qr_x = card_x + card_w - qr_size - 8 * mm
        qr_y = card_y + (card_h - qr_size) / 2

        c.drawInlineImage(qr_img, qr_x, qr_y, qr_size, qr_size)

        # Etiqueta bajo el QR
        c.setFont("Helvetica", 7)
        c.setFillColorRGB(0.25, 0.30, 0.4)
        c.drawCentredString(qr_x + qr_size / 2, qr_y - 4,
                            "Presenta este código al ingresar")
    except Exception as e:
        c.setFont("Helvetica-Oblique", 8)
        c.setFillColor(colors.red)
        c.drawString(card_x + 6 * mm, card_y + 6 * mm,
                     f"[Error al cargar QR: {e}]")

   
    c.setFont("Helvetica", 6.5)
    c.setFillColorRGB(0.45, 0.5, 0.6)
    c.drawString(card_x + 6 * mm, card_y + 4 * mm,
                 "Uso interno · Acceso controlado a instalaciones escolares")

    c.showPage()
    c.save()
    buffer_pdf.seek(0)

    filename = f"credencial_qr_{alumno['matricula']}.pdf"
    return send_file(
        buffer_pdf,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf"
    )
@app.route("/alumnos/<int:id_alumno>/editar", methods=["GET", "POST"])
@app.route("/alumno/<int:id_alumno>/editar", methods=["GET", "POST"])
def editar_alumno(id_alumno):
    user = session.get("user")
    if not user or user.get("rol") != "ADMIN":
        return redirect(url_for("login"))

    alumno = obtener_alumno_por_id(id_alumno)
    if not alumno:
        flash("Alumno no encontrado.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        matricula = request.form.get("matricula", "").strip()
        nombre    = request.form.get("nombre", "").strip()
        carrera   = request.form.get("carrera", "").strip()
        semestre  = request.form.get("semestre", "").strip()

        if not (matricula and nombre and carrera and semestre):
            flash("Todos los campos son obligatorios.", "error")
            return redirect(url_for("editar_alumno", id_alumno=id_alumno))

        if len(nombre) < 3:
            flash("El nombre debe tener al menos 3 caracteres.", "error")
            return redirect(url_for("editar_alumno", id_alumno=id_alumno))

        existente_nombre = obtener_alumno_por_nombre_excluyendo_id(
            nombre, id_alumno
        )
        if existente_nombre:
            flash("Ya existe otro alumno registrado con ese nombre.", "error")
            return redirect(url_for("editar_alumno", id_alumno=id_alumno))

        if carrera not in CARRERAS_OPCIONES:
            flash("Selecciona una carrera válida.", "error")
            return redirect(url_for("editar_alumno", id_alumno=id_alumno))

        if not re.fullmatch(r"\d{5,20}", matricula):
            flash(
                "La matrícula debe contener solo dígitos y tener entre 5 y 20 caracteres.",
                "error",
            )
            return redirect(url_for("editar_alumno", id_alumno=id_alumno))

        try:
            semestre_int = int(semestre)
        except ValueError:
            flash("El semestre debe ser un número entero.", "error")
            return redirect(url_for("editar_alumno", id_alumno=id_alumno))

        if semestre_int < 1 or semestre_int > 8:
            flash("El semestre debe estar entre 1 y 8.", "error")
            return redirect(url_for("editar_alumno", id_alumno=id_alumno))

        actualizar_alumno(
            id_alumno=id_alumno,
            matricula=matricula,
            nombre=nombre,
            carrera=carrera,
            semestre=semestre_int,
        )

        flash("Alumno actualizado correctamente.", "success")
        return redirect(url_for("index"))

    return render_template(
        "editar_alumno.html",
        alumno=alumno,
        carreras=CARRERAS_OPCIONES
    )
@app.route("/usuarios/<int:id_usuario>/editar", methods=["GET", "POST"])
def editar_usuario(id_usuario):
    user = session.get("user")
    if not user or user.get("rol") != "ADMIN":
        flash("No tienes permisos para editar usuarios.", "error")
        return redirect(url_for("login"))

    usuario_db = obtener_usuario_por_id(id_usuario)
    if not usuario_db:
        flash("Usuario no encontrado.", "error")
        return redirect(url_for("lista_usuarios"))   
    if request.method == "POST":
        usuario = request.form.get("usuario", "").strip()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        if not usuario:
            flash("El nombre de usuario es obligatorio.", "error")
            return redirect(url_for("editar_usuario", id_usuario=id_usuario))

        if len(usuario) < 3:
            flash("El usuario debe tener al menos 3 caracteres.", "error")
            return redirect(url_for("editar_usuario", id_usuario=id_usuario))

        existente = obtener_usuario_por_nombre(usuario)
        if existente and existente["id_usuario"] != id_usuario:
            flash("Ya existe otro usuario con ese nombre.", "error")
            return redirect(url_for("editar_usuario", id_usuario=id_usuario))

        password_hash = None
        if password or password2:
            if password != password2:
                flash("Las contraseñas no coinciden.", "error")
                return redirect(url_for("editar_usuario", id_usuario=id_usuario))
            if len(password) < 6:
                flash("La contraseña debe tener al menos 6 caracteres.", "error")
                return redirect(url_for("editar_usuario", id_usuario=id_usuario))

            password_hash = generate_password_hash(password)

        actualizar_usuario(
            id_usuario=id_usuario,
            usuario=usuario,
            password_hash=password_hash,   
            rol=None,                  
        )

        flash("Usuario actualizado correctamente.", "success")
        return redirect(url_for("lista_usuarios"))    

    
    return render_template(
        "editar_usuario.html",
        usuario_editar=usuario_db
    )
@app.route("/usuarios")
def lista_usuarios():
    user = session.get("user")
    if not user or user.get("rol") != "ADMIN":
        flash("No tienes permisos para gestionar usuarios.", "error")
        return redirect(url_for("login"))

    usuarios = obtener_todos_usuarios()
    return render_template("lista_usuarios.html", usuarios=usuarios)

if __name__ == "__main__":
    app.run(debug=True,host="0.0.0.0", port = 5001)