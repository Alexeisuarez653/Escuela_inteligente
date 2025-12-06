from config import get_connection

def obtener_usuario_por_nombre(usuario):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = "SELECT * FROM usuarios WHERE usuario = %s"
    cursor.execute(sql, (usuario,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user

def crear_usuario(usuario, password_hash, rol):
    conn = get_connection()
    cursor = conn.cursor()
    sql = "INSERT INTO usuarios (usuario, password, rol) VALUES (%s, %s, %s)"
    cursor.execute(sql, (usuario, password_hash, rol))
    conn.commit()
    cursor.close()
    conn.close()