import os
import pandas as pd
from openai import OpenAI
from pinecone import Pinecone
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

# --- CONFIGURACIÓN desde variables de entorno ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "respuestas-soporte")

# Nombre EXACTO de tu archivo Excel (.xlsx)
ARCHIVO_EXCEL = "Base_Conocimiento_Limpia.xlsx"

# Inicializar clientes
client = OpenAI(api_key=OPENAI_API_KEY)
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index(PINECONE_INDEX_NAME)

def get_embedding(text):
    response = client.embeddings.create(
        input=text,
        model="text-embedding-3-small"
    )
    return response.data[0].embedding

def main():
    print(f"Leyendo archivo Excel: {ARCHIVO_EXCEL}...")

    try:
        df = pd.read_excel(ARCHIVO_EXCEL, engine='openpyxl')
    except Exception as e:
        print(f"Error leyendo Excel: {e}")
        return

    df = df.fillna('')

    # ---------------------------------------------------------
    # PASO NUEVO: LIMPIEZA DE LA BASE DE DATOS
    # ---------------------------------------------------------
    print("⚠️  LIMPIANDO base de datos antigua en Pinecone...")
    try:
        # Esto borra todos los vectores del índice para empezar de cero
        index.delete(delete_all=True)
        print("✅ Base de datos vaciada. Lista para nuevos datos.")
    except Exception as e:
        print(f"Nota: No se pudo borrar (quizás estaba vacía): {e}")
    # ---------------------------------------------------------

    print(f"Procesando {len(df)} filas nuevas...")
    vectors_to_upsert = []

    for i, row in df.iterrows():
        # Usamos iloc para leer por posición de columna (0, 1, 2)
        modulo = str(row.iloc[0]).strip()
        pregunta = str(row.iloc[1]).strip()
        respuesta = str(row.iloc[2]).strip()

        texto_combinado = f"CONTEXTO/MÓDULO: {modulo}\nPREGUNTA: {pregunta}\nRESPUESTA: {respuesta}"

        try:
            vector = get_embedding(texto_combinado)

            vectors_to_upsert.append({
                "id": str(i),
                "values": vector,
                "metadata": {"text": texto_combinado}
            })
        except Exception as e:
            print(f"Error en fila {i}: {e}")

        if i % 10 == 0:
            print(f"Procesando... {i}/{len(df)}")

    print("Subiendo a Pinecone...")
    batch_size = 100
    for i in range(0, len(vectors_to_upsert), batch_size):
        batch = vectors_to_upsert[i:i+batch_size]
        index.upsert(vectors=batch)
        print(f"Subido lote {i} a {i+len(batch)}")

    print("¡Actualización completa!")

if __name__ == "__main__":
    main()