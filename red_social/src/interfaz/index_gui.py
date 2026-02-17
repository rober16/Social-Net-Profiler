import streamlit as st

st.title("Análisis de Redes Sociales")

pages = {
    "Menu": [
        st.Page("generar_archivo_gui.py", title="Generar Archivo"),
        st.Page("procesar_lectura_gui.py", title="Leer y Procesar"),
        st.Page("ver_resultados_gui.py", title="Visualizar Resultados"),
    ]
}

pg = st.navigation(pages)
pg.run()