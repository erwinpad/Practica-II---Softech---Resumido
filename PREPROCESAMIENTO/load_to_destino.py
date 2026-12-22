import json
from pathlib import Path
import pyodbc

# Conexión a la base de datos de destino
SERVER = r"ERWIN\SQLEXPRESS"
DATABASE = "inventariosg"
DRIVER = "ODBC Driver 18 for SQL Server"

# Ruta del archivo generado por preprocess.py
input_path: str = r"D:\Visual Codes\PREPROCESAMIENTO\output\file.json"
input_file = Path(input_path)


def get_dest_connection():
    connection_string = (
        f"DRIVER={{{DRIVER}}};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        "Trusted_Connection=yes;"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(connection_string)


def load_json_to_db():
    if not input_file.exists():
        raise FileNotFoundError(f"No se encontró el archivo: {input_file}")

    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    conn = None
    try:
        conn = get_dest_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            MERGE INTO dbo.IngredientsClean AS target
            USING (
                SELECT
                    CAST(? AS VARCHAR(20))     AS IngredientCode,
                    CAST(? AS NVARCHAR(150))   AS IngredientName,
                    CAST(? AS DECIMAL(10, 3))  AS Quantity
            ) AS source
            ON target.IngredientCode = source.IngredientCode
            WHEN MATCHED THEN
                UPDATE SET
                    IngredientName = source.IngredientName,
                    Quantity = source.Quantity,
                    LoadedAt = SYSDATETIME()
            WHEN NOT MATCHED THEN
                INSERT (IngredientCode, IngredientName, Quantity)
                VALUES (source.IngredientCode, source.IngredientName, source.Quantity);
            """,
            (
                data["IngredientCode"],
                data["IngredientName"],
                data["Quantity"],
            ),
        )
        conn.commit()
        print(f"Registro '{data['IngredientCode']}' guardado en {DATABASE}.dbo.IngredientsClean.")
    except pyodbc.Error as e:
        if conn:
            conn.rollback()
        print("Error al insertar en SQL Server:", e)
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    load_json_to_db()