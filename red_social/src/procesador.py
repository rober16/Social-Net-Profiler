def procesar_lote(lote):
    resultados = {}
    for linea in lote:
        partes = linea.split('|')
        if len(partes) != 4:
            continue

        uid = int(partes[0])
        likes = set(partes[1].split(',')) if partes[1] else set()
        comments = set(partes[2].split(',')) if partes[2] else set()
        shares = set(partes[3].split(',')) if partes[3] else set()

        total = len(likes) + len(comments) + len(shares)
        tipo = max(
            [('like', len(likes)), ('comentario', len(comments)),
             ('compartido', len(shares))],
            key=lambda x: x[1]
        )[0]

        resultados[uid] = {
            'total': total,
            'likes': len(likes),
            'comentarios': len(comments),
            'compartidos': len(shares),
            'mas_frecuente': tipo
        }
    return resultados


def fusionar(resultados, parcial):
    for uid, datos in parcial.items():
        if uid not in resultados:
            resultados[uid] = datos
        else:
            for clave in ['total', 'likes', 'comentarios', 'compartidos']:
                resultados[uid][clave] += datos[clave]
            frecs = {
                'like': resultados[uid]['likes'],
                'comentario': resultados[uid]['comentarios'],
                'compartido': resultados[uid]['compartidos']
            }
            resultados[uid]['mas_frecuente'] = max(frecs, key=frecs.get)
