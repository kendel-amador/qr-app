from datetime import datetime
from qr_utils import leer_qr
from translate_utils import traducir_lista
from excel_utils import crear_dataframe, agregar_fila
from drive_utils import (obtener_o_crear_carpeta, subir_excel, descargar_excel, service, SHARED_DRIVE_ID)

def procesar_imagen_qr(archivo_imagen, usuario, barco):
    celdas = leer_qr(archivo_imagen)
    celdas_traducidas = traducir_lista(celdas)

    fecha_actual = datetime.now().strftime("%d-%m-%y")
    año_actual = datetime.now().strftime("%Y")
    nombre_excel = f"{usuario}_{barco}_{fecha_actual}.xlsx"

    year_folder_id = obtener_o_crear_carpeta(año_actual, SHARED_DRIVE_ID)
    day_folder_id = obtener_o_crear_carpeta(fecha_actual, year_folder_id)

    df_actualizado = None
    file_id = None

    try:
        archivo_existente = service.files().list(
            q=f"name='{nombre_excel}' and '{day_folder_id}' in parents and trashed=false",
            corpora="drive",
            driveId=SHARED_DRIVE_ID,
            includeItemsFromAllDrives=True,
            supportsAllDrives=True,
            fields='files(id, name)'
        ).execute()
        archivos = archivo_existente.get('files', [])

        if archivos:
            file_id = archivos[0]['id']
            df_existente = descargar_excel(file_id)
            df_actualizado = agregar_fila(df_existente, celdas_traducidas)

        else:
            df_actualizado = crear_dataframe(celdas_traducidas)

    except Exception as e:
        df_actualizado = crear_dataframe(celdas_traducidas)

    subir_excel(df_actualizado, nombre_excel, day_folder_id)

    ruta_drive = f"{año_actual}/{fecha_actual}/{nombre_excel}"
    return nombre_excel, ruta_drive