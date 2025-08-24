#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
sys.path.append('.')

import requests
from bs4 import BeautifulSoup
from extraer_categoria import CategoriaScraper
import re

def debug_final():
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
    
    print("=== DEBUG FINAL ===")
    
    # Extraer valores
    precio_especial = scraper.extraer_precio_especial(soup)
    precio_normal = scraper.extraer_precio_normal(soup)
    precio_anterior = scraper.extraer_precio_anterior(soup)
    
    print(f"Precio especial: {precio_especial} (tipo: {type(precio_especial)})")
    print(f"Precio normal: {precio_normal} (tipo: {type(precio_normal)})")
    print(f"Precio anterior: {precio_anterior} (tipo: {type(precio_anterior)})")
    
    # Test lógica de descuento paso a paso
    print("\n--- LÓGICA DE DESCUENTO PASO A PASO ---")
    print(f"¿precio_especial != 'N/A'? {precio_especial != 'N/A'}")
    print(f"¿precio_anterior != 'N/A'? {precio_anterior != 'N/A'}")
    
    if precio_especial != "N/A" and precio_anterior != "N/A":
        print("Condición cumplida, calculando descuento...")
        descuento = scraper.calcular_descuento_porcentaje(precio_especial, precio_anterior)
        print(f"Descuento calculado: {descuento}")
        
        # Cálculo manual para verificar
        try:
            precio_esp_float = float(precio_especial)
            precio_ant_float = float(precio_anterior)
            descuento_manual = ((precio_ant_float - precio_esp_float) / precio_ant_float) * 100
            print(f"Cálculo manual: (({precio_ant_float} - {precio_esp_float}) / {precio_ant_float}) * 100 = {descuento_manual:.2f}%")
        except Exception as e:
            print(f"Error en cálculo manual: {e}")
    else:
        print("Condición NO cumplida, descuento = N/A")
    
    # Test categoría paso a paso
    print("\n--- CATEGORÍA PASO A PASO ---")
    breadcrumb = soup.select_one('.breadcrumb')
    if breadcrumb:
        texto_completo = breadcrumb.get_text(strip=True)
        print(f"Texto completo: '{texto_completo}'")
        
        texto_sin_inicio = re.sub(r'^Inicio\s*', '', texto_completo, flags=re.IGNORECASE)
        print(f"Sin 'Inicio': '{texto_sin_inicio}'")
        
        # Probar cada patrón
        patrones_categoria = [
            r'Diagnostico fisico',
            r'Estuches de diagnóstico',
            r'Partes y accesorios',
            r'[A-Z][a-z]+(?:\s+[a-z]+)*(?=\s*[A-Z]|$)'
        ]
        
        for i, patron in enumerate(patrones_categoria):
            matches = re.findall(patron, texto_sin_inicio, re.IGNORECASE)
            print(f"Patrón {i+1} '{patron}': {matches}")
            
            for match in matches:
                palabras_producto = ['bateria', 'bascula', 'digital', 'recargable', 'color', 'negra', 'roja']
                tiene_palabra_producto = any(palabra in match.lower() for palabra in palabras_producto)
                print(f"  Match: '{match}' - Longitud: {len(match)} - ¿Tiene palabra producto?: {tiene_palabra_producto}")
                
                if (len(match) > 5 and len(match) < 50 and not tiene_palabra_producto):
                    print(f"  ✅ CATEGORÍA VÁLIDA: '{match.title()}'")
                    break
        
        # Método alternativo
        print("\nMétodo alternativo:")
        partes = re.findall(r'[A-Z][a-z]+(?:\s+[a-z]+)*', texto_sin_inicio)
        print(f"Partes encontradas: {partes}")
        
        for parte in partes:
            palabras_producto = ['bateria', 'bascula', 'digital', 'recargable', 'color', 'negra', 'roja']
            tiene_palabra_producto = any(palabra in parte.lower() for palabra in palabras_producto)
            print(f"  Parte: '{parte}' - Longitud: {len(parte)} - ¿Tiene palabra producto?: {tiene_palabra_producto}")
            
            if (len(parte) > 5 and len(parte) < 50 and not tiene_palabra_producto):
                print(f"  ✅ CATEGORÍA VÁLIDA: '{parte}'")
                break
    
    # Resultado final
    categoria_final = scraper.extraer_categoria(soup)
    print(f"\nCategoría final extraída: '{categoria_final}'")

if __name__ == "__main__":
    debug_final()