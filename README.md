# AI Data Copilot

AI Data Copilot es un asistente inteligente local capaz de interpretar preguntas en lenguaje natural, generar consultas SQL seguras, ejecutar consultas, analizar resultados y crear visualizaciones automáticamente.

El proyecto fue desarrollado como proyecto final para el bootcamp de Ingeniería en IA y combina múltiples conceptos modernos de AI Engineering.

Este proyecto fue dessarrollado para modelos de IA open source y ejecutables localmente, utilizando herramientas como LM Studio, LangChain, LangGraph, DSPy, ChromaDB, SQLAlchemy, Pydantic, Streamlit, Matplotlib y Pandas.

Tambien se puede usar con modelos de IA cerrados como GPT-3.5, GPT-4, Gemini, etc. para ello se debe configurar correctamente las variables de entorno y las herramientas de IA y se recomienda usar con precaucion.

En este proyecto se uso PostgreSQL como motor de base de datos principal, y qwen3-vl-4b como modelo de IA principal, junto con bge-m3 para el sistema RAG.

---

# Características principales

## Funcionalidades principales

- Generación de SQL desde lenguaje natural
- Soporte para múltiples bases de datos:
  - PostgreSQL
  - MySQL
  - SQLite
- Sistema RAG sobre schema y reglas de negocio
- Validación y guardrails para SQL
- Human In The Loop (HITL)
- Visualización automática de datos
- Selección inteligente de gráficas
- Análisis y recomendaciones automáticas
- Sistema de evaluación
- Generacion de reportes ejecutivos HTML y PDF (Solo en CLI).
- Interfaz gráfica con Streamlit
- Integración MCP
- Optimización con DSPy

---

# Arquitectura

```text
Usuario
 ↓
Streamlit UI / CLI / MCP
 ↓
Workflow LangGraph
 ↓
RAG Agent
 ↓
SQL Agent
 ↓
Validator Agent
 ↓
Flujo HITL
 ↓
Executor
 ↓
Analyst Agent
 ↓
Chart Selector Agent
 ↓
Visualización
```

---

# Tecnologías utilizadas

## IA / LLM

- LangChain
- LangGraph
- DSPy
- LM Studio
- Sentence Transformers
- BAAI/bge-m3
- qwen/qwen3-vl-4b

## Base vectorial

- ChromaDB

## Backend

- Python
- SQLAlchemy
- Pydantic

## Interfaz gráfica

- Streamlit

## Visualización

- Matplotlib
- Pandas

## Bases de datos

- PostgreSQL
- MySQL
- SQLite

---

# Estructura del proyecto

```text
app/
├── agents/
├── database/
├── graph/
├── memory/
├── models/
├── mcp_server/
├── optimization/
├── rag/
├── tools/
├── ui/
└── utils/

data/
docs/
evals/
outputs/
```

---

# Instalación

## Clonar repositorio

```bash
git clone <repository-url>
cd ai-data-copilot
```

## Crear entorno virtual

```bash
python -m venv venv
```

Activar entorno:

### Windows

```bash
venv\Scripts\activate
```

### Linux / Mac

```bash
source venv/bin/activate
```

---

# Instalar dependencias

```bash
pip install -r requirements.txt
```

---

# Variables de entorno

Crear archivo `.env`

```env
DB_TYPE=postgres

# SQLite
SQLITE_PATH=./data/database.db

# PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=postgres
POSTGRES_USER=usuario
POSTGRES_PASSWORD=password

# MySQL
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DB=ai_copilot
MYSQL_USER=root
MYSQL_PASSWORD=password

# LLM
LLM_API_KEY=lm-studio
LLM_BASE_URL=http://localhost:1234/v1
LLM_MODEL=qwen/qwen3-vl-4b
```

---

# LM Studio

Ejecutar LM Studio localmente y cargar:

- modelo de chat
- modelo de embeddings

Modelo de embeddings recomendado:

```text
BAAI/bge-m3
```

---

# Uso

Para el uso de la consola CLI se recomienda seguir en orden los pasos de abajo.

1. Conexión a la base de datos
2. Exportar el schema
3. Indexar la knowledge base
4. Generar consultas SQL.

Para el uso de la interfaz gráfica se recomienda seguir los pasos de abajo.

1. Ejecutar la interfaz gráfica
```bash
streamlit run ui/streamlit_app.py
```

2. Acceder desde:
```text
http://localhost:8501
```

3. Ir a la sección de conexión a la base de datos, probar la conexión con la base de datos y exportar el schema.
4. Ir a la sección de RAG y indexar la knowledge base.
6. Se puede ir a la sección de copiloto y generar consultas SQL.

---

# Herramientas de base de datos

## Probar conexión

```bash
python main.py db-test
```

## Exportar schema

```bash
python main.py schema-export
```

---

# Sistema RAG

## Indexar knowledge base

```bash
python main.py rag-index
```

## Probar retrieval

```bash
python main.py rag-query "ventas por mes"
```

---

# Generación SQL

```bash
python main.py ask "Top 5 clientes con más compras"
```

---

# Evaluación

```bash
python main.py evaluate
```

Resultados almacenados en:

```text
evals/results.json
```

---

# Interfaz gráfica

Ejecutar:

```bash
streamlit run ui/streamlit_app.py
```

Acceder desde:

```text
http://localhost:8501
```

---

# Docker

Construir la imagen:

```bash
docker build -t ai-data-copilot .
```

Ejecutar Streamlit pasando variables de entorno desde `.env`:

```bash
docker run --rm -it --env-file .env -p 8501:8501 ai-data-copilot
```

Acceder desde:

```text
http://localhost:8501
```

Si usas SQLite, `data/` y `chroma_db/` se pueden montar como volúmenes para conservar la base y el índice RAG:

```bash
docker run --rm -it --env-file .env -p 8501:8501 -v "$(pwd)/data:/app/data" -v "$(pwd)/chroma_db:/app/chroma_db" ai-data-copilot
```

Si el LLM o la base de datos corren en tu máquina host, dentro del contenedor `localhost` apunta al contenedor. En Docker Desktop puedes usar `host.docker.internal`, por ejemplo:

```env
LLM_BASE_URL=http://host.docker.internal:1234/v1
POSTGRES_HOST=host.docker.internal
```

---

# MCP Server

Ejecutar:

```bash
python -m mcp_server.server
```

Tools disponibles:

- get_schema
- rag_search
- sql_generate
- sql_validate
- execute_safe_sql

---

# DSPy

Ejecutar optimización:

```bash
python -m optimization.optimize_sql_agent
```

Resultados:

```text
outputs/dspy/
```

---

# Seguridad

El proyecto incluye:

- bloqueo de SQL peligroso
- validación antes de ejecución
- aprobación humana para queries riesgosas
- generación SQL basada en schema real
- logging y observabilidad

---

# Métricas de evaluación

El sistema mide:

- validez del SQL
- uso correcto de tablas
- uso correcto de columnas
- cláusulas esperadas
- ausencia de keywords peligrosas

---

# Mejoras futuras

- Dashboards automáticos
- Más tipos de gráficas
- Autenticación
- Deployment remoto
- Fine-tuning
- Optimización avanzada con DSPy

---

# Licencia

Proyecto educativo.
