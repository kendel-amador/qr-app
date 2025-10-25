from io import BytesIO
import pandas as pd
from googleapiclient.http import MediaIoBaseUpload, MediaIoBaseDownload
from config import service, SHARED_DRIVE_ID

def obtener_o_crear_carpeta(nombre_carpeta, parent_id):
    query = (
        f"name='{nombre_carpeta}' and mimeType='application/vnd.google-apps.folder' "
        f"and '{parent_id}' in parents and trashed=false"
    )
    results = service.files().list(
        q=query,
        corpora="drive",
        driveId=SHARED_DRIVE_ID,
        includeItemsFromAllDrives=True,
        supportsAllDrives=True,
        fields="files(id, name)"
    ).execute()
    folders = results.get("files", [])
    if folders:
        return folders[0]["id"]
    else:
        metadata = {
            "name": nombre_carpeta,
            "mimeType": "application/vnd.google-apps.folder",
            "parents": [parent_id]
        }
        folder = service.files().create(
            body=metadata,
            fields="id",
            supportsAllDrives=True
        ).execute()
        return folder["id"]

def descargar_excel(file_id):
    fh = BytesIO()
    request = service.files().get_media(fileId=file_id)
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while not done:
        status, done = downloader.next_chunk()
    fh.seek(0)
    return pd.read_excel(fh, engine="openpyxl")

def subir_excel(df, nombre_excel, folder_id):
    excel_buffer = BytesIO()
    df.to_excel(excel_buffer, index=False, engine="openpyxl")
    excel_buffer.seek(0)

    file_metadata = {"name": nombre_excel, "parents": [folder_id]}
    media = MediaIoBaseUpload(
        excel_buffer,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        resumable=True
    )

    query = f"name='{nombre_excel}' and '{folder_id}' in parents and trashed=false"
    results = service.files().list(
        q=query,
        corpora="drive",
        driveId=SHARED_DRIVE_ID,
        includeItemsFromAllDrives=True,
        supportsAllDrives=True,
        fields="files(id, name)"
    ).execute()
    files = results.get("files", [])

    if files:
        file_id = files[0]["id"]
        request = service.files().update(
            fileId=file_id,
            media_body=media,
            supportsAllDrives=True
        )
        response = request.execute()
        return response.get("id")
    else:
        created = service.files().create(
            body=file_metadata,
            media_body=media,
            fields="id",
            supportsAllDrives=True
        ).execute()
        return created.get("id")