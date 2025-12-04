# models/registros_dao.py
from config import get_connection

def insertar_registro(id_alumno, tipo="ACCESO", lugar=None):
    """
    Inserta un registro de acceso en la bitácora.
    tipo puede ser: 'ENTRADA', 'SALIDA', 'ACCESO', etc.
    """
    conn = get_connection()
    cursor = conn.cursor()
    sql = """
        INSERT INTO registros (id_alumno, tipo, lugar)
        VALUES (%s, %s, %s)
    """
    valores = (id_alumno, tipo, lugar)
    cursor.execute(sql, valores)
    conn.commit()
    cursor.close()
    conn.close()


def obtener_registros_por_alumno(id_alumno):
    """
    Devuelve todos los registros de un alumno específico.
    (Lo usaremos después para ver el historial.)
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = """
        SELECT r.*, a.matricula, a.nombre
        FROM registros r
        JOIN alumnos a ON a.id_alumno = r.id_alumno
        WHERE r.id_alumno = %s
        ORDER BY r.fecha_hora DESC
    """
    cursor.execute(sql, (id_alumno,))
    registros = cursor.fetchall()
    cursor.close()
    conn.close()
    return registros