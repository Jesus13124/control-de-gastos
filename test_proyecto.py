import unittest
from unittest.mock import patch, mock_open
import json
import tempfile
import os
from proyecto1 import RUTA_GASTOS_JSON


# Importamos las funciones que queremos auditar desde tu programa principal
from proyecto1 import ver_total, ver_total_por_categoria, buscar_gastos, cargar_datos, guardar_datos

class TestControlGastos(unittest.TestCase):

    def setUp(self):
        """Se ejecuta antes de cada prueba. Configura datos simulados de control."""
        self.gastos_prueba = [
            {"concepto": "Supermercado", "monto": 1500.0, "categoria": "Comida", "fecha_inicial": "2026-10-01 10:00"},
            {"concepto": "Gasolina", "monto": 500.0, "categoria": "Transporte", "fecha_inicial": "2026-10-02 11:00"},
            {"concepto": "Restaurante", "monto": 300.0, "categoria": "Comida", "fecha_inicial": "2026-10-05 15:00"},
            {"concepto": "Consulta Médica", "monto": 800.0, "categoria": "Salud", "fecha_inicial": "2026-10-10 16:00"}
        ]

    def test_ver_total_calculo_correcto(self):
        """Prueba que la suma global de todos los montos sea exacta."""
        # La suma manual de los datos de prueba da 3100.0
        resultado = ver_total(self.gastos_prueba)
        self.assertEqual(resultado, 3100.0)

    def test_ver_total_lista_vacia(self):
        """Prueba que el total sea 0 si no hay gastos registrados."""
        resultado = ver_total([])
        self.assertEqual(resultado, 0.0)

    def test_ver_total_por_categoria(self):
        """Prueba que agrupe y sume correctamente una categoría específica."""
        # 'Comida' tiene 1500 + 300 = 1800
        total_comida = ver_total_por_categoria(self.gastos_prueba, "Comida")
        self.assertEqual(total_comida, 1800.0)
        
        # 'Vivienda' no existe en la lista de prueba, debe dar 0
        total_vivienda = ver_total_por_categoria(self.gastos_prueba, "Vivienda")
        self.assertEqual(total_vivienda, 0.0)

    def test_buscar_gastos_coincidencia(self):
        """Prueba que el buscador de texto funcione de forma insensible a mayúsculas."""
        # Buscamos "super", debería encontrar 1 coincidencia
        resultados = buscar_gastos(self.gastos_prueba, "super")
        self.assertEqual(len(resultados), 1)
        self.assertEqual(resultados[0]["concepto"], "Supermercado")

        # Buscamos algo inexistente
        resultados_vacios = buscar_gastos(self.gastos_prueba, "cine")
        self.assertEqual(len(resultados_vacios), 0)

    @patch("builtins.open", new_callable=mock_open, read_data='[{"concepto": "Simulado", "monto": 100}]')
    def test_cargar_datos_exitoso(self, mock_file):
        """Prueba profesional: Simula la lectura del JSON sin tocar el disco duro real."""
        resultado = cargar_datos()
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0]["concepto"], "Simulado")
        # Verifica que la función intentó abrir el archivo correcto
        mock_file.assert_any_call(RUTA_GASTOS_JSON, "r", encoding="utf-8")

    @patch("builtins.open", new_callable=mock_open, read_data='{"concepto": "Incompleto", "monto":')
        
    def test_cargar_datos_json_mal_formado(self, mock_file):
        """Prueba que el programa no colapse y regrese una lista vacía si el JSON está corrupto."""
        # Al intentar leer texto que no cumple el formato JSON, saltará una excepción interna.
        # Tu función cargar_datos() debe atraparla con el 'except Exception' y regresar []
        resultado = cargar_datos()
        
        # Verificamos que el sistema manejó el error regresando una lista vacía limpia
        self.assertEqual(resultado, [])
        
        # Confirmamos que intentó abrir el archivo a pesar de estar dañado
        mock_file.assert_any_call(RUTA_GASTOS_JSON, "r", encoding="utf-8")

    def test_recuperar_json_dañado_desde_respaldo(self):
        with tempfile.TemporaryDirectory() as carpeta:
            #aqui crearemos los archivos temporales
            ruta_principal = os.path.join(carpeta, "gastos.json")
            ruta_respaldo = ruta_principal + ".bak"

            

            gasto_prueba = [{
                "concepto": "Comida",
                "monto": 100,
                "categoria": "Comida",
                "fecha_inicial": "2026-11-04 20:00",
                "fecha_modificacion": "2026-11-04 20:00"
                }]

            with open(ruta_principal, "w", encoding="utf-8") as archivo:
                archivo.write('{"concepto": "Comida", "monto":')

            with open(ruta_respaldo, "w", encoding="utf-8") as archivo:
                json.dump(gasto_prueba, archivo) 

            with patch("proyecto1.RUTA_GASTOS_JSON", ruta_principal), \
                patch("proyecto1.RUTA_RESPALDO_BAK", ruta_respaldo):
            
                resultado = cargar_datos()
            
            self.assertEqual(resultado, gasto_prueba)
            
            with open(ruta_principal, "r", encoding="utf-8") as archivo:
                datos_restaurados = json.load(archivo)
            
            self.assertEqual(datos_restaurados, gasto_prueba)

    def test_recuperar_json_vacio_desde_respaldo(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta_principal = os.path.join(carpeta, "gastos.json") 
            ruta_respaldo = ruta_principal + ".bak"

            gasto_prueba = [{
                "concepto": "Comida",
                "monto": 100,
                "categoria": "Comida",
                "fecha_inicial": "2026-11-04 20:00",
                "fecha_modificacion": "2026-11-04 20:00"
            }]

            # Crear el archivo principal vacío
            with open(ruta_principal, "w", encoding="utf-8") as archivo:
                pass

            # Crear el respaldo válido
            with open(ruta_respaldo, "w", encoding="utf-8") as archivo:
                json.dump(gasto_prueba, archivo) 
       
            with patch("proyecto1.RUTA_GASTOS_JSON", ruta_principal), \
                 patch("proyecto1.RUTA_RESPALDO_BAK", ruta_respaldo):
            
                 resultado = cargar_datos()
            
            self.assertEqual(resultado, gasto_prueba)
            
            with open(ruta_principal, "r", encoding="utf-8") as archivo:
                datos_restaurados = json.load(archivo)
            
            self.assertEqual(datos_restaurados, gasto_prueba)

    def test_json_dañado_sin_respaldo(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta_principal = os.path.join(carpeta, "gastos.json")
            ruta_respaldo = ruta_principal + ".bank"
            #Crear el artchivo principal con JSON dañado
            with open(ruta_principal, "w", encoding="utf-8") as archivo:
                archivo.write('{"concepto": "comida", "monto"}')

            # Usar las rutas temporales en lugar de los archivos reales 
            with patch("proyecto1.RUTA_GASTOS_JSON", ruta_principal), \
                 patch("proyecto1.RUTA_RESPALDO_BAK", ruta_respaldo):

                resultado = cargar_datos()

            #comprobar que devuelve una lista vacia
            self.assertEqual(resultado, [])  

    def test_json_principal_y_respaldo_dañados(self):
         with tempfile.TemporaryDirectory() as carpeta:
                ruta_principal = os.path.join(carpeta, "gastos.json")
                ruta_respaldo = ruta_principal + ".bank" 

                #crear el archivo principal dañado 
                with open(ruta_principal, "w", encoding="utf-8") as archivo:
                    archivo.write('{"concepto": "Comida", "monto"}')

                #crear el respaldo tambien dañado 
                with open(ruta_respaldo, "w", encoding="utf-8") as archivo:
                    archivo.write('{"concepto": "Transporte", "monto"}')

                with patch("proyecto1.RUTA_GASTOS_JSON", ruta_principal), \
                     patch("proyecto1.RUTA_RESPALDO_BAK", ruta_respaldo):
                
                     resultado = cargar_datos()
                
                #comprobar que devuelve una lista vacia
                self.assertEqual(resultado, [])  

    def test_guardar_datos_crea_respaldo(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta_principal = os.path.join(carpeta, "gastos.json")
            ruta_respaldo = ruta_principal + ".bank" 

            #Datos que ya existen en el archivo principal
            gastos_iniciales = [{
                "concepto": "Comida",
                "monto": 100,
                "categoria": "Comida"
            }]

            #Nuevos datos que queremos guardar
            gastos_nuevos = gastos_iniciales + [{
                "concepto": "Gasolina",
                "monto": 200,
                "categoria": "Transporte"
            }]

            #crear el archivo principal con los gastos iniciales 
            with open(ruta_principal, "w", encoding="utf-8") as archivo:
                json.dump(gastos_iniciales, archivo)

            with patch("proyecto1.RUTA_GASTOS_JSON", ruta_principal), \
                 patch("proyecto1.RUTA_RESPALDO_BAK", ruta_respaldo):

                 guardar_datos(gastos_nuevos)

            #comprobar el contenido del respaldo
            with open(ruta_respaldo, "r", encoding="utf-8") as archivo:
                datos_respaldo = json.load(archivo)

            self.assertEqual(datos_respaldo, gastos_iniciales)

            #comprobar el contenido del archivo principal 
            with open(ruta_principal, "r", encoding="utf-8") as archivo:
                datos_principales = json.load(archivo)

    
            self.assertEqual(datos_principales, gastos_nuevos)

    def test_no_sobrescribir_respaldo_valido(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta_principal = os.path.join(carpeta, "gastos.json")
            ruta_respaldo = ruta_principal + ".bak"

            #Datos del respaldo que queremos proteger 
            gastos_respaldo = [{
                "concepto": "Gasolina",
                "monto": 200,
                "Categoria": "Comida"
            }]
            # Nuevos gastos que intentaremos guardar
            gastos_nuevos = [{
                            "concepto": "Gasolina",
                            "monto": 200,
                            "Categoria": "Transporte"
                        }]

            #Crear el archivo principal dañado
            with open(ruta_principal, "w", encoding="utf-8") as archivo:
                 archivo.write('{"Concepto": "Comida", "monto": }')

            #Crear el respaldo valido
            with open(ruta_respaldo, "w", encoding="utf-8") as archivo:
                json.dump(gastos_respaldo, archivo)    

    
            with patch("proyecto1.RUTA_GASTOS_JSON", ruta_principal), \
                 patch("proyecto1.RUTA_RESPALDO_BAK", ruta_respaldo):

                 guardar_datos(gastos_nuevos)

            #Comprobar que el respaldo conserva los datos oroginales 
            with open(ruta_respaldo, "r", encoding="utf-8") as archivo:
                 datos_respaldo = json.load(archivo)

            self.assertEqual(datos_respaldo, gastos_respaldo)

            #Comprobar que el respaldo contiene los nuevos gastos
            with open(ruta_principal, "r", encoding="utf-8") as archivo:
                 datos_principales = json.load(archivo)

            self.assertEqual(datos_principales, gastos_nuevos)


if __name__ == "__main__":
    unittest.main()
