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
def obtener_ultimos_registros():
    """
    Devuelve un diccionario con el último registro de cada alumno:
    { id_alumno: registro_dict }
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = """
        SELECT r1.*
        FROM registros r1
        JOIN (
            SELECT id_alumno, MAX(fecha_hora) AS max_fecha
            FROM registros
            GROUP BY id_alumno
        ) r2
        ON r1.id_alumno = r2.id_alumno
        AND r1.fecha_hora = r2.max_fecha
    """
    cursor.execute(sql)
    filas = cursor.fetchall()
    cursor.close()
    conn.close()

    ultimos = {fila["id_alumno"]: fila for fila in filas}
    return ultimos