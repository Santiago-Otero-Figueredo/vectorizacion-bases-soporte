#!/usr/bin/env python3
"""
Script de ejecución principal para vectorizar la base de conocimiento

Este es el script que debes ejecutar para convertir tu Excel con preguntas
y respuestas de soporte en vectores almacenados en Pinecone.

Uso desde la terminal:
    python scripts/run_vectorization.py

Requisitos:
    - Archivo .env configurado con las claves API
    - Archivo Excel en la ruta especificada en .env
    - Conexión a internet para llamar a las APIs
"""

import sys
from pathlib import Path

# Agregar el directorio raíz al path para poder importar los módulos de src/
root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

from src.config import Configuracion
from src.vectorizer import VectorizadorBaseConocimiento


def main():
    """
    Función principal que ejecuta el proceso de vectorización

    Pasos que realiza:
    1. Valida que las credenciales y archivos estén configurados
    2. Crea el vectorizador con las conexiones a OpenAI y Pinecone
    3. Ejecuta el proceso completo de vectorización
    4. Maneja errores y muestra mensajes claros al usuario
    """
    # Banner de inicio
    print("=" * 60)
    print("🚀 Sistema de Vectorización de Bases de Conocimiento")
    print("=" * 60)
    print()

    try:
        # Paso 1: Validar que todo está configurado correctamente
        print("📋 Validando configuración...")
        Configuracion.validar()  # Verifica .env y que todos los archivos Excel existen
        print("✓ Configuración válida")
        print(f"✓ Se procesarán {len(Configuracion.ARCHIVOS_DATOS)} archivos")
        print()

        # Paso 2: Crear el vectorizador (conecta con OpenAI y Pinecone)
        print("🔌 Inicializando conexiones con OpenAI y Pinecone...")
        vectorizador = VectorizadorBaseConocimiento()
        print("✓ Conexiones inicializadas")
        print()

        # Paso 3: Ejecutar el proceso completo de vectorización para todos los archivos
        # limpiar_existentes=True borra cada índice antes de subir sus datos nuevos
        vectorizador.ejecutar_todos(limpiar_existentes=True)

        # Banner de éxito
        print()
        print("=" * 60)
        print("✅ Proceso completado exitosamente")
        print("=" * 60)
        print()
        print("💡 Los vectores están ahora disponibles en Pinecone")
        print("   para realizar búsquedas semánticas.")

    except Exception as e:
        # Si algo sale mal, mostrar error claro y terminar con código de error
        print()
        print("=" * 60)
        print(f"❌ ERROR: {e}")
        print("=" * 60)
        print()
        print("💡 Revisa:")
        print("   1. Que tu archivo .env tenga las claves API correctas")
        print("   2. Que el archivo Excel exista en la ruta especificada")
        print("   3. Que tengas conexión a internet")
        sys.exit(1)  # Código de salida 1 indica error


if __name__ == "__main__":
    # Este bloque se ejecuta solo cuando corres el script directamente
    # (no cuando lo importas como módulo)
    main()
