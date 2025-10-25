import pandas as pd

def crear_dataframe(celdas_traducidas):
    df = pd.DataFrame([celdas_traducidas])
    df.columns = [f"Celda {i+1}" for i in range(len(celdas_traducidas))]
    return df

def agregar_fila(df_existente, celdas_traducidas):
    nueva_fila = pd.DataFrame([celdas_traducidas], columns=df_existente.columns)
    return pd.concat([df_existente, nueva_fila], ignore_index=True)