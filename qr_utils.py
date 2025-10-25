from PIL import Image
import numpy as np
from qreader import QReader

def leer_qr(archivo_imagen):
    qreader = QReader()
    image_pil = Image.open(archivo_imagen)
    image_np = np.array(image_pil)
    result = qreader.detect_and_decode(image_np)
    
    if not result:
        raise ValueError("No se detectó contenido QR")

    texto = result[0]

    try:
        texto = texto.encode('latin1').decode('utf-8')
    except Exception:
        pass  

    separadores = [",", ";", "\n", " "]  
    for sep in separadores:
        if sep in texto:
            partes = [p.strip() for p in texto.split(sep) if p.strip()]
            break
    else:
        partes = [texto]

    return partes