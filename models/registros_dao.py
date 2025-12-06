
from config import get_connection
from datetime import datetime

def insertar_registro(id_alumno, tipo="ACCESO", lugar=None):
    """
    Inserta un registro de acceso en la bitácora.
    tipo puede ser: 'ENTRADA', 'SALIDA', 'ACCESO'.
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
def contar_accesos_hoy():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = """
        SELECT
            COUNT(*) AS total_accesos,
            COUNT(DISTINCT id_alumno) AS alumnos_distintos
        FROM registros
        WHERE DATE(fecha_hora) = CURDATE()
    """
    cursor.execute(sql)
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row or {"total_accesos": 0, "alumnos_distintos": 0}


def accesos_por_dia_ultimos(dias=7):
    """
    Devuelve una lista de filas: {dia, total}
    con los accesos por día de los últimos N días (incluyendo hoy).
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = """
        SELECT
            DATE(fecha_hora) AS dia,
            COUNT(*) AS total
        FROM registros
        WHERE fecha_hora >= (CURDATE() - INTERVAL %s DAY)
        GROUP BY DATE(fecha_hora)
        ORDER BY dia
    """
    cursor.execute(sql, (dias,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def top_alumnos_ultimos_dias(dias=7, limite=5):
    """
    Top alumnos con más accesos en los últimos N días.
    """
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = """
        SELECT
            a.id_alumno,
            a.nombre,
            a.matricula,
            COUNT(*) AS total
        FROM registros r
        JOIN alumnos a ON a.id_alumno = r.id_alumno
        WHERE r.fecha_hora >= (CURDATE() - INTERVAL %s DAY)
        GROUP BY a.id_alumno, a.nombre, a.matricula
        ORDER BY total DESC
        LIMIT %s
    """
    cursor.execute(sql, (dias, limite))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows
def insertar_registro(id_alumno, tipo="ACCESO", lugar=None):
    """
    Inserta un registro de acceso en la bitácora.
    tipo puede ser: 'ENTRADA', 'SALIDA', 'ACCESO'.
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