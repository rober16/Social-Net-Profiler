def leer_en_lotes(nombre_archivo, batch_size=50000):
    """Generador que lee un archivo en bloques de líneas."""
    with open(nombre_archivo, 'r', buffering=1024 * 1024) as archivo:
        next(archivo)  # Saltar la cabecera
        lote = []
        for linea in archivo:
            lote.append(linea.strip())
            if len(lote) >= batch_size:
                yield lote
                lote = []
        if lote:
            yield lote
