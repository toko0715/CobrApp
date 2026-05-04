from fastapi import FastAPI, UploadFile, File, Form
from PIL import Image
import pytesseract
import re
import io
import httpx
from typing import Optional

app = FastAPI(title="CobrApp API")

TELEGRAM_TOKEN = "8769963762:AAFuha9hmyA4J7B8KjhGHwjtVMmBGkBVaYg"

@app.get("/")
def root():
    return {"status": "CobrApp API corriendo"}

async def extraer_datos(image: Image.Image):
    texto = pytesseract.image_to_string(image, lang="spa")

    monto = None
    nombre = None
    fecha = None

    # Busca S/ o 5/ o S\. con monto
    monto_match = re.search(r'[S5s][/\\.]\.?\s*(\d+[\.,]\d{2})', texto)
    if monto_match:
        monto = monto_match.group(1)

    # Busca fechas en varios formatos
    fecha_match = re.search(r'(\d{1,2}\s+\w+\.?\s+\d{4}|\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', texto)
    if fecha_match:
        fecha = fecha_match.group(1).strip()

    # Busca nombre después de "Yapeaste" o antes de la fecha
    nombre_match = re.search(r'(?:Yapeaste[^\n]*\n+)([A-ZÁÉÍÓÚa-záéíóú][^\n]{3,30})\n', texto)
    if nombre_match:
        nombre = nombre_match.group(1).strip()
    else:
        lineas = texto.strip().split('\n')
        for linea in lineas:
            linea = linea.strip()
            if len(linea) > 3 and re.match(r'^[A-ZÁÉÍÓÚa-záéíóú]', linea) and not re.search(r'Yape|yape|S/|Datos|Nro|Dest|celular|operaci', linea, re.IGNORECASE):
                nombre = linea
                break

    return {
        "valido": monto is not None,
        "monto": monto,
        "nombre": nombre,
        "fecha": fecha,
        "texto_completo": texto
    }

@app.post("/procesar-imagen")
async def procesar_imagen(file: Optional[UploadFile] = File(None), file_id: Optional[str] = Form(None)):
    if file_id:
        async with httpx.AsyncClient() as client:
            r = await client.get(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getFile?file_id={file_id}")
            file_path = r.json()["result"]["file_path"]
            img_r = await client.get(f"https://api.telegram.org/file/bot{TELEGRAM_TOKEN}/{file_path}")
            image = Image.open(io.BytesIO(img_r.content))
    elif file:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
    else:
        return {"error": "No se proporcionó imagen"}

    return await extraer_datos(image)
