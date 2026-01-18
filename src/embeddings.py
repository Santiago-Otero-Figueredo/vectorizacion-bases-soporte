"""
Módulo para generar embeddings (vectores) usando la API de OpenAI

Los embeddings son representaciones vectoriales de texto que capturan el significado semántico.
Estos vectores permiten buscar contenido similar mediante distancia vectorial.
"""

from openai import OpenAI
from typing import List
from src.config import Configuracion


class GeneradorEmbeddings:
    """
    Generador de embeddings (vectores semánticos) usando la API de OpenAI

    Esta clase encapsula la lógica para convertir texto en vectores numéricos
    que representan el significado del texto. Estos vectores se usan luego
    para búsquedas por similitud en Pinecone.
    """

    def __init__(self):
        """
        Inicializa el generador de embeddings

        Crea una conexión con la API de OpenAI usando las credenciales
        configuradas en el archivo .env
        """
        # Cliente de OpenAI para hacer llamadas a la API
        self.cliente = OpenAI(api_key=Configuracion.CLAVE_API_OPENAI)

        # Modelo de embedding a utilizar (definido en config.py)
        self.modelo = Configuracion.MODELO_EMBEDDING

    def obtener_embedding(self, texto: str) -> List[float]:
        """
        Genera un embedding (vector) para un texto individual

        Este método convierte un texto en un vector de números que representa
        su significado semántico. El vector tiene 1536 dimensiones con el modelo
        text-embedding-3-small.

        Args:
            texto: Texto para convertir en embedding (puede ser pregunta, respuesta, etc.)

        Returns:
            Lista de floats representando el vector embedding (1536 números)

        Raises:
            Exception: Si hay un error al comunicarse con la API de OpenAI
        """
        try:
            # Llamar a la API de OpenAI para generar el embedding
            respuesta = self.cliente.embeddings.create(
                input=texto,         # Texto a vectorizar
                model=self.modelo    # Modelo especificado en config
            )
            # Retornar el vector generado (primera y única respuesta)
            return respuesta.data[0].embedding
        except Exception as e:
            raise Exception(f"Error generando embedding: {str(e)}")

    def obtener_embeddings_lote(self, textos: List[str]) -> List[List[float]]:
        """
        Genera embeddings para múltiples textos en un solo lote (batch)

        Esta función es más eficiente cuando necesitas vectorizar muchos textos,
        ya que hace una sola llamada a la API en lugar de múltiples.

        Args:
            textos: Lista de textos para convertir en embeddings

        Returns:
            Lista de vectores embedding (cada vector es una lista de floats)

        Raises:
            Exception: Si hay un error al comunicarse con la API de OpenAI
        """
        try:
            # Llamar a la API de OpenAI con múltiples textos a la vez
            respuesta = self.cliente.embeddings.create(
                input=textos,        # Lista de textos a vectorizar
                model=self.modelo    # Modelo especificado en config
            )
            # Retornar todos los vectores generados
            return [item.embedding for item in respuesta.data]
        except Exception as e:
            raise Exception(f"Error generando embeddings en lote: {str(e)}")
