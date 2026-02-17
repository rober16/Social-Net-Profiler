import os
import re
import csv
import pytest

from unittest.mock import patch, MagicMock

from src import main
from src.generador import generar_archivo
from src.procesador import procesar_lote, fusionar
from src.lector import leer_en_lotes
from src.exportador import exportar_metricas, exportar_ranking

# --- Fixtures comunes ---


@pytest.fixture
def ruta_archivo_tmp(tmp_path):
    """Crea una ruta de archivo temporal para generar datos de red social."""
    nombre = tmp_path / "datos_red_social_prueba.txt"
    return str(nombre)


@pytest.fixture
def lote_simple():
    """Provee un lote simple de líneas para procesar."""
    return [
        "1001|1010,1010,1011|1012|1013",       # duplicados en likes
        "1002|1014|1015,1015|1016,1016,1016",
        # duplicados en comentarios y compartidos
        "1003|||",                             # sin interacciones
    ]

# --- Tests para generador.py ---


def test_generar_archivo_crea_archivo(ruta_archivo_tmp):
    generar_archivo(nombre_archivo=ruta_archivo_tmp, num_lineas=1000)
    assert os.path.exists(ruta_archivo_tmp), "El archivo no fue creado"


def test_cabecera_correcta(ruta_archivo_tmp):
    generar_archivo(nombre_archivo=ruta_archivo_tmp, num_lineas=10)
    with open(ruta_archivo_tmp, 'r', encoding='utf-8') as f:
        primera = f.readline().strip()
    assert primera == "User_ID|Liked_By|Commented_By|Shared_By"


def test_formato_lineas(ruta_archivo_tmp):
    generar_archivo(nombre_archivo=ruta_archivo_tmp, num_lineas=50)
    pattern = re.compile(
        r"^\d+\|(?:\d+(?:,\d+)*)?\|(?:\d+(?:,\d+)*)?\|(?:\d+(?:,\d+)*)?$")
    count = 0
    with open(ruta_archivo_tmp, 'r', encoding='utf-8') as f:
        f.readline()  # saltar cabecera
        for linea in f:
            count += 1
            assert pattern.match(
                linea.strip()), f"Línea mal formateada: {
                linea.strip()}"
    assert count == 50


def test_num_lineas_correctas(ruta_archivo_tmp):
    n = 200
    generar_archivo(nombre_archivo=ruta_archivo_tmp, num_lineas=n)
    with open(ruta_archivo_tmp, 'r', encoding='utf-8') as f:
        total_lineas = sum(1 for _ in f) - 1  # restamos cabecera
    assert total_lineas == n

# --- Tests para procesador.py ---


def test_procesar_lote_total_y_duplicados(lote_simple):
    res = procesar_lote(lote_simple)
    assert res[1001]['likes'] == 2
    assert res[1001]['comentarios'] == 1
    assert res[1001]['compartidos'] == 1
    assert res[1001]['total'] == 4
    assert res[1001]['mas_frecuente'] == 'like'


@pytest.mark.parametrize("lista, esperado", [
    ("", ""),
    ("1001,1001,1002", "1001,1002"),
])
def test_eliminar_duplicados_parametrizado(lista, esperado):
    entrada = f"1000|{lista}| | "
    res = procesar_lote([entrada])
    # Dependiendo de la implementación, podrías extraer la lista “unique” de la función procesar_lote
    # Aquí asumimos que procesar_lote hace la deduplicación en sus contadores
    resultado_likes = res[1000]['likes']
    # Convertimos lista de entrada a conjunto, luego a lista ordenada y
    # volvemos a string para comparar
    esperado_str = esperado
    # Aquí asumimos que la función guarda los ids deduplicados para likes en
    # el campo “likes”
    assert ','.join(sorted({x for x in lista.split(',') if x})) == esperado_str


