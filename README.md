# Práctica II - Softech (Resumido)

Flujo simplificado de integración de datos desarrollado en Python. El proyecto expone registros de ingredientes desde SQL Server mediante una API REST con **FastAPI**, consume un endpoint para filtrar los campos necesarios a un archivo **JSON** y ejecuta una carga incremental (*upsert* con `MERGE`) hacia una base de datos SQL Server de destino.

## Arquitectura y flujo del proceso

```text
BD Origen (Ingredients)
        │
        ▼
API REST - FastAPI (API/main.py)
        │  GET /ingredients/{ingredient_code}
        ▼
Extracción y filtrado (PREPROCESAMIENTO/preprocess.py)
        │  Filtra: IngredientCode, IngredientName, Quantity
        ▼
Archivo intermedio (PREPROCESAMIENTO/output/file.json)
        │
        ▼
Carga a destino con MERGE (PREPROCESAMIENTO/load_to_destino.py)
        │
        ▼
BD Destino (inventariosg.dbo.IngredientsClean)
```

## Estructura del proyecto

```text
SOFTECh/
├── API/
│   ├── connectDB/
│   │   └── connect.py              # Conexión a la base de datos de origen (get_connection)
│   └── main.py                     # Aplicación FastAPI (Pizzeria API v0.1.0)
├── PREPROCESAMIENTO/
│   ├── output/
│   │   └── file.json               # Salida JSON filtrada generada por preprocess.py
│   ├── preprocess.py               # Consumo de la API, filtrado de campos y exportación a JSON
│   └── load_to_destino.py          # Lectura de file.json y carga upsert en SQL Server
├── .gitignore
└── README.md
```

## Tecnologías utilizadas

* **Lenguaje:** Python 3
* **API y validación:** FastAPI, Pydantic, Uvicorn
* **Cliente HTTP:** `requests`
* **Conectividad a BD:** `pyodbc` con **ODBC Driver 18 for SQL Server**
* **Base de datos:** Microsoft SQL Server
* **Formato de intercambio:** JSON (UTF-8)

## Requisitos previos e instalación

1. Tener **Python 3** y **ODBC Driver 18 for SQL Server** instalados.
2. Contar con acceso a la base de datos de origen (tabla `Ingredients`) y a la base de datos de destino (`inventariosg`, tabla `dbo.IngredientsClean`).
3. Crear y activar un entorno virtual (PowerShell):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. Instalar las dependencias:
   ```powershell
   pip install fastapi uvicorn pydantic pyodbc requests
   ```

## Configuración

* **Base de datos de origen:** Configurar la función `get_connection()` en `API/connectDB/connect.py` con las credenciales o variables de entorno correspondientes (sin subir contraseñas al repositorio).
* **Base de datos de destino:** En `PREPROCESAMIENTO/load_to_destino.py`, ajustar `SERVER`, `DATABASE` y `DRIVER` según el entorno local. El script utiliza autenticación integrada de Windows (`Trusted_Connection=yes`) con `Encrypt=yes` y `TrustServerCertificate=yes`.
* **Rutas de archivo y URL:** Verificar las variables `output_path` (`preprocess.py`), `input_path` (`load_to_destino.py`) y `URL` (`preprocess.py`, actualmente apuntando a `http://127.0.0.1:8000/ingredients/ALI010000022`).

## Uso

### 1. Levantar la API
Ejecutar desde la carpeta `API/`:
```powershell
cd API
uvicorn main:app --reload
```
* **Estado de la API:** `http://127.0.0.1:8000/`
* **Documentación interactiva (Swagger UI):** `http://127.0.0.1:8000/docs`

### 2. Extraer y filtrar el registro a JSON
Con la API corriendo, ejecutar en otra terminal:
```powershell
python PREPROCESAMIENTO/preprocess.py
```
Consulta el endpoint configurado (`timeout=10`), conserva únicamente los campos permitidos y guarda el resultado en `file.json`.

### 3. Cargar el registro en la base de datos de destino
```powershell
python PREPROCESAMIENTO/load_to_destino.py
```
Lee `file.json` y ejecuta un `MERGE` sobre `dbo.IngredientsClean`: si el `IngredientCode` ya existe, actualiza `IngredientName`, `Quantity` y `LoadedAt` (`SYSDATETIME()`); si no existe, inserta un nuevo registro.

## Endpoints de la API

| Método | Ruta | Descripción | Códigos de respuesta |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Verificación de estado de la API (`status: "ok"`). | `200 OK` |
| `GET` | `/ingredients/{ingredient_code}` | Obtiene `IngredientCode`, `IngredientName`, `Quantity` y `Measure` desde la tabla `Ingredients`. | `200 OK`, `404 Not Found`, `500 Internal Server Error` |
| `POST` | `/ingredients` | Inserta un nuevo ingrediente validado con el esquema `IngredientCreate`. | `201 Created`, `409 Conflict` (código duplicado), `500 Internal Server Error` |

### Esquema de entrada (`POST /ingredients`)

```json
{
  "IngredientCode": "ALI010000022",
  "IngredientName": "Harina de trigo",
  "Quantity": 10.5,
  "Measure": "kg"
}
```

* `IngredientCode`: `str` (máximo 20 caracteres)
* `IngredientName`: `str` (máximo 150 caracteres)
* `Quantity`: `float` (valor por defecto `0`, mayor o igual a `0`)
* `Measure`: `str` (máximo 30 caracteres)

## Reglas de transformación y carga

* **Filtrado (`preprocess.py`):** De la respuesta de la API solo se conservan las claves `IngredientCode`, `IngredientName` y `Quantity` (se omite `Measure`).
* **Tipado y *upsert* (`load_to_destino.py`):** Los valores se convierten en SQL Server a `VARCHAR(20)` (`IngredientCode`), `NVARCHAR(150)` (`IngredientName`) y `DECIMAL(10, 3)` (`Quantity`) dentro de la sentencia `MERGE INTO dbo.IngredientsClean`, con `rollback` automático ante errores de `pyodbc`.

## Consideraciones

* Este repositorio es una versión resumida con fines demostrativos; las rutas absolutas y el nombre de instancia local (`ERWIN\SQLEXPRESS`) deben adaptarse si se ejecuta en otro equipo.
* En entornos productivos, conviene restringir `allow_origins` en `CORSMiddleware` y externalizar parámetros de conexión y rutas en variables de entorno.
