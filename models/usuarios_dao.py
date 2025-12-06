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

def obtener_usuario_por_id(id_usuario):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = "SELECT * FROM usuarios WHERE id_usuario = %s"
    cursor.execute(sql, (id_usuario,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user
def actualizar_usuario(id_usuario, usuario, password_hash=None, rol=None):
    """
    Actualiza usuario. Si password_hash es None, no cambia la contraseña.
    Si rol es None, no cambia el rol.
    """
    conn = get_connection()
    cursor = conn.cursor()

    campos = ["usuario = %s"]
    valores = [usuario]

    if password_hash is not None:
        campos.append("password = %s")
        valores.append(password_hash)

    if rol is not None:
        campos.append("rol = %s")
        valores.append(rol)

    valores.append(id_usuario)

    sql = f"""
        UPDATE usuarios
        SET {", ".join(campos)}
        WHERE id_usuario = %s
    """
    cursor.execute(sql, tuple(valores))
    conn.commit()
    cursor.close()
    conn.close()

def obtener_todos_usuarios():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    sql = """
        SELECT id_usuario, usuario, rol
        FROM usuarios
        ORDER BY rol, usuario
    """
    cursor.execute(sql)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows