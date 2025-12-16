import mysql.connector

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",          # sesuaikan
        password="",          # sesuaikan
        database="pelaporan_security"
    )
