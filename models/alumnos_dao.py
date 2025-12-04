# models/alumnos_dao.py

from config import get_connection

def obtener_todos_los_alumnos():
    """Devuelve una lista de todos los alumnos en la BD."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM alumnos ORDER BY id_alumno DESC")
    alumnos = cursor.fetchall()
    cursor.close()
    conn.close()
    return alumnos


def insertar_alumno(matricula, nombre, carrera, semestre):
    """Inserta un alumno sencillo (sin foto ni QR de momento)."""
    conn = get_connection()
    cursor = conn.cursor()
    sql = """
        INSERT INTO alumnos (matricula, nombre, carrera, semestre)
        VALUES (%s, %s, %s, %s)
    """
    valores = (matricula, nombre, carrera, semestre)
    cursor.execute(sql, valores)
    conn.commit()
    cursor.close()
    conn.close()