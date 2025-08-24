#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd

def verificar_resultados():
    archivo = 'resultados/categoria_diagnostico-fisicobfilterm060_20250819_191020.xlsx'
    
    try:
        df = pd.read_excel(archivo)
        
        print("=== VERIFICACIÓN DE RESULTADOS FINALES ===")
        print(f"Total productos: {len(df)}")
        print(f"Productos con precio válido: {len(df[df['precio'] != 'N/A'])}")
        print(f"Productos con descuento: {len(df[df['descuento_porcentaje'] != 'N/A'])}")
        print(f"Productos con categoría válida: {len(df[df['categoria'] != 'N/A'])}")
        
        # Porcentajes
        total = len(df)
        precios_validos = len(df[df['precio'] != 'N/A'])
        descuentos = len(df[df['descuento_porcentaje'] != 'N/A'])
        categorias_validas = len(df[df['categoria'] != 'N/A'])
        
        print(f"\n=== PORCENTAJES ===")
        print(f"Precios válidos: {precios_validos/total*100:.1f}%")
        print(f"Productos con descuento: {descuentos/total*100:.1f}%")
        print(f"Categorías válidas: {categorias_validas/total*100:.1f}%")
        
        print(f"\n=== PRIMEROS 5 PRODUCTOS ===")
        columnas = ['titulo', 'precio', 'precio_anterior', 'descuento_porcentaje', 'categoria']
        for i, row in df[columnas].head(5).iterrows():
            print(f"\n{i+1}. {row['titulo'][:50]}...")
            print(f"   Precio: {row['precio']}")
            print(f"   Precio anterior: {row['precio_anterior']}")
            print(f"   Descuento: {row['descuento_porcentaje']}")
            print(f"   Categoría: {row['categoria']}")
        
        # Verificar categorías únicas
        categorias_unicas = df['categoria'].unique()
        print(f"\n=== CATEGORÍAS ENCONTRADAS ===")
        for cat in categorias_unicas:
            count = len(df[df['categoria'] == cat])
            print(f"- {cat}: {count} productos")
            
    except Exception as e:
        print(f"Error al leer el archivo: {e}")

if __name__ == "__main__":
    verificar_resultados()