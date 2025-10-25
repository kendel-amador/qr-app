import pandas as pd

def crear_dataframe(celdas_traducidas):
    df = pd.DataFrame([celdas_traducidas])
    df.columns = [f"Celda {i+1}" for i in range(len(celdas_traducidas))]
    return df

def agregar_fila(df_existente, celdas_traducidas):
    nueva_fila = pd.DataFrame([celdas_traducidas])
    
    if nueva_fila.shape[1] != df_existente.shape[1]:
        if nueva_fila.shape[1] > df_existente.shape[1]:
            nueva_fila = nueva_fila.iloc[:, :df_existente.shape[1]]

        nueva_fila.columns = df_existente.columns[:nueva_fila.shape[1]]

        for col in df_existente.columns[nueva_fila.shape[1]:]:
            nueva_fila[col] = pd.NA
        nueva_fila = nueva_fila[df_existente.columns] 
    else:
        nueva_fila.columns = df_existente.columns

    df_actualizado = pd.concat([df_existente, nueva_fila], ignore_index=True)
    return df_actualizado