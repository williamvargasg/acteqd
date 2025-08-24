#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
sys.path.append('.')

import requests
from bs4 import BeautifulSoup
import re

def debug_precios_y_categoria(url):
    print(f"\n=== DEBUGGING ESPECÍFICO: {url} ===")
    
    try:
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        response = session.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        print("\n--- DEPURACIÓN DE PRECIO ESPECIAL ---")
        
        # Buscar elemento price-special directamente
        price_special = soup.find(id='price-special')
        if price_special:
            print(f"Elemento #price-special encontrado: '{price_special.get_text(strip=True)}'")
            print(f"HTML del elemento: {price_special}")
        else:
            print("No se encontró elemento #price-special")
        
        # Buscar en HTML crudo
        html_content = str(soup)
        if 'price-special' in html_content:
            print("\nTexto 'price-special' encontrado en HTML")
            # Extraer contexto alrededor de price-special
            import re
            matches = re.finditer(r'price-special[^>]*>([^<]*)', html_content, re.IGNORECASE)
            for match in matches:
                print(f"Contexto price-special: '{match.group(0)}' -> Contenido: '{match.group(1).strip()}'")
        
        print("\n--- DEPURACIÓN DE PRECIO ANTERIOR ---")
        
        # Buscar elemento price-old directamente
        price_old = soup.find(id='price-old')
        if price_old:
            print(f"Elemento #price-old encontrado: '{price_old.get_text(strip=True)}'")
            print(f"HTML del elemento: {price_old}")
        else:
            print("No se encontró elemento #price-old")
        
        # Buscar en HTML crudo
        if 'price-old' in html_content:
            print("\nTexto 'price-old' encontrado en HTML")
            matches = re.finditer(r'price-old[^>]*>([^<]*)', html_content, re.IGNORECASE)
            for match in matches:
                print(f"Contexto price-old: '{match.group(0)}' -> Contenido: '{match.group(1).strip()}'")
        
        print("\n--- DEPURACIÓN DE CATEGORÍA ---")
        
        # Buscar breadcrumb específicamente
        breadcrumb = soup.select_one('.woocommerce-breadcrumb')
        if breadcrumb:
            print(f"Breadcrumb encontrado: '{breadcrumb.get_text(strip=True)}'")
            print(f"HTML del breadcrumb: {breadcrumb}")
            
            # Analizar enlaces
            enlaces = breadcrumb.find_all('a')
            print(f"Enlaces encontrados: {len(enlaces)}")
            for i, enlace in enumerate(enlaces):
                texto = enlace.get_text(strip=True)
                href = enlace.get('href', '')
                print(f"  Enlace {i+1}: '{texto}' -> {href}")
        else:
            print("No se encontró breadcrumb .woocommerce-breadcrumb")
        
        # Buscar otros tipos de breadcrumb
        other_breadcrumbs = soup.select('.breadcrumb, .breadcrumb-trail, nav.woocommerce-breadcrumb')
        if other_breadcrumbs:
            print(f"\nOtros breadcrumbs encontrados: {len(other_breadcrumbs)}")
            for i, bc in enumerate(other_breadcrumbs):
                print(f"  Breadcrumb {i+1}: '{bc.get_text(strip=True)}'")
        
    except Exception as e:
        print(f"Error: {e}")

def main():
    url = "https://www.nafarrate.com/producto/bateria-recargable-2-5v-color-roja"
    debug_precios_y_categoria(url)

if __name__ == "__main__":
    main()