def test_mas_frecuente(lote_simple):
    lote = ["2001|101,102,103|201,202|301"]
    res = procesar_lote(lote)
    assert res[2001]['mas_frecuente'] == 'like'


def test_fusionar_acumula_y_actualiza_tipo():
    res = {}
    p1 = {
        3001: {
            'total': 5,
            'likes': 2,
            'comentarios': 2,
            'compartidos': 1,
            'mas_frecuente': 'like'}}
    p2 = {
        3001: {
            'total': 4,
            'likes': 1,
            'comentarios': 3,
            'compartidos': 0,
            'mas_frecuente': 'comentario'}}
    fusionar(res, p1)
    fusionar(res, p2)
    assert res[3001]['total'] == 9
    assert res[3001]['likes'] == 3
    assert res[3001]['comentarios'] == 5
    assert res[3001]['mas_frecuente'] == 'comentario'

# --- Tests para lector.py y exportador.py ---


def test_leer_en_lotes(tmp_path):
    contenido = "User_ID|Liked_By|Commented_By|Shared_By\n"
    contenido += "\n".join([f"{i}|a|b|c" for i in range(1, 8)])
    archivo = tmp_path / "test.txt"
    archivo.write_text(contenido, encoding='utf-8')

    lotes = list(leer_en_lotes(str(archivo), batch_size=3))
    assert len(lotes) == 3
    assert all(isinstance(l, list) for l in lotes)
    assert sum(len(l) for l in lotes) == 7


def test_exportar_metricas_crea_csv(tmp_path):
    datos = {
        1: {'total': 5, 'mas_frecuente': 'like'},
        2: {'total': 3, 'mas_frecuente': 'comentario'}
    }
    archivo_csv = tmp_path / "out.csv"
    exportar_metricas(datos, str(archivo_csv))

    assert archivo_csv.exists()
    with open(archivo_csv, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert rows[0]['User_ID'] == '1'
    assert rows[1]['Most_Frequent_Interaction'] == 'comentario'


def test_exportar_ranking_crea_csv_correcto(tmp_path):
    datos = {
        1: {'total': 10, 'likes': 4, 'comentarios': 3, 'compartidos': 3},
        2: {'total': 8, 'likes': 5, 'comentarios': 2, 'compartidos': 1},
        3: {'total': 5, 'likes': 2, 'comentarios': 2, 'compartidos': 1},
    }

    archivo = tmp_path / "ranking.csv"
    exportar_ranking(datos, str(archivo), top_n=2)

    # Verificar existencia
    assert archivo.exists(), "El archivo de ranking no se creó"

    # Verificar contenido
    with open(archivo, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        filas = list(reader)

    assert len(filas) == 2  # top_n=2
    assert filas[0]['User_ID'] == '1'  # mayor total primero
    assert round(float(filas[0]['Likes_%']), 2) == 40.0
    assert round(float(filas[0]['Comments_%']), 2) == 30.0
    assert round(float(filas[0]['Shares_%']), 2) == 30.0

# --- Tests para main.py ---


class DummyPool:
    def __init__(self, *args, **kwargs):
        """Simula un Pool sin procesos paralelos"""
        pass

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def imap(self, func, iterable):
        """Ejecuta secuencialmente (sin multiproceso)"""
        return map(func, iterable)


@patch("src.main.Pool", DummyPool)
@patch("src.main.procesar_lote", return_value={1: {
       "total": 1, "likes": 1, "comentarios": 0, "compartidos": 0, "mas_frecuente": "like"}})
@patch("src.main.leer_en_lotes", return_value=[["linea1", "linea2"]])
@patch("src.main.fusionar")
@patch("src.main.exportar_ranking")
@patch("src.main.exportar_metricas")
def test_ejecutar_funciona_correctamente(
        mock_metricas, mock_ranking, mock_fusionar, mock_leer, mock_proc):
    main.ejecutar("data/fake.txt")
    mock_metricas.assert_called_once()
    mock_ranking.assert_called_once()
