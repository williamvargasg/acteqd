#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
sys.path.append('.')

import requests
from bs4 import BeautifulSoup
from extraer_categoria import CategoriaScraper

def test_funciones_individuales():
    url = "https://www.nafarrate.com/producto/bateria-recargable-2-5v-color-roja"
    
    # Obtener soup
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })
    
    response = session.get(url, timeout=10)
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Crear instancia del scraper
    scraper = CategoriaScraper()
    
    print("=== PRUEBA DE FUNCIONES INDIVIDUALES ===")
    
    # Test precio especial
    print("\n--- PRECIO ESPECIAL ---")
    precio_especial = scraper.extraer_precio_especial(soup)
    print(f"Precio especial extraído: {precio_especial}")
    
    # Test precio normal
    print("\n--- PRECIO NORMAL ---")
    precio_normal = scraper.extraer_precio_normal(soup)
    print(f"Precio normal extraído: {precio_normal}")
    
    # Test precio anterior
    print("\n--- PRECIO ANTERIOR ---")
    precio_anterior = scraper.extraer_precio_anterior(soup)
    print(f"Precio anterior extraído: {precio_anterior}")
    
    # Test categoría
    print("\n--- CATEGORÍA ---")
    categoria = scraper.extraer_categoria(soup)
    print(f"Categoría extraída: {categoria}")
    
    # Análisis manual del breadcrumb
    print("\n--- ANÁLISIS MANUAL BREADCRUMB ---")
    breadcrumb = soup.select_one('.breadcrumb')
    if breadcrumb:
        texto_completo = breadcrumb.get_text(strip=True)
        print(f"Texto completo del breadcrumb: '{texto_completo}'")
        
        # Intentar diferentes formas de dividir
        import re
        
        # Método 1: Buscar patrones de mayúsculas
        partes_mayusculas = re.findall(r'[A-Z][a-z]+(?:\s+[a-z]+)*', texto_completo)
        print(f"Partes por mayúsculas: {partes_mayusculas}")
        
        # Método 2: Dividir por palabras conocidas
        palabras_clave = ['Inicio', 'Diagnostico', 'fisico', 'Estuches', 'diagnóstico', 'Partes', 'accesorios']
        for palabra in palabras_clave:
            if palabra in texto_completo:
                print(f"Palabra clave '{palabra}' encontrada")
    
    # Test lógica de descuento
    print("\n--- LÓGICA DE DESCUENTO ---")
    if precio_especial != "N/A":
        descuento = scraper.calcular_descuento_porcentaje(precio_especial, precio_normal)
        print(f"Descuento calculado (especial vs normal): {descuento}")
    else:
        print("No hay precio especial, descuento = N/A")

if __name__ == "__main__":
    test_funciones_individuales()