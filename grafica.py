

import json
import os
import matplotlib.pyplot as plt

def obtener_gastos():
    """Funcion auxilar para leer de forma segura el archivo JSON."""
    carpeta_actual = os.path.dirname(os.path.abspath(__file__))
    ruta_json = os.path.join(carpeta_actual, "gastos.json")
    print("JSON de la gráfica:", ruta_json)

    if not os.path.exists(ruta_json):
        print("Error: No se encontró el archivo 'gastos.json'. Registra algunos gastos primero.")
        return None

    with open(ruta_json, "r", encoding="utf-8") as archivo:
        return json.load(archivo)

# - - - grafica por categoria - - -
def mostrar_grafica_categorias():
    gastos = obtener_gastos()
    if not gastos: return

    CATEGORIAS = ["Comida", "Transporte", "Vivienda", "Salud", "Entretenimiento", "Otros"]
    totales = {cat: 0.0 for cat in CATEGORIAS}

    for g in gastos:
        totales[g.get("categoria", "Otros")] += g["monto"]
        
    cats_filtradas = [c for c, m in totales.items() if m > 0]
    montos_filtrados = [m for c, m in totales.items() if m > 0]

    plt.figure(figsize=(9, 5))
    barras = plt.bar(cats_filtradas, montos_filtrados, color="deepskyblue", edgecolor="navy")
    plt.bar_label(barras, fmt='$%g', padding=4, fontsize=10, fontweight='bold')
    plt.title("Gastos Totales por Categoría", fontsize=14, fontweight="bold", pad=15)
    plt.ylim(0, max(montos_filtrados) * 1.15)
    plt.tight_layout()
    plt.show()

# --- NUEVA GRÁFICA (MES A MES) ---
def mostrar_grafica_mensual():
    gastos = obtener_gastos()
    if not gastos: return

    # 1. Agrupar y sumar los montos por Año-Mes
    totales_por_mes = {}
    for g in gastos:
        # Tu JSON guarda la fecha como "YYYY-MM-DD HH:MM"
        # Tomamos los primeros 7 caracteres para obtener solo el "YYYY-MM" (Año-Mes)
        mes = g["fecha_inicial"][:7] 
        
        if mes not in totales_por_mes:
            totales_por_mes[mes] = 0.0
        totales_por_mes[mes] += g["monto"]    
        # 2. Ordenar los meses cronológicamente para que la gráfica tenga sentido lineal
    meses_ordenados = sorted(totales_por_mes.keys())
    montos_ordenados = [totales_por_mes[mes] for mes in meses_ordenados]

    if not meses_ordenados:
        print("No hay datos de fechas válidos para graficar.")
        return

    # 3. Construir la gráfica de barras cronológica
    plt.figure(figsize=(9, 5))
    
    # Usamos un color verde para diferenciarlo del reporte de categorías
    barras = plt.bar(meses_ordenados, montos_ordenados, color="mediumseagreen", edgecolor="darkgreen")
    
    # Añadimos los valores numéricos sobre las barras con plt.bar_label()
    plt.bar_label(barras, fmt='$%g', padding=4, fontsize=10, fontweight='bold')
    # Configuración de títulos
    plt.title("Evolución Histórica de Gastos (Mes a Mes)", fontsize=14, fontweight="bold", pad=15)
    plt.xlabel("Período (Año-Mes)", fontsize=12)
    plt.ylabel("Total Gastado Mensual ($)", fontsize=12)
    
    # Dejar margen en el techo para las etiquetas de texto
    plt.ylim(0, max(montos_ordenados) * 1.15)
    
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.tight_layout()
    
    print("Mostrando gráfica mensual...")
    plt.show()


# Prueba individual desde la terminal
if __name__ == "__main__":
     # Al ejecutar este archivo directamente, te mostrará la nueva gráfica mensual
    mostrar_grafica_mensual()
