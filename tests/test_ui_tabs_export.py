"""Tests del tab de exportación."""


import pandas as pd

from src.ui.tabs.export import _df_a_csv


class TestDfACsv:
    def test_dataframe_simple(self):
        df = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
        csv = _df_a_csv(df)
        assert "a,b" in csv
        assert "1,x" in csv
        assert "2,y" in csv

    def test_indices_no_incluidos(self):
        df = pd.DataFrame({"a": [1, 2, 3]})
        csv = _df_a_csv(df)
        lineas = csv.strip().split("\n")
        assert len(lineas) == 4  # header + 3 filas
        assert lineas[0] == "a"
        # No debe haber una columna de índice (primer campo no es "0")
        assert lineas[1] == "1"

    def test_valores_flotantes(self):
        df = pd.DataFrame({"n": [0.123456789]})
        csv = _df_a_csv(df)
        assert "0.123456789" in csv

    def test_con_nan(self):
        df = pd.DataFrame({"a": [1.0, None, 3.0]})
        csv = _df_a_csv(df)
        # Los None se exportan como string vacío
        assert "1.0" in csv
        assert "3.0" in csv

    def test_unicode(self):
        df = pd.DataFrame({"descripcion": ["Gol de Messi ⚽"]})
        csv = _df_a_csv(df)
        assert "Gol de Messi" in csv


class TestEstructuraCSVs:
    def test_csv_numeros_tiene_columnas(self):
        df = pd.DataFrame({"indice": [0, 1, 2], "numero": [0.5, 0.6, 0.7]})
        csv = _df_a_csv(df)
        lineas = csv.strip().split("\n")
        assert lineas[0] == "indice,numero"
        assert len(lineas) == 4

    def test_csv_pruebas_tiene_columnas(self):
        df = pd.DataFrame({
            "prueba": ["Promedios"],
            "resultado": ["PASA"],
            "estadistico": [1.5],
            "valor_p": [0.82],
            "alpha": [0.05],
        })
        csv = _df_a_csv(df)
        assert "prueba" in csv.split("\n")[0]
        assert "valor_p" in csv.split("\n")[0]

    def test_csv_eventos_tiene_columnas(self):
        df = pd.DataFrame({
            "minuto": [23],
            "equipo": ["local"],
            "tipo": ["gol"],
            "descripcion": ["Gol de Messi"],
            "marcador": ["1-0"],
        })
        csv = _df_a_csv(df)
        assert "minuto,equipo,tipo" in csv
        assert "23,local,gol" in csv
