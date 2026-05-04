# 🤖 Laboratorio 2 — Automatización con n8n + Python: CobrApp

**Curso:** Desarrollo de Soluciones en la Nube  
**Estudiante:** Jheremy Strong Delgado Gomez  
**Docente:** Jaime Farfán  
**Instituto:** Tecsup

---

## 📋 Descripción

Sistema de automatización que procesa capturas de pago **Yape/Plin** enviadas por Telegram. El bot detecta las imágenes, aplica OCR para extraer el monto, nombre y fecha, y responde automáticamente con los datos del pago registrado.

---

## 🏗️ Arquitectura

```
📱 Cobrador envía captura Yape/Plin
        ↓
🤖 Telegram Bot (grupo CobrApp Pagos)
        ↓
🔄 n8n Webhook (via ngrok)
        ↓
   [IF] ¿Tiene foto?
        ↓ TRUE
🐍 FastAPI + Tesseract OCR
   → Descarga imagen de Telegram
   → Extrae: monto, nombre, fecha
        ↓
📱 Bot responde con confirmación
```

---

## 🛠️ Stack Tecnológico

| Componente              | Tecnología                    |
| ----------------------- | ----------------------------- |
| API de procesamiento    | FastAPI + Pytesseract         |
| Motor de automatización | n8n                           |
| Bot de mensajería       | Telegram Bot API              |
| Túnel HTTP              | ngrok                         |
| Contenerización         | Docker Compose                |
| OCR Engine              | Tesseract + tesseract-ocr-spa |

---

## 🚀 Instrucciones de Despliegue

### Prerrequisitos

- Docker Desktop instalado
- Cuenta en Telegram
- ngrok instalado (`brew install ngrok`)
- Token de bot de Telegram (via @BotFather)

### 1. Clonar y preparar

```bash
git clone <repo>
cd cobrapp
```

### 2. Levantar los servicios

```bash
docker compose up -d --build
```

Servicios disponibles:

- 🐍 **API Python:** http://localhost:8000/docs
- 🔄 **n8n:** http://localhost:5678

### 3. Configurar ngrok

```bash
ngrok config add-authtoken <TU_TOKEN>
ngrok http 5678
```

Copia la URL `https://xxxx.ngrok-free.app` y actualiza `WEBHOOK_URL` en `docker-compose.yml`.

### 4. Importar el flujo n8n

1. Abre http://localhost:5678
2. Menú → **Import from file**
3. Selecciona `cobrapp-workflow.json`
4. Actualiza las credenciales de Telegram
5. Haz clic en **Publish**

### 5. Crear el bot de Telegram

1. Habla con @BotFather → `/newbot`
2. Guarda el token
3. Crea un grupo y agrega el bot como administrador

---

## 📁 Estructura del Repositorio

```
cobrapp/
├── docker-compose.yml          # Servicios: python-api + n8n
├── python-api/
│   ├── Dockerfile              # Python 3.11 + Tesseract
│   ├── requirements.txt        # FastAPI, pytesseract, httpx, Pillow
│   └── main.py                 # API con OCR y descarga de imágenes
├── cobrapp-workflow.json       # Flujo n8n exportado
└── README.md
```

---

## 🔍 Endpoints de la API

| Método | Endpoint           | Descripción                         |
| ------ | ------------------ | ----------------------------------- |
| GET    | `/`                | Health check                        |
| POST   | `/procesar-imagen` | Procesa imagen por file_id o upload |

### Ejemplo de respuesta

```json
{
  "valido": true,
  "monto": "30.50",
  "nombre": "Marisa Gom",
  "fecha": "30 ene. 2026",
  "texto_completo": "..."
}
```

---

## ⚠️ Notas Importantes

- **ngrok gratuito** genera una URL nueva cada vez que se reinicia. Actualizar `WEBHOOK_URL` en `docker-compose.yml` y reiniciar n8n.
- **OCR no es perfecto**: el regex acepta `5/` además de `S/` porque Tesseract a veces confunde ambos caracteres.
- **Caracteres especiales**: los nombres con `*` o `_` se limpian antes de enviar el mensaje a Telegram.

---

## 🧹 Limpiar el entorno

```bash
docker compose down -v
```
