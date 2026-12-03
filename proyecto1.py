import json  
import os
import shutil
from datetime import datetime

from grafica import mostrar_grafica_categorias, mostrar_grafica_mensual

#Obtiene la ruta absulota de la carpeta donde esta guardado este archivo de python
CARPETA_PROYECTO = os.path.dirname(os.path.abspath(__file__))

#Crea la ruta completa uniendo la carpeta con el nombre del archivo JSON
RUTA_GASTOS_JSON = os.path.join(CARPETA_PROYECTO, "gastos.json")

RUTA_RESPALDO_BAK = RUTA_GASTOS_JSON + ".bak"

CATEGORIAS = [
    "Comida", 
    "Transporte", 
    "Vivienda", 
    "Salud", 
    "Entretenimiento", 
    "Otros" 
]

def guardar_datos(gastos):
    """Guarda los nuevos gastos JSON y crea un respaldo si el archivo actual es valido."""
    try:
        if os.path.exists(RUTA_GASTOS_JSON) and os.path.getsize(RUTA_GASTOS_JSON) > 0:
            try:
                with open(RUTA_GASTOS_JSON, "r", encoding="utf-8") as archivo_validacion:
                    json.load(archivo_validacion)
                
                shutil.copyfile(RUTA_GASTOS_JSON, RUTA_RESPALDO_BAK)
                
            except json.JSONDecodeError:
                # Si el archivo actual en disco está dañado, NO lo copiamos al .bak
                print("[Aviso] El archivo actual en disco está corrupto. No se sobreescribirá el archivo .bak para proteger el último respaldo seguro.")

        with open(RUTA_GASTOS_JSON, "w", encoding="utf-8") as archivo:
            json.dump(gastos, archivo, indent=4, ensure_ascii=False)
        print("¡Datos respaldados en el archivo JSON!") 
    except Exception as e:
        print(f"Error al guardar los datos: {e}")


def _restaurar_desde_respaldo():
    """Función auxiliar interna que recupera los datos del archivo .bak."""
    if not os.path.exists(RUTA_RESPALDO_BAK):
        print("[Info] No hay respaldos (.bak) disponibles. Iniciando con una lista limpia.")
        return []

    print("Intentando recuperar información desde el respaldo automático (.bak)...")
    try:
        with open(RUTA_RESPALDO_BAK, "r", encoding="utf-8") as archivo_bak:
            datos_recuperados = json.load(archivo_bak)

        with open(RUTA_GASTOS_JSON, "w", encoding="utf-8") as archivo_reparado:
            json.dump(datos_recuperados, archivo_reparado, indent=4, ensure_ascii=False)

        print("¡Recuperación exitosa! Tu archivo principal ha sido restaurado al último estado seguro.")
        return datos_recuperados
    except Exception as e_bak:
        print(f"Error crítico: El archivo de respaldo también está ilegible o dañado: {e_bak}")
        return []


def cargar_datos():
    """Lee el archivo JSON. Si está vacío, dañado o fue eliminado, recupera los datos desde el respaldo .bak."""
    try:
        if os.path.exists(RUTA_GASTOS_JSON) and os.path.getsize(RUTA_GASTOS_JSON) == 0:
            raise json.JSONDecodeError("El archivo principal está vacío", "", 0)

        with open(RUTA_GASTOS_JSON, "r", encoding="utf-8") as archivo:
            print("JSON del programa:", RUTA_GASTOS_JSON)
            return json.load(archivo)

    except (json.JSONDecodeError, TypeError, FileNotFoundError) as e:
        # Unificamos los 3 fallos posibles en un solo bloque de captura
        if isinstance(e, FileNotFoundError):
            print("\n[ALERTA] No se encontró el archivo 'gastos.json' (posiblemente eliminado).")
        else:
            print(f"\n[ALERTA CRÍTICA] El archivo principal de gastos está vacío o dañado: {e}")

        return _restaurar_desde_respaldo()

    except Exception as e:
        print(f"Error inesperado al cargar los datos: {e}")
        return []

# --- FUNCIONES DEL PROGRAMA ---

def elegir_categoria():
    """Permite seleccionar una categoria de gasto"""
    print("\n ---Selecciona una categoria---")
    for i, cat in enumerate(CATEGORIAS, start=1):
        print(f"({i}) {cat}")

    while True:
        try:
            opcion = int(input("Seleccione el numero de la categoria: "))
            if 1 <= opcion <= len(CATEGORIAS):
                return CATEGORIAS[opcion - 1]
            else:
                print(f"¡Error! Selecciona un número entre 1 y {len(CATEGORIAS)}.")
        except ValueError:
            print("¡Error! Por favor, introduce un número entero.")

