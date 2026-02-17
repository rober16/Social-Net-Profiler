# src/interfaz/generar_archivo_guy.py
import streamlit as st
import sys
import os

# Añadimos la carpeta "src" al path (sube un nivel desde este archivo)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from generador import generar_archivo

st.title("Generar Archivo")
st.subheader("Se va generar un archivo .txt de mas de 1GB.")

btn_generar = st.button("Generar")
progress_bar = st.progress(0)

# Función para actualizar la barra
def _progress_cb(fraction):
    try:
        progress_bar.progress(min(max(fraction, 0.0), 1.0))
    except Exception:
        # evitar que errores de UI rompan la generación
        pass

if btn_generar:
    # Opcional: parámetros a pasar (puedes exponer en UI)
    nombre = "data/datos_red_social.txt"
    num_lineas = 6_000_000
    buffer_size = 60_000

    st.info(f"Generando archivo '{nombre}' con {num_lineas:,} líneas...")
    try:
        stats = generar_archivo(progress_callback=_progress_cb,
                                nombre_archivo=nombre,
                                num_lineas=num_lineas,
                                buffer_size=buffer_size)
        st.success("Archivo generado exitosamente")
        st.write(f"Tiempo: {stats['elapsed']:.2f} s")
        st.write(f"Tamaño del archivo: {stats['size_bytes'] / (1024 * 1024):.2f} MB")
    except Exception as e:
        st.error(f"Error al generar el archivo: {e}")
