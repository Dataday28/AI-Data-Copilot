# pyrefly: ignore [missing-import]
from rag.retriever import retrieve_context
from rag.indexer import index_knowledge_base
from database.schema_reader import save_schema_markdown
from database.schema_reader import get_database_schema
from database.connection import test_connection
import streamlit as st
import pandas as pd

import sys
from pathlib import Path

raiz_proyecto = Path(__file__).resolve().parent.parent

if str(raiz_proyecto) not in sys.path:
    sys.path.append(str(raiz_proyecto))

from graph.workflow_streamlit import build_streamlit_workflow
from models.state import AgentState
from ui.streamlit_helpers import execute_approved_sql


st.set_page_config(
    page_title="AI Data Copilot",
    page_icon="🤖",
    layout="wide"
)


            

st.markdown(
    """
    <style>
        :root {
            --surface-soft: #f7f8fb;
            --border: #dde3ea;
            --text: #182230;
            --muted: #5b6573;
            --accent: #2563eb;
            --accent-soft: #dbeafe;
            --warning-soft: #fff7ed;
        }

        [data-testid="stAppViewContainer"] > .main {
            padding-top: 1.2rem;
        }

        .block-container {
            max-width: 1180px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .hero {
            padding: 1.5rem 1.6rem;
            border-radius: 8px;
            margin-bottom: 1.2rem;
        }

        .section-label {
            color: var(--muted);
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0;
            text-transform: uppercase;
            margin: 0 0 0.45rem 0;
        }

        .stTextArea textarea {
            min-height: 128px;
            border-radius: 8px;
            border-color: var(--border);
            background: rgba(255, 255, 255, 0.96);
        }

        .stTextArea textarea:focus {
            border-color: var(--accent);
            box-shadow: 0 0 0 1px var(--accent);
        }

        .stButton > button {
            min-height: 2.7rem;
            border-radius: 8px;
            font-weight: 600;
            border: 1px solid var(--border);
        }

        div[data-testid="stAlert"] {
            border-radius: 8px;
            border: 1px solid #fed7aa;
            background: var(--warning-soft);
        }

        div[data-testid="stCodeBlock"],
        div[data-testid="stJson"] {
            border-radius: 8px;
        }

        div[data-testid="stDataFrame"] {
            border-radius: 8px;
            overflow: hidden;
        }

        h2, h3 {
            color: var(--text);
            letter-spacing: 0;
        }

        hr {
            margin: 1.6rem 0 1.2rem;
        }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <section class="hero">
        <h1>AI Data Copilot</h1>
        <p>Consulta tus datos, revisa la validación y obtén resultados en un flujo claro.</p>
    </section>
    """,
    unsafe_allow_html=True
)

tab_copilot, tab_database, tab_rag = st.tabs([
    "Copiloto",
    "Base de datos",
    "RAG / ChromaDB"
])

with tab_database:
    st.header("Base de datos")
    st.write("Desde aquí puedes interactuar con la base de datos.")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Probar conexión"):
            try:
                test_connection()
                st.success("Conexión exitosa con la base de datos.")
            except Exception as error:
                st.error("Error al conectar con la base de datos.")
                st.exception(error)

    with col2:
        if st.button("Leer schema"):
            try:
                schema = get_database_schema()

                st.success("Schema leído correctamente.")
                st.write(f"Motor: `{schema['database_type']}`")
                st.write(f"Tablas encontradas: `{len(schema['tables'])}`")

                for table in schema["tables"]:
                    st.write(f"- `{table['table_name']}`")

            except Exception as error:
                st.error("Error al leer el schema.")
                st.exception(error)

    st.divider()

    if st.button("Exportar schema a Markdown"):
        try:
            path = save_schema_markdown()
            st.success(f"Schema exportado correctamente en: `{path}`")

            with open(path, "r", encoding="utf-8") as file:
                markdown = file.read()

            with st.expander("Ver schema.md"):
                st.markdown(markdown)

        except Exception as error:
            st.error("Error al exportar schema.")
            st.exception(error)
            

with tab_rag:
    st.header("RAG / ChromaDB")

    st.write("Desde aquí puedes indexar el schema y documentos de conocimiento en ChromaDB.")

    if st.button("Indexar knowledge base"):
        try:
            count = index_knowledge_base()
            st.success(f"Knowledge base indexada correctamente. Chunks creados: {count}")
        except Exception as error:
            st.error("Error al indexar la knowledge base.")
            st.exception(error)

    st.divider()

    st.write("Desde aquí puedes probar el retrieval de documentos indexados.")

    question = st.text_input("Pregunta para el retriever:")

    if st.button("Recuperar contexto"):
        try:
            context = retrieve_context(question)

            st.success("Contexto recuperado correctamente.")
            st.code(context, language="markdown")

        except Exception as error:
            st.error("Error al recuperar contexto.")
            st.exception(error)

with tab_copilot:
    st.header("Copiloto")
    st.write("Desde aquí puedes interactuar con el copiloto.")


    if "pending_state" not in st.session_state:
        st.session_state.pending_state = None

    if "last_result" not in st.session_state:
        st.session_state.last_result = None


    question = st.chat_input("Pregunta sobre tus datos:")

    if question:

        workflow = build_streamlit_workflow()
        state = AgentState(question=question)

        result = workflow.invoke(state)

        if isinstance(result, dict):
            validation = result.get("validation")
            risk = validation.get("risk") if validation else None
        else:
            validation = result.validation
            risk = validation.get("risk") if validation else None

        if risk == "high" or risk == "medium":
            st.session_state.pending_state = result
            st.session_state.last_result = None
        else:
            st.session_state.last_result = result
            st.session_state.pending_state = None
            

    pending = st.session_state.pending_state

    if pending:
        sql = pending["sql"] if isinstance(pending, dict) else pending.sql
        validation = pending["validation"] if isinstance(pending, dict) else pending.validation

        st.warning("⚠️ Esta consulta requiere aprobación humana antes de ejecutarse.")

        st.subheader("SQL pendiente")
        st.code(sql, language="sql")

        st.subheader("Validación")
        st.json(validation)

        col1, col2 = st.columns(2)

        with col1:
            if st.button("✅ Aprobar y ejecutar"):
                approved_result = execute_approved_sql(pending)
                st.session_state.last_result = approved_result
                st.session_state.pending_state = None
                st.rerun()

        with col2:
            if st.button("❌ Rechazar"):
                st.session_state.pending_state = None
                st.session_state.last_result = None
                st.info("Consulta rechazada por el usuario.")
                st.rerun()
                
    result = st.session_state.last_result

    if result:
        sql = result["sql"] if isinstance(result, dict) else result.sql
        validation = result["validation"] if isinstance(result, dict) else result.validation
        data = result["result"] if isinstance(result, dict) else result.result
        analysis = result["analysis"] if isinstance(result, dict) else result.analysis
        chart_path = result.get("chart_path") if isinstance(result, dict) else result.chart_path

        st.subheader("SQL generado")
        st.code(sql, language="sql")

        st.subheader("Validación")
        st.json(validation)

        if data:
            st.subheader("Resultados")
            st.dataframe(pd.DataFrame(data), use_container_width=True)

        if analysis:
            st.subheader("Análisis inteligente")
            st.write(analysis)

        if chart_path:
            st.subheader("Visualización")
            st.image(chart_path)