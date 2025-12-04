import mysql.connector

DB_CONFIG = {
    "host": "localhost",
    "user": "root",          # o el usuario que uses
    "password": "",          # tu contraseña
    "database": "escuela_inteligente",
    "port": 3310             
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)