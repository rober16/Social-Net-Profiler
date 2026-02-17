import csv


def exportar_metricas(dic, archivo):
    with open(archivo, 'w', newline='') as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                'User_ID',
                'Total_Interactions',
                'Most_Frequent_Interaction'])
        writer.writeheader()
        for uid, d in dic.items():
            writer.writerow({
                'User_ID': uid,
                'Total_Interactions': d['total'],
                'Most_Frequent_Interaction': d['mas_frecuente']
            })


def exportar_ranking(dic, archivo, top_n=10):
    top = sorted(
        dic.items(),
        key=lambda x: x[1]['total'],
        reverse=True)[
        :top_n]
    with open(archivo, 'w', newline='') as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                'User_ID',
                'Total_Interactions',
                'Likes_%',
                'Comments_%',
                'Shares_%'])
        writer.writeheader()
        for uid, d in top:
            total = d['total']
            writer.writerow({
                'User_ID': uid,
                'Total_Interactions': total,
                'Likes_%': round(d['likes'] / total * 100, 2),
                'Comments_%': round(d['comentarios'] / total * 100, 2),
                'Shares_%': round(d['compartidos'] / total * 100, 2)
            })
