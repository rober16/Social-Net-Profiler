import streamlit as st
from pathlib import Path
import pandas as pd
import plotly.express as px

st.subheader("Usted podrá visualizar los resultados obtenidos en la sección [Leer y Procesar]")

# --------------------------
# SESIÓN
# --------------------------
if "archivo_metricas" not in st.session_state:
    st.session_state.archivo_metricas = None

if "archivo_ranking" not in st.session_state:
    st.session_state.archivo_ranking = None

# --------------------------
# RUTAS BASE DEL PROYECTO
# --------------------------
carpeta_base = Path(__file__).resolve().parents[2]
carpeta_resultados = carpeta_base / "resultados"
carpeta_resultados.mkdir(exist_ok=True)

archivo_metricas_default = carpeta_resultados / "metricas_usuarios.csv"
archivo_ranking_default = carpeta_resultados / "ranking_top10.csv"

# --------------------------
# GUARDAR ARCHIVO SUBIDO
# Siempre guardamos con nombre fijo
# --------------------------
def guardar_archivo(uploaded, nombre_destino):
    ruta_destino = carpeta_resultados / nombre_destino

    with open(ruta_destino, "wb") as f:
        f.write(uploaded.getbuffer())

    return ruta_destino

# --------------------------
# DETECTAR ARCHIVOS EXISTENTES
# --------------------------
def obtener_ruta_archivo(tipo):
    """
    tipo: 'metricas' o 'ranking'
    """

    if tipo == "metricas":
        # Prioridad:
        # 1) archivo subido
        # 2) archivo default ya existente
        if st.session_state.archivo_metricas:
            return st.session_state.archivo_metricas
        elif archivo_metricas_default.is_file():
            return archivo_metricas_default
        else:
            return None

    if tipo == "ranking":
        if st.session_state.archivo_ranking:
            return st.session_state.archivo_ranking
        elif archivo_ranking_default.is_file():
            return archivo_ranking_default
        else:
            return None

# ==========================================================
# PREGUNTAR SOLO POR LOS ARCHIVOS QUE FALTAN
# ==========================================================

ruta_metricas = obtener_ruta_archivo("metricas")
ruta_ranking = obtener_ruta_archivo("ranking")

# -------- METRICAS --------
if not ruta_metricas:
    st.write("### 📁 Carga de archivo Métricas")
    st.info("Debe subir su archivo CSV")
    file_metricas = st.file_uploader("Subir métricas", type=["csv"], key="uploader_metricas")

    if file_metricas:
        ruta_guardada = guardar_archivo(file_metricas, "metricas_usuarios.csv")
        st.session_state.archivo_metricas = ruta_guardada
        ruta_metricas = ruta_guardada
        st.success(f"Archivo métricas guardado correctamente")

# -------- RANKING --------
if not ruta_ranking:
    st.write("### 📁 Carga de archivo Ranking")
    st.info("Debe subir su archivo CSV")
    file_ranking = st.file_uploader("Subir ranking", type=["csv"], key="uploader_ranking")

    if file_ranking:
        ruta_guardada = guardar_archivo(file_ranking, "ranking_top10.csv")
        st.session_state.archivo_ranking = ruta_guardada
        ruta_ranking = ruta_guardada
        st.success(f"Archivo ranking guardado correctamente")

# ==========================================================
# BOTÓN PARA MOSTRAR RESULTADOS
# ==========================================================
# Habilitar solo si ambos archivos ya están disponibles
ruta_metricas = obtener_ruta_archivo("metricas")
ruta_ranking = obtener_ruta_archivo("ranking")

btn_ver = st.button(
    "Ver Resultados",
    disabled=not (ruta_metricas and ruta_ranking)
)

if btn_ver:

    tab1, tab2 = st.tabs(["📄 Métricas", "📊 Ranking TOP 10"])

    # --------------------------
    # TAB 1 -> MÉTRICAS
    # --------------------------
    with tab1:

        ruta_metricas = obtener_ruta_archivo("metricas")

        # === DF para el GRÁFICO (solo 2 columnas) ===
        df_metricas_grafico = pd.read_csv(
            ruta_metricas,
            usecols=["User_ID", "Total_Interactions"]
        )

        # === DF para la TABLA (todas las columnas) ===
        df_metricas_tabla = pd.read_csv(ruta_metricas)

        # ========== GRÁFICO ==========
        max_points = 20000

        if len(df_metricas_grafico) > max_points:
            df_sample = df_metricas_grafico.sample(max_points).sort_values("User_ID")
            st.warning(
                f"Archivo: {len(df_metricas_grafico):,} filas — se muestran {max_points:,}"
            )
        else:
            df_sample = df_metricas_grafico.sort_values("User_ID")

        fig_line = px.line(
            df_sample,
            x="User_ID",
            y="Total_Interactions",
            title="Interacciones Totales por Usuario"
        )

        fig_line.update_layout(
            xaxis_title="User ID",
            yaxis_title="Total de Interacciones",
            hovermode="x unified"
        )

        st.plotly_chart(fig_line, use_container_width=True)

        # ========== TABLA COMPLETA ==========
        with st.expander("Ver tabla de Métricas"):
            st.dataframe(df_metricas_tabla)
    
    # --------------------------
    # TAB 2 -> RANKING
    # --------------------------
    with tab2:

        ruta_ranking = obtener_ruta_archivo("ranking")

        
        st.title("Ranking de Usuarios con Interacciones")
        df_ranking = pd.read_csv(ruta_ranking)

        # Ordenar por Total_Interactions y tomar top 10
        df_top10 = df_ranking.sort_values(by="Total_Interactions", ascending=False).head(10)

        # Nueva columna textual para el eje X
        df_top10["User_Label"] = df_top10["User_ID"].astype(str)

        # Reorganizar para barras agrupadas (melt)
        df_melt = df_top10.melt(
            id_vars="User_Label",
            value_vars=["Total_Interactions", "Likes_%", "Comments_%", "Shares_%"],
            var_name="Métrica",
            value_name="Porcentaje"
        )

        # Crear gráfico de barras verticales agrupadas
        fig = px.bar(
            df_melt,
            x="User_Label",
            y="Porcentaje",
            color="Métrica",
            barmode="group",
            title="Ranking Usuarios - Métricas Comparadas",
        )

        # Forzar eje X categórico
        fig.update_xaxes(type="category", tickangle=-45)

        fig.update_xaxes(title_text="Usuarios (Ordenados de mayor a menor - TOP 10)")

        # Mostrar en Streamlit
        st.plotly_chart(fig, use_container_width=True)

        # Mostrar tabla opcionalmente
        with st.expander("Ver tabla de Ranking TOP 10"):
            st.dataframe(df_ranking)
