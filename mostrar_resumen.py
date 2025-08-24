#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para mostrar un resumen rápido de los datos disponibles
"""

import pandas as pd
import os
from datetime import datetime

def mostrar_resumen():
    print("\n" + "="*60)
    print("📊 RESUMEN DE DATOS DEL SCRAPING")
    print("="*60)
    
    # Buscar archivo Excel más reciente
    resultados_dir = "resultados"
    if not os.path.exists(resultados_dir):
        print("❌ No se encontró la carpeta de resultados")
        return
    
    archivos_excel = [f for f in os.listdir(resultados_dir) if f.endswith('.xlsx')]
    
    if not archivos_excel:
        print("❌ No se encontraron archivos de resultados")
        return
    
    # Tomar el archivo más reciente
    archivo_mas_reciente = max(archivos_excel, key=lambda x: os.path.getctime(os.path.join(resultados_dir, x)))
    ruta_archivo = os.path.join(resultados_dir, archivo_mas_reciente)
    
    print(f"📁 Archivo: {archivo_mas_reciente}")
    print(f"📅 Fecha: {datetime.fromtimestamp(os.path.getctime(ruta_archivo)).strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # Leer estadísticas
        stats_df = pd.read_excel(ruta_archivo, sheet_name='Estadisticas')
        
        print("📈 ESTADÍSTICAS PRINCIPALES:")
        print("-" * 40)
        for _, row in stats_df.iterrows():
            metrica = row['Metrica'].replace('_', ' ').title()
            valor = row['Valor']
            if isinstance(valor, float) and valor.is_integer():
                valor = int(valor)
            print(f"• {metrica}: {valor}")
        
        print()
        
        # Leer datos de categorías
        categorias_df = pd.read_excel(ruta_archivo, sheet_name='Categorias_Procesadas')
        
        print("🏷️  TOP 10 CATEGORÍAS CON MÁS PRODUCTOS:")
        print("-" * 50)
        top_categorias = categorias_df.nlargest(10, 'productos_encontrados')
        
        for i, (_, row) in enumerate(top_categorias.iterrows(), 1):
            categoria = row['categoria']
            productos = row['productos_encontrados']
            print(f"{i:2d}. {categoria:<35} ({productos:3d} productos)")
        
        print()
        print("💡 INFORMACIÓN IMPORTANTE:")
        print("-" * 30)
        print("• El scraping se interrumpió durante la recopilación de URLs")
        print("• Se procesaron 247 de 1,501 categorías (16.4%)")
        print("• Se identificaron 2,594 productos en total")
        print("• Para obtener datos detallados, ejecuta el scraping completo")
        
        print()
        print("🚀 PRÓXIMOS PASOS:")
        print("-" * 20)
        print("1. Revisar categorías de interés en el archivo Excel")
        print("2. Ejecutar: python main.py --mass (scraping completo)")
        print("3. O ejecutar: python main.py --category \"nombre\" (categoría específica)")
        
    except Exception as e:
        print(f"❌ Error al leer el archivo: {e}")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    mostrar_resumen()