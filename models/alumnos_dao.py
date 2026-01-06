
from config import get_connection

def obtener_todos_los_alumnos():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM alumnos ORDER BY id_alumno DESC")
    alumnos = cursor.fetchall()
    cursor.close()
    conn.close()
    return alumnos

def insertar_alumno(matricula, nombre, carrera, semestre):
    conn = get_connection()
    cursor = conn.cursor()
    sql = """
        INSERT INTO alumnos (matricula, nombre, carrera, semestre)
        VALUES (%s, %s, %s, %s)
    """
    valores = (matricula, nombre, carrera, semestre)
    cursor.execute(sql, valores)
    conn.commit()
    id_nuevo = cursor.lastrowid   
    cursor.close()
    conn.close()
    return id_nuevo

def actualizar_qr_alumno(id_alumno, qr_filename):
    conn = get_connection()
    cursor = conn.cursor()
    sql = "UPDATE alumnos SET qr_code = %s WHERE id_alumno = %s"
    cursor.execute(sql, (qr_filename, id_alumno))
    conn.commit()
    cursor.close()
    conn.close()
def obtener_alumno_por_matricula(matricula):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = "SELECT * FROM alumnos WHERE matricula = %s"
    cursor.execute(sql, (matricula,))
    alumno = cursor.fetchone()
    cursor.close()
    conn.close()
    return alumno  
def eliminar_alumno(id_alumno):
    conn = get_connection()
    cursor = conn.cursor()
    sql = "DELETE FROM alumnos WHERE id_alumno = %s"
    cursor.execute(sql, (id_alumno,))
    conn.commit()
    cursor.close()
    conn.close()
def obtener_alumno_por_id(id_alumno):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = "SELECT * FROM alumnos WHERE id_alumno = %s"
    cursor.execute(sql, (id_alumno,))
    alumno = cursor.fetchone()
    cursor.close()
    conn.close()
    return alumno
def obtener_ultimo_registro_por_alumno(id_alumno):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = """
        SELECT *
        FROM registros
        WHERE id_alumno = %s
        ORDER BY fecha_hora DESC
        LIMIT 1
    """
    cursor.execute(sql, (id_alumno,))
    ultimo = cursor.fetchone()
    cursor.close()
    conn.close()
    return ultimo
def actualizar_foto_alumno(id_alumno, foto_filename):
    conn = get_connection()
    cursor = conn.cursor()
    sql = "UPDATE alumnos SET foto = %s WHERE id_alumno = %s"
    cursor.execute(sql, (foto_filename, id_alumno))
    conn.commit()
    cursor.close()
    conn.close()
def obtener_alumnos_por_carrera(carrera):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = """
        SELECT *
        FROM alumnos
        WHERE carrera = %s
        ORDER BY nombre
    """
    cursor.execute(sql, (carrera,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows
def obtener_alumno_por_id(id_alumno):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = "SELECT * FROM alumnos WHERE id_alumno = %s"
    cursor.execute(sql, (id_alumno,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row
def actualizar_alumno(id_alumno, matricula, nombre, carrera, semestre):
    conn = get_connection()
    cursor = conn.cursor()
    sql = """
        UPDATE alumnos
        SET matricula = %s,
            nombre    = %s,
            carrera   = %s,
            semestre  = %s
        WHERE id_alumno = %s
    """
    valores = (matricula, nombre, carrera, semestre, id_alumno)
    cursor.execute(sql, valores)
    conn.commit()
    cursor.close()
    conn.close()
def obtener_alumno_por_nombre(nombre):
    """
    Devuelve un alumno que tenga exactamente este nombre,
    o None si no existe.
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = "SELECT * FROM alumnos WHERE nombre = %s LIMIT 1"
    cursor.execute(sql, (nombre,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row
def obtener_alumno_por_nombre_excluyendo_id(nombre, id_alumno):
    """
    Devuelve un alumno que tenga ese nombreque no sea el id_alumno dado.<-- bug Fixed
    Sirve para validar nombre único al editar.
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = """
        SELECT *
        FROM alumnos
        WHERE nombre = %s
          AND id_alumno <> %s
        LIMIT 1
    """
    cursor.execute(sql, (nombre, id_alumno))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row