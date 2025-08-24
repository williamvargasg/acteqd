#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
sys.path.append('.')

import requests
from bs4 import BeautifulSoup
import re

def debug_producto(url):
    print(f"\n=== DEBUGGING: {url} ===")
    
    try:
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        response = session.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        print("\n--- ANÁLISIS DE CATEGORÍA ---")
        # Buscar breadcrumbs
        breadcrumb_selectors = ['.woocommerce-breadcrumb', '.breadcrumb', '.breadcrumb-trail', 'nav.woocommerce-breadcrumb']
        for selector in breadcrumb_selectors:
            elemento = soup.select_one(selector)
            if elemento:
                print(f"Breadcrumb encontrado con selector '{selector}':")
                print(f"Texto completo: '{elemento.get_text(strip=True)}'")
                
                enlaces = elemento.find_all('a')
                if enlaces:
                    print("Enlaces en breadcrumb:")
                    for enlace in enlaces:
                        print(f"  - '{enlace.get_text(strip=True)}'")
                break
        else:
            print("No se encontraron breadcrumbs")
        
        # Buscar URL canónica
        canonical = soup.find('link', {'rel': 'canonical'})
        if canonical and canonical.get('href'):
            print(f"URL canónica: {canonical['href']}")
        
        print("\n--- ANÁLISIS DE PRECIOS ---")
        
        # Buscar todos los elementos con clases relacionadas a precios
        price_elements = soup.find_all(attrs={'class': re.compile(r'price', re.I)})
        print(f"Elementos con clases que contienen 'price': {len(price_elements)}")
        
        for i, elem in enumerate(price_elements[:5]):  # Solo los primeros 5
            print(f"  {i+1}. Clase: {elem.get('class')}, Texto: '{elem.get_text(strip=True)}'")
        
        # Buscar elementos con IDs relacionados a precios
        price_ids = ['price-new', 'price-old', 'price-special']
        for price_id in price_ids:
            elem = soup.find(id=price_id)
            if elem:
                print(f"Elemento con ID '{price_id}': '{elem.get_text(strip=True)}'")
        
        # Buscar spans con números (posibles precios)
        spans_with_numbers = soup.find_all('span', string=re.compile(r'\d+[.,]\d+'))
        print(f"\nSpans con números (posibles precios): {len(spans_with_numbers)}")
        for span in spans_with_numbers[:3]:
            print(f"  - '{span.get_text(strip=True)}' (clases: {span.get('class')})")
        
        # Buscar en el HTML por patrones de precios
        html_content = str(soup)
        price_patterns = [
            r'price-new[^>]*>([^<]+)',
            r'price-old[^>]*>([^<]+)',
            r'price-special[^>]*>([^<]+)',
            r'\$([\d,]+\.\d{2})'
        ]
        
        print("\nPatrones de precios encontrados en HTML:")
        for pattern in price_patterns:
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            if matches:
                print(f"  Patrón '{pattern}': {matches[:3]}")
        
    except Exception as e:
        print(f"Error: {e}")

def main():
    urls = [
        "https://www.nafarrate.com/producto/bateria-recargable-3-5v-color-negra",
        "https://www.nafarrate.com/producto/bateria-recargable-2-5v-color-roja"
    ]
    
    for url in urls:
        debug_producto(url)

if __name__ == "__main__":
    main()