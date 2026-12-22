import pyodbc

SERVER = r"ERWIN\SQLEXPRESS"
DATABASE = "PraciteDB"  # Cámbialo por tu BD cuando la crees (ej. "PracticeDB")
DRIVER = "ODBC Driver 18 for SQL Server"


def get_connection(database=DATABASE):
    connection_string = (
        f"DRIVER={{{DRIVER}}};"
        f"SERVER={SERVER};"
        f"DATABASE={database};"
        "Trusted_Connection=yes;"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(connection_string)


if __name__ == "__main__":
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DB_NAME(), @@SERVERNAME;")
        db_name, server_name = cursor.fetchone()
        print(f"Conexión exitosa a '{db_name}' en '{server_name}'.")
    except pyodbc.Error as e:
        print("Error al conectar a SQL Server:", e)
    finally:
        if conn:
            conn.close()

