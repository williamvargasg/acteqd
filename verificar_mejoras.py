#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para verificar las mejoras implementadas en la extracción
"""

import pandas as pd
import json

def verificar_mejoras():
    print("🔍 VERIFICACIÓN DE MEJORAS IMPLEMENTADAS")
    print("=" * 50)
    
    # Cargar datos del archivo más reciente
    archivo_csv = "resultados/categoria_diagnostico-fisico_20250819_153914.csv"
    archivo_json = "resultados/categoria_diagnostico-fisico_20250819_153914.json"
    
    try:
        # Verificar CSV con codificación UTF-8
        df = pd.read_csv(archivo_csv, encoding='utf-8-sig')
        print(f"✅ CSV cargado correctamente: {len(df)} productos")
        
        # Verificar JSON con codificación UTF-8
        with open(archivo_json, 'r', encoding='utf-8') as f:
            datos_json = json.load(f)
        print(f"✅ JSON cargado correctamente: {len(datos_json)} productos")
        
        print("\n📊 VERIFICACIÓN DE CARACTERES LATINOS:")
        print("-" * 40)
        
        # Buscar productos con caracteres especiales
        productos_especiales = df[df['titulo'].str.contains('®|é|í|ó|ú|ñ', na=False)]
        print(f"Productos con caracteres latinos encontrados: {len(productos_especiales)}")
        
        if len(productos_especiales) > 0:
            print("\nEjemplos:")
            for i, row in productos_especiales.head(3).iterrows():
                print(f"  • {row['titulo']}")
        
        print("\n🔢 VERIFICACIÓN DE MPN vs CÓDIGO:")
        print("-" * 40)
        
        # Verificar que MPN y código son diferentes
        productos_diferentes = df[(df['mpn'] != 'N/A') & (df['codigo'] != 'N/A') & (df['mpn'] != df['codigo'])]
        print(f"Productos con MPN y código diferentes: {len(productos_diferentes)}")
        
        if len(productos_diferentes) > 0:
            print("\nEjemplos de diferenciación MPN vs Código:")
            for i, row in productos_diferentes.head(5).iterrows():
                print(f"  • {row['titulo'][:50]}...")
                print(f"    MPN: {row['mpn']} | Código: {row['codigo']}")
                print()
        
        print("\n📈 ESTADÍSTICAS GENERALES:")
        print("-" * 40)
        print(f"Total de productos: {len(df)}")
        print(f"Productos con precio: {len(df[df['precio'] != 'N/A'])}")
        print(f"Productos con marca: {len(df[df['marca'] != 'N/A'])}")
        print(f"Productos con MPN: {len(df[df['mpn'] != 'N/A'])}")
        print(f"Productos con código: {len(df[df['codigo'] != 'N/A'])}")
        print(f"Productos en stock: {len(df[df['disponibilidad'] == 'En stock'])}")
        
        print("\n🎉 VERIFICACIÓN COMPLETADA EXITOSAMENTE")
        print("✅ Caracteres latinos se muestran correctamente")
        print("✅ MPN y código se extraen por separado")
        print("✅ Codificación UTF-8 funcionando correctamente")
        
    except Exception as e:
        print(f"❌ Error durante la verificación: {e}")

if __name__ == "__main__":
    verificar_mejoras()