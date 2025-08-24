#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import sys

def analizar_excel(archivo):
    print("=== ANÁLISIS DEL ARCHIVO EXCEL ===")
    
    # Leer el archivo
    df = pd.read_excel(archivo)
    
    print(f"Total filas: {len(df)}")
    print(f"Columnas: {list(df.columns)}")
    
    print("\n=== ESTADÍSTICAS DE COMPLETITUD ===")
    for col in df.columns:
        null_count = df[col].isnull().sum()
        valid_count = len(df) - null_count
        percentage = (valid_count / len(df)) * 100
        print(f"{col}: {valid_count}/{len(df)} válidos ({percentage:.1f}%)")
    
    print("\n=== MUESTRA DE DATOS (primeros 3) ===")
    for i in range(min(3, len(df))):
        print(f"\nProducto {i+1}:")
        for col in df.columns:
            valor = df.iloc[i][col]
            if pd.isna(valor):
                valor = "N/A"
            print(f"  {col}: {valor}")
    
    print("\n=== ANÁLISIS DE PRECIOS ===")
    if 'precio' in df.columns:
        precios_validos = df['precio'].notna() & (df['precio'] > 0)
        print(f"Productos con precio válido: {precios_validos.sum()}/{len(df)} ({(precios_validos.sum()/len(df)*100):.1f}%)")
        
        if precios_validos.sum() > 0:
            precio_min = df[precios_validos]['precio'].min()
            precio_max = df[precios_validos]['precio'].max()
            precio_promedio = df[precios_validos]['precio'].mean()
            print(f"Rango de precios: ${precio_min:.2f} - ${precio_max:.2f}")
            print(f"Precio promedio: ${precio_promedio:.2f}")
    
    if 'descuento_porcentaje' in df.columns:
        descuentos_validos = df['descuento_porcentaje'].notna() & (df['descuento_porcentaje'] != 'N/A')
        print(f"Productos con descuento: {descuentos_validos.sum()}/{len(df)} ({(descuentos_validos.sum()/len(df)*100):.1f}%)")
    
    print("\n=== CATEGORÍAS ÚNICAS ===")
    if 'categoria' in df.columns:
        categorias = df['categoria'].value_counts()
        print(f"Total categorías diferentes: {len(categorias)}")
        print("\nTop 10 categorías:")
        for cat, count in categorias.head(10).items():
            print(f"  {cat}: {count} productos")
    
    print("\n=== MARCAS PRINCIPALES ===")
    if 'marca' in df.columns:
        marcas = df['marca'].value_counts()
        print(f"Total marcas diferentes: {len(marcas)}")
        print("\nTop 5 marcas:")
        for marca, count in marcas.head(5).items():
            print(f"  {marca}: {count} productos")
    
    print("\n=== DISPONIBILIDAD ===")
    if 'disponibilidad' in df.columns:
        disponibilidad = df['disponibilidad'].value_counts()
        for disp, count in disponibilidad.items():
            print(f"  {disp}: {count} productos ({(count/len(df)*100):.1f}%)")

if __name__ == "__main__":
    archivo = "resultados/categoria_diagnostico-fisico_20250819_192139.xlsx"
    analizar_excel(archivo)