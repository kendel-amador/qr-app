import threading
from datetime import datetime
import pandas as pd
from drive_utils import obtener_o_crear_carpeta, subir_excel, SHARED_DRIVE_ID
from excel_utils import crear_dataframe, agregar_fila
from drive_service import crear_service

usuario1 = "userA"
usuario2 = "userB"
barco = "barco1"
fecha_actual = datetime.now().strftime("%d-%m-%y")
año_actual = datetime.now().strftime("%Y")
nombre_excel = f"{usuario1}_{barco}_{fecha_actual}.xlsx" 

lock = threading.Lock()
service_main = crear_service() 

# Carpeta en Drive
year_folder_id = obtener_o_crear_carpeta(año_actual, SHARED_DRIVE_ID)
day_folder_id = obtener_o_crear_carpeta(fecha_actual, year_folder_id)

# Datos simulados
fila_userA = ["A1", "A2", "A3"]
fila_userB = ["B1", "B2", "B3"]

def subir_usuario(fila, user_name):
    print(f"{user_name} intentando subir...")

    with lock:
        print(f"{user_name} tiene el lock, subiendo...")

        # Revisar si existe archivo
        results = service_main.files().list(
            q=f"name='{nombre_excel}' and '{day_folder_id}' in parents and trashed=false",
            spaces='drive',
            fields='files(id, name)'
        ).execute()
        files = results.get("files", [])

        if files:
            # Descargar Excel existente
            file_id = files[0]["id"]
            from io import BytesIO
            from googleapiclient.http import MediaIoBaseDownload

            fh = BytesIO()
            request = service_main.files().get_media(fileId=file_id)
            downloader = MediaIoBaseDownload(fh, request)
            done = False
            while not done:
                status, done = downloader.next_chunk()
            fh.seek(0)
            df_existente = pd.read_excel(fh)
            # Agregar fila nueva con ID/Timestamp
            df_actualizado = agregar_fila(df_existente, fila)
        else:
            df_actualizado = crear_dataframe(fila)

        # Subir el Excel actualizado
        subir_excel(df_actualizado, nombre_excel, day_folder_id)

        print(f"{user_name} terminó de subir.")

# ----- SIMULACIÓN DE CONCURRENCIA -----
t1 = threading.Thread(target=subir_usuario, args=(fila_userA, usuario1))
t2 = threading.Thread(target=subir_usuario, args=(fila_userB, usuario2))

t1.start()
t2.start()
t1.join()
t2.join()

print("Simulación completa. Revisa el archivo en Drive.")