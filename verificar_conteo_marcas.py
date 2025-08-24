#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para verificar el conteo de productos por marca
"""

import pandas as pd
import json
from collections import Counter

def verificar_conteo_marcas(archivo_csv):
    """Verifica el conteo de productos por marca"""
    print("=" * 60)
    print("📊 VERIFICACIÓN DE CONTEO POR MARCAS")
    print("=" * 60)
    
    # Leer archivo CSV
    df = pd.read_csv(archivo_csv, encoding='utf-8-sig')
    
    print(f"\n📈 TOTAL DE PRODUCTOS EN ARCHIVO: {len(df)}")
    
    # Contar productos por marca
    conteo_marcas = df['marca'].value_counts()
    
    print(f"\n🏷️ PRODUCTOS POR MARCA:")
    print("-" * 40)
    total_contado = 0
    for marca, cantidad in conteo_marcas.items():
        print(f"{marca}: {cantidad} productos")
        total_contado += cantidad
    
    print("-" * 40)
    print(f"SUMA TOTAL POR MARCAS: {total_contado}")
    print(f"TOTAL EN ARCHIVO: {len(df)}")
    
    if total_contado == len(df):
        print("✅ Los conteos coinciden perfectamente")
    else:
        print("❌ HAY DISCREPANCIA EN LOS CONTEOS")
        print(f"Diferencia: {abs(total_contado - len(df))} productos")
    
    # Verificar productos sin marca o con marca N/A
    productos_sin_marca = df[df['marca'].isin(['N/A', '', None])]
    if len(productos_sin_marca) > 0:
        print(f"\n⚠️ PRODUCTOS SIN MARCA: {len(productos_sin_marca)}")
        print("URLs de productos sin marca:")
        for url in productos_sin_marca['url'].head(5):
            print(f"  - {url}")
    
    # Verificar disponibilidad
    print(f"\n📦 DISPONIBILIDAD:")
    print("-" * 40)
    conteo_disponibilidad = df['disponibilidad'].value_counts()
    for disp, cantidad in conteo_disponibilidad.items():
        print(f"{disp}: {cantidad} productos")
    
    # Verificar precios
    print(f"\n💰 PRECIOS:")
    print("-" * 40)
    productos_con_precio = df[df['precio'] != 'N/A']
    productos_sin_precio = df[df['precio'] == 'N/A']
    print(f"Con precio: {len(productos_con_precio)} productos")
    print(f"Sin precio: {len(productos_sin_precio)} productos")
    
    # Verificar descuentos
    print(f"\n🏷️ DESCUENTOS:")
    print("-" * 40)
    productos_con_descuento = df[df['descuento_porcentaje'] != 'N/A']
    productos_sin_descuento = df[df['descuento_porcentaje'] == 'N/A']
    print(f"Con descuento: {len(productos_con_descuento)} productos")
    print(f"Sin descuento: {len(productos_sin_descuento)} productos")
    
    if len(productos_con_descuento) > 0:
        print("\nEjemplos de productos con descuento:")
        for _, row in productos_con_descuento.head(3).iterrows():
            print(f"  - {row['titulo'][:50]}... | Precio: {row['precio']} | Anterior: {row['precio_anterior']} | Descuento: {row['descuento_porcentaje']}")
    
    return df

def main():
    # Buscar el archivo CSV más reciente
    import glob
    import os
    
    archivos_csv = glob.glob("resultados/categoria_diagnostico-fisico_*.csv")
    if not archivos_csv:
        print("❌ No se encontraron archivos CSV de la categoría diagnóstico-físico")
        return
    
    # Obtener el archivo más reciente
    archivo_mas_reciente = max(archivos_csv, key=os.path.getctime)
    print(f"📁 Analizando archivo: {archivo_mas_reciente}")
    
    df = verificar_conteo_marcas(archivo_mas_reciente)
    
    print("\n" + "=" * 60)
    print("✅ VERIFICACIÓN COMPLETADA")
    print("=" * 60)

if __name__ == "__main__":
    main()