def agregar_gasto(gastos):
    """Solicita un concepto y un monto, captura la fecha actual, guarda en la lista y los respalda en JSON."""
    while True:
        concepto = input("¿En qué gastaste? (ej. Comida, Renta): ")
        concepto = concepto.strip()
        if concepto == "":
            print("¡Error! El concepto del gasto no puede estar vacio.")
        else:
            break 
           
    while True:
        try:
            monto = float(input(f"¿Cuánto costó '{concepto}'?: $"))
            if monto <= 0:
                print("¡Error! El gasto debe ser un número mayor a cero.")
            else:
                break
        except ValueError:
            print("¡Error! Por favor, introduce solo números (ej: 200 o 150.50).")

    categoria = elegir_categoria()
    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M")
   
    nuevo_gasto = {
        "concepto": concepto, 
        "monto": monto, 
        "categoria": categoria,
        "fecha_inicial": fecha_actual, 
        "fecha_modificacion": fecha_actual
    }
    gastos.append(nuevo_gasto)
    print(f"¡Gasto '{concepto}' en la categoria [{categoria}] por ${monto} registrado con éxito!")
    guardar_datos(gastos) 

def modificar_gasto(gastos):
    """Muestra los gastos, pide cuál modificar, solicita nuevos datos y actualiza el JSON."""
    if len(gastos) == 0:
        print("No hay gastos registrados para modificar.")
        return

    mostrar_gastos(gastos)
    
    while True:
        try:
            numero = int(input("\nIntroduce el número del gasto que deseas modificar: "))
            indice = numero - 1
            
            if 0 <= indice < len(gastos):
                print(f"\nModificando: {gastos[indice]['concepto']} (${gastos[indice]['monto']})")
                
                nuevo_concepto = input("Introduce el nuevo concepto (o presiona Enter para dejar el mismo): ")
                if nuevo_concepto.strip() == "":
                    nuevo_concepto = gastos[indice]['concepto']
                
                while True:
                    try:
                        monto_input = input("Introduce el nuevo monto (o presiona Enter para dejar el mismo): $")
                        if monto_input.strip() == "":
                            nuevo_monto = gastos[indice]['monto']
                            break
                        
                        nuevo_monto = float(monto_input)
                        if nuevo_monto <= 0:
                            print("¡Error! El gasto debe ser un número mayor a cero.")
                        else:
                            break
                    except ValueError:
                        print("¡Error! Por favor, introduce solo números.")

                cambiar_cat = input("\n¿Deseas cambiar la categoria? (s/n): ").lower()
                if cambiar_cat == "s":
                    gastos[indice]["categoria"] = elegir_categoria()    

                fecha_edicion = datetime.now().strftime("%Y-%m-%d %H:%M")
                
                gastos[indice]["concepto"] = nuevo_concepto
                gastos[indice]["monto"] = nuevo_monto
                gastos[indice]["fecha_modificacion"] = fecha_edicion

                print("¡Gasto modificado con éxito!")
                guardar_datos(gastos)
                break
            else:
                print(f"¡Error! Por favor elige un número válido entre 1 y {len(gastos)}.")
        except ValueError:
            print("¡Error! Introduce un número entero válido.")

def mostrar_gastos(gastos):
    """Muestra todos los gastos en pantalla"""
    if len(gastos) == 0:
        print("No hay gastos registrados todavía.")
    else :
        print("\n---Lista de gastos---")
        for i, gasto in enumerate(gastos, start=1):
            print(f"{i}. [Creado: {gasto['fecha_inicial']} | Categoria: {gasto['categoria']} | Modificado: {gasto['fecha_modificacion']}] {gasto['concepto']}: ${gasto['monto']}")

def ver_total(gastos):
    """Calcula la suma de todos los gastos."""
    total = 0
    for gasto in gastos:
        total += gasto["monto"]
    return total

def ver_total_por_categoria(gastos, categoria_buscada):
    """Calcula la suma acumulada de una categoría específica."""
    total = 0
    for gasto in gastos:
        if gasto["categoria"] == categoria_buscada:
            total += gasto["monto"]
    return total

