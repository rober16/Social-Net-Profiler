# main.py
import cProfile
from pathlib import Path
from multiprocessing import Pool, cpu_count
from lector import leer_en_lotes
from procesador import procesar_lote, fusionar
from exportador import exportar_metricas, exportar_ranking
from generador import generar_archivo
import time

def ejecutar(nombre_archivo):
    start = time.time()
    print("Procesando metricas")
    resultados = {}
    with Pool(cpu_count()) as pool:
        for parcial in pool.imap(procesar_lote, leer_en_lotes(nombre_archivo)):
            fusionar(resultados, parcial)

    exportar_metricas(resultados, "resultados\\metricas_usuarios.csv")
    exportar_ranking(resultados, "resultados\\ranking_top10.csv")
    end = time.time()
    print(f"✅ Resultados exportados correctamente en {end - start:.2f} segundos.")

def main():
    # generar archivo sin UI; si quieres bajar num_lineas para pruebas locales, cámbialo aquí
    print("Generando archivo (modo CLI)...")
    stats = generar_archivo(nombre_archivo="data/datos_red_social.txt",
                            num_lineas=6_000_000,
                            buffer_size=60_000)
    print(f"Generación terminada en {stats['elapsed']:.2f}s, tamaño {stats['size_bytes'] / (1024*1024):.2f} MB")
    ejecutar("data/datos_red_social.txt")

if __name__ == "__main__":
    #prof_path = Path("profiling/main.prof")
    #prof_path.parent.mkdir(parents=True, exist_ok=True)

    #prof = cProfile.Profile()
    #prof.enable()

    main()

    #prof.disable()
    #prof.dump_stats(str(prof_path))
    #print(f"Perfil guardado en {prof_path}")