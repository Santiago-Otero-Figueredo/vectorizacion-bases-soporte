# Sistema de Vectorización de Bases de Conocimiento

Sistema automatizado para convertir bases de conocimiento (preguntas y respuestas de soporte) en vectores embeddings y almacenarlos en Pinecone para búsqueda semántica.

## Tecnologías

| Tecnología | Uso |
|------------|-----|
| Python 3.10+ | Lenguaje principal |
| OpenAI API | Generación de embeddings |
| Pinecone | Base de datos vectorial |
| Pandas | Manipulación de datos |

## Descripción

Este proyecto lee archivos Excel con información de soporte (módulos, preguntas y respuestas), genera embeddings vectoriales usando la API de OpenAI, y los almacena en Pinecone para permitir búsquedas semánticas eficientes.

## Características

- Carga automática de datos desde archivos Excel
- Generación de embeddings usando OpenAI API
- Almacenamiento vectorial en Pinecone
- Configuración mediante variables de entorno (.env)
- Código modular y reutilizable
- Procesamiento por lotes para eficiencia

## Estructura del Proyecto

```
vectorizacion_bases_soporte/
├── .env                          # Variables de entorno (NO subir a git)
├── .env.example                  # Plantilla de variables de entorno
├── .gitignore                    # Archivos ignorados por git
├── README.md                     # Esta documentación
├── requirements.txt              # Dependencias Python
├── ambiente/                     # Entorno virtual Python
├── src/                          # Código fuente
│   ├── __init__.py
│   ├── config.py                 # Configuración y variables de entorno
│   ├── embeddings.py             # Generación de embeddings con OpenAI
│   └── vectorizer.py             # Lógica principal de vectorización
├── data/                         # Datos del proyecto
│   ├── raw/                      # Datos originales consolidados
│   │   └── Base_Conocimiento_Consolidado.xlsx
│   └── processed/                # Datos procesados por módulo
│       ├── academic_success.xlsx
│       ├── curriculo.xlsx
│       ├── semilleros.xlsx
│       └── tesis.xlsx
├── logs/                         # Logs de ejecución
└── scripts/                      # Scripts de ejecución
    └── run_vectorization.py      # Script principal
```

## Requisitos Previos

- Python 3.10 o superior
- Cuenta de OpenAI con API key
- Cuenta de Pinecone con índice creado

## Instalación

### 1. Clonar el repositorio

```bash
cd vectorizacion_bases_soporte
```

### 2. Crear y activar el entorno virtual

```bash
python3 -m venv ambiente
source ambiente/bin/activate  # En Linux/Mac
# o
ambiente\Scripts\activate     # En Windows
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Copia el archivo `.env.example` a `.env`:

```bash
cp .env.example .env
```

Edita el archivo `.env` y completa con tus credenciales:

```env
# OpenAI Configuration
OPENAI_API_KEY=tu_clave_de_openai_aqui

# Pinecone Configuration
PINECONE_API_KEY=tu_clave_de_pinecone_aqui
PINECONE_INDEX_NAME=respuestas-soporte

# Data Configuration
DATA_FILE=data/raw/Base_Conocimiento_Consolidado.xlsx
BATCH_SIZE=100

# Embedding Model
EMBEDDING_MODEL=text-embedding-3-small
```

## Uso

### Ejecutar la vectorización

```bash
python scripts/run_vectorization.py
```

Este comando:
1. Valida la configuración
2. Lee el archivo Excel especificado en `.env`
3. Limpia la base de datos anterior en Pinecone
4. Genera embeddings para cada fila
5. Sube los vectores a Pinecone en lotes

### Uso programático

También puedes usar los módulos directamente en tu código:

```python
from src.vectorizer import KnowledgeBaseVectorizer

# Crear el vectorizador
vectorizer = KnowledgeBaseVectorizer()

# Ejecutar la vectorización
vectorizer.run(clear_existing=True)
```

## Formato del Archivo Excel

El archivo Excel debe tener 3 columnas (sin importar los nombres):

| Columna 1 (Módulo) | Columna 2 (Pregunta) | Columna 3 (Respuesta) |
|--------------------|----------------------|------------------------|
| Matrícula          | ¿Cómo me matriculo?  | Para matricularte...   |
| Pagos              | ¿Dónde pago?         | Los pagos se hacen...  |

El sistema combina estas tres columnas en un texto para generar el embedding:
```
CONTEXTO/MÓDULO: Matrícula
PREGUNTA: ¿Cómo me matriculo?
RESPUESTA: Para matricularte...
```

## Módulos

### `src/config.py`
Gestiona la configuración del sistema mediante variables de entorno. Incluye validación de configuración.

### `src/embeddings.py`
Encapsula la lógica de generación de embeddings usando la API de OpenAI. Soporta embeddings individuales y por lotes.

### `src/vectorizer.py`
Módulo principal que coordina todo el proceso:
- Carga de datos desde Excel
- Procesamiento de filas
- Generación de embeddings
- Subida a Pinecone

### `scripts/run_vectorization.py`
Script de ejecución principal con manejo de errores y mensajes informativos.

## Seguridad

**IMPORTANTE**:
- Nunca subas el archivo `.env` a git (ya está en `.gitignore`)
- Las API keys son sensibles y no deben compartirse
- Los archivos de datos están excluidos de git por defecto

## Troubleshooting

### Error: "Faltan variables de entorno"
Asegúrate de haber creado el archivo `.env` y completado todas las variables requeridas.

### Error: "No se encontró el archivo de datos"
Verifica que la ruta en `DATA_FILE` del `.env` sea correcta y que el archivo exista.

### Error de conexión a OpenAI/Pinecone
Verifica que tus API keys sean válidas y tengas acceso a internet.

## Mantenimiento

### Actualizar dependencias

```bash
pip install --upgrade -r requirements.txt
```

### Agregar nuevos archivos de datos

1. Coloca el archivo Excel en `data/raw/` o `data/processed/`
2. Actualiza `DATA_FILE` en `.env` si es necesario
3. Ejecuta el script de vectorización

## Contribuir

Si necesitas agregar funcionalidades:
1. Crea una nueva rama
2. Implementa tus cambios en el módulo correspondiente
3. Actualiza este README si es necesario
4. Prueba tus cambios

## Contacto y Soporte

Para problemas o preguntas sobre el proyecto, contacta al equipo de desarrollo.

## Licencia

[Definir licencia según sea necesario]

---

**Versión**: 1.0.0
**Última actualización**: Enero 2026