def buscar_gastos(gastos, buscar):
    """Busca gastos que coincidan con el término."""
    encontrados = []
    for gasto in gastos:
        if buscar.lower() in gasto["concepto"].lower():
            encontrados.append(gasto)
    return encontrados  

def eliminar_gasto(gastos):
    """Muestra los gastos, pide el número de elemento a eliminar, lo borra y actualiza el JSON."""
    if len(gastos) == 0:
        print("No hay gastos para eliminar.")
        return

    mostrar_gastos(gastos)
    
    while True:
        try:
            numero = int(input("\nIntroduce el número del gasto que deseas eliminar: "))
            indice = numero - 1
            
            if 0 <= indice < len(gastos):
                gasto_eliminado = gastos.pop(indice)
                print(f"¡Gasto '{gasto_eliminado['concepto']}' eliminado con éxito!")
                guardar_datos(gastos)
                break
            else:
                print(f"¡Error! Por favor elige un número válido entre 1 y {len(gastos)}.")
        except ValueError:
            print("¡Error! Introduce un número entero válido.")

def generar_reporte_mensual(gastos):
    """Genera un reporte detallado agrupado por mes."""
    if len(gastos) == 0: 
        print("No hay datos suficientes para generar reportes.")
        return

    reportes_por_mes = {}
    for gasto in gastos:
        mes = gasto["fecha_inicial"][:7] 
        if mes not in reportes_por_mes:
            reportes_por_mes[mes] = []
        reportes_por_mes[mes].append(gasto)

    print("\n--- Reporte Mensual ---")
    for mes, lista in reportes_por_mes.items():
        total_mes = sum(g["monto"] for g in lista)
        print(f"Mes: {mes} | Total: ${total_mes:.2f}")


# --- MENÚ INTERACTIVO COMPLETO DE 11 OPCIONES ---
def menu_principal(gastos_lista):
    while True:
        print("\n=== CONTROL DE GASTOS ===")
        print("1. Agregar Gasto")
        print("2. Mostrar Todos los Gastos")
        print("3. Modificar Gasto")
        print("4. Eliminar Gasto")
        print("5. Ver Total General")
        print("6. Ver Total por Categoría")
        print("7. Buscar Gastos")
        print("8. Reporte Mensual Histórico")
        print("9. Gráfica por Categorías 📊")
        print("10. Gráfica Mensual 📅")
        print("11. Salir")
        
        opcion = input("Selecciona una opción: ")
        
        if opcion == "1":
            agregar_gasto(gastos_lista)
        elif opcion == "2":
            mostrar_gastos(gastos_lista)
        elif opcion == "3":
            modificar_gasto(gastos_lista)
        elif opcion == "4":
            eliminar_gasto(gastos_lista)
        elif opcion == "5":
            total = ver_total(gastos_lista)
            print(f"\nEl total de todos los gastos registrados es: ${total:.2f}")
        elif opcion == "6":
            cat_seleccionada = elegir_categoria()
            total_cat = ver_total_por_categoria(gastos_lista, cat_seleccionada)
            print(f"\nTotal gastado en [{cat_seleccionada}]: ${total_cat:.2f}")
        elif opcion == "7":
            termino = input("Introduce el concepto a buscar: ")
            resultados = buscar_gastos(gastos_lista, termino)
            if resultados:
                print(f"\n--- Resultados de búsqueda para '{termino}' ---")
                for i, g in enumerate(resultados, start=1):
                    print(f"{i}. [{g['categoria']}] {g['concepto']}: ${g['monto']}")
            else:
                print(f"No se encontraron gastos que coincidan con '{termino}'.")
        elif opcion == "8":
            generar_reporte_mensual(gastos_lista)
        elif opcion == "9":
            mostrar_grafica_categorias()
        elif opcion == "10":
            mostrar_grafica_mensual()
        elif opcion == "11":
            print("¡Gracias por usar el sistema de control de gastos! Saliendo...")
            break
        else:
             print("Opción no válida. Por favor, selecciona un número del 1 al 11.")


# ======= EL GUARDIÁN DE EJECUCIÓN =======
if __name__ == "__main__":
    # Todo lo que esté aquí dentro SOLO se ejecuta si corres este archivo directamente.
    # El archivo de pruebas (test) ignorará completamente estas líneas al importarlo.
    gastos_sistema = cargar_datos()    
    menu_principal(gastos_sistema)


