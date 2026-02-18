from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
import cv2
import numpy as np
import io
from PIL import Image, ImageOps
from skimage import measure, morphology, color
from scipy.stats import weibull_min
from scipy import ndimage
import base64

app = FastAPI(title="Muffin Lab API")

# --- FUNZIONI DI UTILITÀ (Le stesse del tuo script) ---
def load_image_from_bytes(data):
    image = Image.open(io.BytesIO(data))
    image = ImageOps.exif_transpose(image)
    img_np = np.asarray(image)
    if len(img_np.shape) == 2: return cv2.cvtColor(img_np, cv2.COLOR_GRAY2BGR)
    elif img_np.shape[2] == 4: return cv2.cvtColor(img_np, cv2.COLOR_RGBA2BGR)
    else: return cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)

def fractal_dimension(Z):
    # ... (Incolla qui la tua funzione fractal_dimension identica) ...
    Z = (Z > 0)
    p = min(Z.shape)
    if p <= 1: return 0
    n = 2**np.floor(np.log(p)/np.log(2))
    n = int(np.log(n)/np.log(2))
    sizes = 2**np.arange(n, 1, -1)
    counts = []
    for size in sizes:
        h_trim = Z.shape[0] - (Z.shape[0] % size)
        w_trim = Z.shape[1] - (Z.shape[1] % size)
        Z_trim = Z[:h_trim, :w_trim]
        blocks = Z_trim.reshape((sh[0]//size, size, sh[1]//size, size)) # Nota: correggi sh nel tuo codice orig
        counts.append(np.sum(blocks.sum(axis=(1, 3)) > 0))
    if len(sizes) < 2: return 0
    coeffs = np.polyfit(np.log(sizes), np.log(counts), 1)
    return -coeffs[0]

# --- L'ENDPOINT (LA PORTA D'INGRESSO) ---
@app.post("/analyze-muffin")
async def analyze_muffin(
    file: UploadFile = File(...),
    diameter_mm: float = Form(50.0),
    h_min: int = Form(0), h_max: int = Form(40),
    s_min: int = Form(30), v_min: int = Form(60)
):
    # 1. Leggi l'immagine
    contents = await file.read()
    img = load_image_from_bytes(contents)
    
    # 2. Elaborazione (Semplificata per brevità dell'esempio)
    # Qui dovresti incollare la tua logica "smart_crop" e calcoli
    # Per ora simuliamo i passaggi chiave:
    
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lower = np.array([h_min, s_min, v_min])
    upper = np.array([h_max, 255, 255])
    mask = cv2.inRange(hsv, lower, upper)
    
    # ... (Qui va tutto il tuo codice di calcolo: Pori, Weibull, etc.) ...
    # Supponiamo di aver calcolato questi valori:
    porosity = 45.2
    wall_thickness = 2.1
    fd = 1.65
    alpha = 2.1
    
    # 3. Creazione immagine risultato (Overlay)
    # Convertiamo l'immagine processata in base64 per mandarla al telefono
    retval, buffer = cv2.imencode('.jpg', img)
    img_base64 = base64.b64encode(buffer).decode('utf-8')
    
    # 4. Risposta JSON al telefono
    return JSONResponse(content={
        "filename": file.filename,
        "metrics": {
            "porosity": porosity,
            "wall_thickness_mm": wall_thickness,
            "fractal_dimension": fd,
            "weibull_alpha": alpha
        },
        "processed_image": img_base64 # L'app decodificherà questa stringa
    })

# Per avviare in locale: uvicorn main:app --reload