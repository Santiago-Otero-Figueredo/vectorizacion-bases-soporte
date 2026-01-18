"""
Módulo principal de vectorización

Este módulo es el corazón del sistema. Se encarga de:
1. Leer las preguntas y respuestas desde un archivo Excel
2. Convertirlas en vectores usando OpenAI
3. Subirlas a Pinecone para hacer búsquedas semánticas
"""

import pandas as pd
from pinecone import Pinecone
from typing import List, Dict
from src.config import Configuracion
from src.embeddings import GeneradorEmbeddings


class VectorizadorBaseConocimiento:
    """
    Vectorizador de bases de conocimiento

    Esta clase procesa archivos Excel con preguntas y respuestas,
    los convierte en vectores (embeddings) y los almacena en Pinecone
    para permitir búsquedas por similitud semántica.
    """

    def __init__(self):
        """
        Inicializa el vectorizador con todas las conexiones necesarias

        Conecta con:
        - Pinecone: base de datos vectorial donde se guardan los embeddings
        - OpenAI: servicio para generar los embeddings
        """
        # Cliente de Pinecone para conectarse a la base de datos vectorial
        self.pc = Pinecone(api_key=Configuracion.CLAVE_API_PINECONE)

        # Índice actual (se cambiará dinámicamente según el archivo)
        self.indice = None

        # Generador de embeddings usando OpenAI
        self.generador_embeddings = GeneradorEmbeddings()

        # Tamaño de lote para subir vectores (cuántos vectores subir a la vez)
        self.tamano_lote = Configuracion.TAMANO_LOTE

    def conectar_indice(self, nombre_indice: str):
        """
        Conecta al índice especificado de Pinecone

        Args:
            nombre_indice: Nombre del índice de Pinecone al que conectarse
        """
        print(f"📌 Conectando al índice: {nombre_indice}")
        self.indice = self.pc.Index(nombre_indice)
        print(f"✓ Conectado al índice: {nombre_indice}")

    def cargar_datos(self, ruta_archivo: str) -> pd.DataFrame:
        """
        Carga los datos desde un archivo Excel específico

        Lee el archivo Excel que contiene las preguntas y respuestas de soporte.
        Se espera que el Excel tenga al menos 3 columnas:
        - Columna 0: Módulo/Contexto
        - Columna 1: Pregunta
        - Columna 2: Respuesta

        Args:
            ruta_archivo: Ruta al archivo Excel a cargar

        Returns:
            DataFrame de pandas con los datos cargados

        Raises:
            Exception: Si hay un error al leer el archivo (no existe, formato incorrecto, etc.)
        """
        print(f"📄 Leyendo archivo Excel: {ruta_archivo}...")

        try:
            # Leer el archivo Excel usando pandas con el motor openpyxl
            df = pd.read_excel(ruta_archivo, engine='openpyxl')

            # Reemplazar valores vacíos (NaN) con cadenas vacías
            df = df.fillna('')

            print(f"✓ Archivo cargado: {len(df)} filas")
            return df
        except Exception as e:
            raise Exception(f"Error leyendo Excel {ruta_archivo}: {e}")

    def limpiar_indice(self):
        """
        Limpia todos los vectores existentes en el índice de Pinecone

        ⚠️  ADVERTENCIA: Esto borra TODA la base de datos vectorial de Pinecone.
        Úsalo solo cuando quieras empezar desde cero.

        Útil cuando:
        - Actualizas completamente la base de conocimiento
        - Cambias el formato de los datos
        - Quieres eliminar información antigua
        """
        print("⚠️  LIMPIANDO base de datos antigua en Pinecone...")
        try:
            # Borrar todos los vectores del índice
            self.indice.delete(delete_all=True)
            print("✓ Base de datos vaciada. Lista para nuevos datos.")
        except Exception as e:
            # Si no se puede borrar, probablemente ya estaba vacía
            print(f"Nota: No se pudo borrar (quizás estaba vacía): {e}")

    def procesar_fila(self, fila: pd.Series, indice_fila: int) -> Dict:
        """
        VERSIÓN CORREGIDA: Vectoriza solo Pregunta+Módulo, guarda Respuesta en Metadata.
        """
        # 1. Extraer datos (igual que antes)
        modulo = str(fila.iloc[0]).strip()
        pregunta = str(fila.iloc[1]).strip()
        respuesta = str(fila.iloc[2]).strip()

        # ---------------------------------------------------------
        # CAMBIO CLAVE 1: Texto LIMPIO para el Vector (Búsqueda)
        # Solo usamos Módulo y Pregunta. Ignoramos la respuesta aquí.
        # ---------------------------------------------------------
        texto_para_vectorizar = f"CONTEXTO/MÓDULO: {modulo}\nPREGUNTA: {pregunta}"

        # ---------------------------------------------------------
        # CAMBIO CLAVE 2: Texto COMPLETO para el LLM (Lectura)
        # Este es el texto que leerá GPT/Claude para redactar el correo.
        # ---------------------------------------------------------
        texto_para_metadata = f"CONTEXTO/MÓDULO: {modulo}\nPREGUNTA: {pregunta}\nRESPUESTA: {respuesta}"

        # Generar el embedding usando SOLO la pregunta/contexto
        vector = self.generador_embeddings.obtener_embedding(texto_para_vectorizar)

        # Retornar estructura para Pinecone
        return {
            "id": str(indice_fila),
            "values": vector,
            "metadata": {
                "text": texto_para_metadata,  # El LLM leerá esto (con la respuesta)
                "modulo": modulo,             # Guardamos campos separados por si acaso
                "pregunta": pregunta,
                "respuesta": respuesta
            }
        }

    def vectorizar_y_subir(self, df: pd.DataFrame, limpiar_existentes: bool = True):
        """
        Procesa todos los datos del Excel y los sube a Pinecone

        Este es el proceso principal que:
        1. Opcionalmente limpia la base de datos existente
        2. Procesa cada fila del Excel
        3. Convierte cada fila en un vector
        4. Sube todos los vectores a Pinecone en lotes

        Args:
            df: DataFrame con los datos a vectorizar (del Excel)
            limpiar_existentes: Si True, borra todos los vectores antes de subir nuevos
        """
        # Paso 1: Limpiar base de datos si se solicitó
        if limpiar_existentes:
            self.limpiar_indice()

        print(f"Procesando {len(df)} filas...")
        vectores_para_subir = []  # Lista para acumular todos los vectores

        # Paso 2: Procesar cada fila del Excel
        for i, fila in df.iterrows():
            try:
                # Convertir esta fila en un vector
                datos_vector = self.procesar_fila(fila, i)
                vectores_para_subir.append(datos_vector)

                # Mostrar progreso cada 10 filas para saber que sigue funcionando
                if i % 10 == 0:
                    print(f"Procesando... {i}/{len(df)}")

            except Exception as e:
                # Si una fila falla, mostrar error pero continuar con las demás
                print(f"⚠️  Error en fila {i}: {e}")

        # Paso 3: Subir todos los vectores a Pinecone en lotes
        print(f"\nSubiendo {len(vectores_para_subir)} vectores a Pinecone...")
        self._subir_en_lotes(vectores_para_subir)

        print("✓ ¡Actualización completa!")

    def _subir_en_lotes(self, vectores: List[Dict]):
        """
        Sube vectores a Pinecone en lotes (batches)

        No se suben todos los vectores de una vez porque:
        - Pinecone tiene límites de cuántos vectores puedes subir por llamada
        - Subir en lotes es más eficiente y reduce errores de red
        - Si falla un lote, no pierdes todo el progreso

        Args:
            vectores: Lista completa de vectores a subir
        """
        total_vectores = len(vectores)

        # Dividir en lotes del tamaño configurado (ej: 100 vectores por lote)
        for i in range(0, total_vectores, self.tamano_lote):
            # Tomar un lote de vectores
            lote = vectores[i:i + self.tamano_lote]

            try:
                # Subir este lote a Pinecone
                self.indice.upsert(vectors=lote)

                # Calcular el índice final de este lote
                indice_final = min(i + len(lote), total_vectores)

                # Mostrar progreso
                print(f"  ✓ Subido lote {i+1} a {indice_final} de {total_vectores}")

            except Exception as e:
                # Si falla este lote, mostrar error pero continuar
                print(f"  ⚠️  Error subiendo lote {i}-{i+self.tamano_lote}: {e}")

    def procesar_archivo(self, ruta_archivo: str, nombre_indice: str, limpiar_existentes: bool = True):
        """
        Procesa un archivo específico y lo sube a su índice correspondiente

        Args:
            ruta_archivo: Ruta al archivo Excel a procesar
            nombre_indice: Nombre del índice de Pinecone donde subir los datos
            limpiar_existentes: Si True, borra el índice antes de subir datos nuevos
        """
        print()
        print("=" * 70)
        print(f"📂 Procesando: {ruta_archivo.split('/')[-1]}")
        print(f"📊 Índice destino: {nombre_indice}")
        print("=" * 70)
        print()

        try:
            # Paso 1: Conectar al índice correspondiente
            self.conectar_indice(nombre_indice)

            # Paso 2: Cargar datos del archivo Excel
            df = self.cargar_datos(ruta_archivo)

            # Paso 3: Vectorizar y subir a Pinecone
            self.vectorizar_y_subir(df, limpiar_existentes)

            print()
            print(f"✅ Archivo procesado exitosamente: {ruta_archivo.split('/')[-1]}")
            print()

        except Exception as e:
            print()
            print(f"❌ Error procesando {ruta_archivo}: {e}")
            raise

    def ejecutar_todos(self, limpiar_existentes: bool = True):
        """
        Ejecuta el proceso completo de vectorización para todos los archivos configurados

        Este método procesa cada archivo de forma independiente:
        1. Para cada archivo en ARCHIVOS_DATOS
        2. Obtiene su índice correspondiente del mapeo
        3. Conecta al índice apropiado
        4. Carga, vectoriza y sube el archivo

        Args:
            limpiar_existentes: Si True, borra cada índice antes de subir datos nuevos

        Raises:
            Exception: Si hay algún error durante el proceso
        """
        print()
        print("🚀" * 35)
        print("   INICIO DEL PROCESO DE VECTORIZACIÓN MÚLTIPLE")
        print("🚀" * 35)
        print()

        # Contador de éxitos y errores
        exitosos = 0
        errores = 0

        # Procesar cada archivo con su índice correspondiente
        for ruta_archivo, nombre_indice in Configuracion.MAPEO_ARCHIVO_INDICE.items():
            try:
                self.procesar_archivo(ruta_archivo, nombre_indice, limpiar_existentes)
                exitosos += 1
            except Exception:
                print(f"⚠️  Continuando con el siguiente archivo...")
                errores += 1

        # Resumen final
        print()
        print("=" * 70)
        print("📊 RESUMEN FINAL")
        print("=" * 70)
        print(f"✅ Archivos procesados exitosamente: {exitosos}")
        print(f"❌ Archivos con errores: {errores}")
        print(f"📁 Total de archivos: {exitosos + errores}")
        print("=" * 70)
        print()

        if errores > 0:
            print("⚠️  Algunos archivos tuvieron errores. Revisa los mensajes anteriores.")
        else:
            print("🎉 ¡Todos los archivos se procesaron exitosamente!")
        print()
