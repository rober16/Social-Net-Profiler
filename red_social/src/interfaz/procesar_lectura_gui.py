import streamlit as st
from pathlib import Path
import sys
import os
import time

# Añadimos la carpeta "src" al path (sube dos niveles desde este archivo)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from multiprocessing import Pool, cpu_count
from lector import leer_en_lotes
from procesador import procesar_lote, fusionar
from exportador import exportar_metricas, exportar_ranking


st.title("Leer y Procesar Archivo")

# Botón para iniciar procesamiento
btn_generar = st.button("Procesar metricas")

# Ruta del archivo
ruta_archivo = Path("data/datos_red_social.txt")

# Estado en session_state
if "proc_count" not in st.session_state:
    st.session_state.proc_count = 0
if "processing" not in st.session_state:
    st.session_state.processing = False

def reset_estado():
    st.session_state.proc_count = 0
    st.session_state.processing = False

def procesar_informacion(ruta: Path):
    """
    Procesa lotes en paralelo. Ahora la barra de progreso refleja el porcentaje
    real basado en el número total de lotes a procesar.
    """
    resultados = {}
    st.session_state.processing = True
    st.session_state.proc_count = 0

    # Elementos de UI
    progress_bar = st.progress(0)
    status_text = st.empty()          # texto de estado (lotes)
    percent_text = st.empty()         # texto del porcentaje
    start = time.time()
    try:
        # Materializamos los lotes para conocer el total
        # ADVERTENCIA: si los lotes son realmente enormes y no entra en memoria,
        # esta estrategia consume memoria. En ese caso habría que contar previamente
        # sin cargar todo o adaptar leer_en_lotes para devolver un conteo.
        batches = list(leer_en_lotes(ruta))
        total_batches = len(batches)

        if total_batches == 0:
            st.warning("No se encontraron lotes para procesar.")
            reset_estado()
            return

        # Pool y procesamiento, ahora iterando sobre la lista materializada
        with Pool(cpu_count()) as pool:
            for parcial in pool.imap(procesar_lote, batches):
                # Fusionamos resultado parcial
                fusionar(resultados, parcial)

                # Actualizamos contador y UI
                st.session_state.proc_count += 1
                count = st.session_state.proc_count
                status_text.text(f"Procesados {count} / {total_batches} lotes")

                # Calculamos porcentaje (0..100)
                porcentaje = int((count / total_batches) * 100)
                # Aseguramos límites
                if porcentaje < 0:
                    porcentaje = 0
                if porcentaje > 100:
                    porcentaje = 100

                progress_bar.progress(porcentaje)
                percent_text.text(f"{porcentaje}% completado")

                # Pequeña pausa opcional para suavizar UI (descomentar si querés)
                # time.sleep(0.005)

        # Nos aseguramos de mostrar 100% al terminar
        progress_bar.progress(100)

        # Exportamos resultados (fase final)
        with st.spinner("Exportando resultados..."):
            exportar_metricas(resultados, "resultados\\metricas_usuarios.csv")
            exportar_ranking(resultados, "resultados\\ranking_top10.csv")

        end = time.time() - start
        st.success(f"Resultados exportados correctamente en {end:.2f}s.")
    except Exception as e:
        st.error(f"Ocurrió un error durante el procesamiento: {e}")
    finally:
        # Reseteamos el estado para la próxima corrida
        reset_estado()

# Lógica principal que se ejecuta cuando se pulsa el botón
if btn_generar:
    if not ruta_archivo.is_file():
        st.error(f"El archivo '{ruta_archivo.name}' no existe.")
    else:
        st.info("Iniciando procesamiento")
        procesar_informacion(ruta_archivo)