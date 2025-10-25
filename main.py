from datetime import datetime
from qr_utils import leer_qr
from translate_utils import traducir_lista
from excel_utils import crear_dataframe, agregar_fila
from drive_utils import obtener_o_crear_carpeta, subir_excel, service, SHARED_DRIVE_ID

def procesar_imagen_qr(archivo_imagen, usuario, barco):
    celdas = leer_qr(archivo_imagen)
    celdas_traducidas = traducir_lista(celdas)

    fecha_actual = datetime.now().strftime("%d-%m-%y")  
    año_actual = datetime.now().strftime("%Y")         
    nombre_excel = f"{usuario}_{barco}_{fecha_actual}.xlsx"

    year_folder_id = obtener_o_crear_carpeta(año_actual, SHARED_DRIVE_ID)
    day_folder_id = obtener_o_crear_carpeta(fecha_actual, year_folder_id)

    try:
        archivo_existente = service.files().list(
            q=f"name='{nombre_excel}' and '{day_folder_id}' in parents",
            spaces='drive',
            fields='files(id, name)'
        ).execute()
        archivos = archivo_existente.get('files', [])

        if archivos:
            df = crear_dataframe(celdas_traducidas, archivo_local=archivos[0]['name'])
            agregar_fila(df, celdas_traducidas)
        else:
            df = crear_dataframe(celdas_traducidas)
    except Exception as e:
        print("No se pudo acceder al archivo existente:", e)
        df = crear_dataframe(celdas_traducidas)

    subir_excel(df, nombre_excel, day_folder_id)

    ruta_drive = f"{año_actual}/{fecha_actual}/{nombre_excel}"
    return nombre_excel, ruta_drive