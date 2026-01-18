"""
Configuración del sistema usando variables de entorno
Carga las credenciales y parámetros desde el archivo .env
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Cargar variables de entorno desde el archivo .env ubicado en la raíz del proyecto
load_dotenv()

class Configuracion:
    """Configuración centralizada del sistema de vectorización"""

    # ============================================
    # Configuración de OpenAI
    # ============================================
    # Clave API de OpenAI para generar embeddings (vectores)
    CLAVE_API_OPENAI = os.getenv('OPENAI_API_KEY')

    # Modelo de embedding a utilizar (text-embedding-3-small es más económico y rápido)
    MODELO_EMBEDDING = os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small')

    # ============================================
    # Configuración de Pinecone
    # ============================================
    # Clave API de Pinecone para conectarse a la base de datos vectorial
    CLAVE_API_PINECONE = os.getenv('PINECONE_API_KEY')

    # Nombres de los índices en Pinecone (uno por cada tipo de documento)
    INDICE_TESIS = os.getenv('PINECONE_INDEX_TESIS', 'tesis-soporte')
    INDICE_ACADEMIC_SUCCESS = os.getenv('PINECONE_INDEX_ACADEMIC_SUCCESS', 'academic-success-soporte')
    INDICE_CURRICULO = os.getenv('PINECONE_INDEX_CURRICULO', 'curriculo-soporte')
    INDICE_SEMILLEROS = os.getenv('PINECONE_INDEX_SEMILLEROS', 'semilleros-soporte')

    # Índice general (antiguo, para compatibilidad)
    NOMBRE_INDICE_PINECONE = os.getenv('PINECONE_INDEX_NAME', 'respuestas-soporte')

    # ============================================
    # Configuración de Datos
    # ============================================
    # Ruta al archivo Excel con la base de conocimiento (antiguo, para compatibilidad)
    ARCHIVO_DATOS = os.getenv('DATA_FILE', 'data/raw/Base_Conocimiento_Consolidado.xlsx')

    # Rutas a los archivos procesados
    ARCHIVO_TESIS = os.getenv('ARCHIVO_THESIS', 'data/processed/tesis.xlsx')
    ARCHIVO_ACADEMIC_SUCCESS = os.getenv('ARCHIVO_ACADEMIC_SUCCESS', 'data/processed/academic_success.xlsx')
    ARCHIVO_CURRICULO = os.getenv('ARCHIVO_CURRICULO', 'data/processed/curriculo.xlsx')
    ARCHIVO_SEMILLEROS = os.getenv('ARCHIVO_SEMILLEROS', 'data/processed/semilleros.xlsx')

    # ============================================
    # Mapeo: Archivo -> Índice de Pinecone
    # ============================================
    # Este diccionario relaciona cada archivo con su índice correspondiente en Pinecone
    MAPEO_ARCHIVO_INDICE = {
        ARCHIVO_TESIS: INDICE_TESIS,
        ARCHIVO_ACADEMIC_SUCCESS: INDICE_ACADEMIC_SUCCESS,
        ARCHIVO_CURRICULO: INDICE_CURRICULO,
        ARCHIVO_SEMILLEROS: INDICE_SEMILLEROS
    }

    # Lista de todos los archivos a procesar
    ARCHIVOS_DATOS = list(MAPEO_ARCHIVO_INDICE.keys())


    # Tamaño del lote para subir vectores a Pinecone (100 vectores por lote)
    TAMANO_LOTE = int(os.getenv('BATCH_SIZE', 100))

    @classmethod
    def validar(cls):
        """
        Valida que todas las configuraciones críticas estén presentes y sean correctas

        Raises:
            ValueError: Si faltan variables de entorno requeridas
            FileNotFoundError: Si algún archivo de datos no existe

        Returns:
            bool: True si todas las validaciones son exitosas
        """
        # Lista de variables requeridas que deben estar configuradas en .env
        variables_requeridas = [
            ('OPENAI_API_KEY', cls.CLAVE_API_OPENAI),    # Clave de OpenAI
            ('PINECONE_API_KEY', cls.CLAVE_API_PINECONE), # Clave de Pinecone
        ]

        # Verificar cuáles variables faltan
        faltantes = [nombre_var for nombre_var, valor_var in variables_requeridas if not valor_var]

        # Si hay variables faltantes, lanzar error
        if faltantes:
            raise ValueError(
                f"Faltan las siguientes variables de entorno requeridas: {', '.join(faltantes)}\n"
                f"Por favor, configura tu archivo .env correctamente."
            )

        # Validar que todos los archivos de datos existen
        archivos_faltantes = []
        for archivo in cls.ARCHIVOS_DATOS:
            if not Path(archivo).exists():
                archivos_faltantes.append(archivo)

        if archivos_faltantes:
            raise FileNotFoundError(
                f"No se encontraron los siguientes archivos de datos:\n"
                f"{chr(10).join([f'  - {archivo}' for archivo in archivos_faltantes])}\n"
                f"Verifica las rutas en tu archivo .env"
            )

        return True
