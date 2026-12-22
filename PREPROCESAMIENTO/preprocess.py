import json
from pathlib import Path
import requests

URL = "http://127.0.0.1:8000/ingredients/ALI010000022"
CAMPOS_PERMITIDOS = ("IngredientCode", "IngredientName", "Quantity")

# Variable de tipo string con la ruta del directorio de salida
output_path: str = r"D:\Visual Codes\PREPROCESAMIENTO\output"

output_dir = Path(output_path)
output_dir.mkdir(parents=True, exist_ok=True)

response = requests.get(URL, timeout=10)
response.raise_for_status()

data = response.json()
clean_data = {k: data[k] for k in CAMPOS_PERMITIDOS if k in data}

output_file = output_dir / "file.json"

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(clean_data, f, indent=4, ensure_ascii=False)

print(f"JSON guardado en: {output_file}")