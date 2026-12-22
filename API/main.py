from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import pyodbc
from fastapi.middleware.cors import CORSMiddleware

from connectDB.connect import get_connection

app = FastAPI(title="Pizzeria API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_methods=["GET"],
    allow_headers=["*"],
)


class IngredientCreate(BaseModel):
    IngredientCode: str = Field(max_length=20)
    IngredientName: str = Field(max_length=150)
    Quantity: float = Field(default=0, ge=0)
    Measure: str = Field(max_length=30)


@app.get("/")
def root():
    return {"status": "ok", "mensaje": "API de Pizzeria funcionando"}


@app.get("/ingredients/{ingredient_code}")
def get_ingredient(ingredient_code: str):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT IngredientCode, IngredientName, Quantity, Measure
            FROM Ingredients
            WHERE IngredientCode = ?
            """,
            (ingredient_code,),
        )
        row = cursor.fetchone()
        if row is None:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontró el ingrediente con código '{ingredient_code}'.",
            )
        return {
            "IngredientCode": row.IngredientCode,
            "IngredientName": row.IngredientName,
            "Quantity": float(row.Quantity),
            "Measure": row.Measure,
        }
    except pyodbc.Error as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            conn.close()


@app.post("/ingredients", status_code=201)
def create_ingredient(item: IngredientCreate):
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO Ingredients (IngredientCode, IngredientName, Quantity, Measure)
            VALUES (?, ?, ?, ?)
            """,
            (item.IngredientCode, item.IngredientName, item.Quantity, item.Measure),
        )
        conn.commit()
        return {"mensaje": "Ingrediente creado", "IngredientCode": item.IngredientCode}
    except pyodbc.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail=f"Ya existe un ingrediente con el código '{item.IngredientCode}'.",
        )
    except pyodbc.Error as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if conn:
            conn.close()


