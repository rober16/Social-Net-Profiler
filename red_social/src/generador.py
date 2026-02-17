# src/generador_opt.py
import random
import os
import time

def generar_archivo(progress_callback=None,
                    nombre_archivo="data/datos_red_social.txt",
                    num_lineas=6_000_000,
                    buffer_size=40_000):

    start = time.time()
    try:
        os.makedirs(os.path.dirname(nombre_archivo) or ".", exist_ok=True)

        # Precomputar pool como strings → evita convertir int→str millones de veces
        pool_usuarios = [str(u) for u in range(1000, 5000)]
        pool_len = len(pool_usuarios)

        total_blocks = (num_lineas + buffer_size - 1) // buffer_size
        block_count = 0

        rng = random
        choices = rng.choices   # Micro-optimización: acceso directo a función nativa

        with open(nombre_archivo, "w", buffering=1024 * 1024) as archivo:
            archivo.write("User_ID|Liked_By|Commented_By|Shared_By\n")

            buffer = []

            for user_id in range(1001, 1001 + num_lineas):

                k_likes = rng.randint(0, 50)
                liked_by = ",".join(choices(pool_usuarios, k=k_likes))

                k_comments = rng.randint(0, 20)
                commented_by = ",".join(choices(pool_usuarios, k=k_comments))

                k_shared = rng.randint(0, 10)
                shared_by = ",".join(choices(pool_usuarios, k=k_shared))

                buffer.append(f"{user_id}|{liked_by}|{commented_by}|{shared_by}\n")

                if len(buffer) >= buffer_size:
                    archivo.writelines(buffer)
                    buffer.clear()

                    block_count += 1
                    if progress_callback:
                        progress_callback(block_count / total_blocks)

            if buffer:
                archivo.writelines(buffer)
                if progress_callback:
                    progress_callback(1.0)

        elapsed = time.time() - start
        size_bytes = os.path.getsize(nombre_archivo)
        return {"elapsed": elapsed, "size_bytes": size_bytes, "lineas": num_lineas}

    except Exception:
        raise