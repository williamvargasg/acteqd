#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
sys.path.append('.')

import requests
from bs4 import BeautifulSoup
from extraer_categoria import CategoriaScraper

def debug_enlaces():
    url = "https://www.nafarrate.com/producto/bateria-recargable-2-5v-color-roja"
    
    # Obtener soup
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })
    
    response = session.get(url, timeout=10)
    soup = BeautifulSoup(response.content, 'html.parser')
    
    print("=== DEBUG ENLACES ===")
    
    # Buscar breadcrumbs
    selectores = [
        '.breadcrumb',
        '.woocommerce-breadcrumb', 
        '.breadcrumb-trail',
        'nav.woocommerce-breadcrumb'
    ]
    
    for selector in selectores:
        elemento = soup.select_one(selector)
        if elemento:
            print(f"\nEncontrado selector: {selector}")
            print(f"Texto completo: '{elemento.get_text(strip=True)}'")
            
            # Buscar enlaces dentro del breadcrumb
            enlaces = elemento.find_all('a')
            print(f"Número de enlaces encontrados: {len(enlaces)}")
            
            if enlaces:
                enlaces_validos = []
                for i, enlace in enumerate(enlaces):
                    texto_enlace = enlace.get_text(strip=True)
                    href = enlace.get('href', '')
                    print(f"  Enlace {i+1}: '{texto_enlace}' -> {href}")
                    
                    if texto_enlace and texto_enlace.lower() not in ['inicio', 'home'] and len(texto_enlace) < 50:
                        enlaces_validos.append(texto_enlace)
                        print(f"    ✅ VÁLIDO")
                    else:
                        print(f"    ❌ NO VÁLIDO (inicio/home o muy largo)")
                
                print(f"\nEnlaces válidos: {enlaces_validos}")
                if enlaces_validos:
                    print(f"Último enlace válido (que se retornaría): '{enlaces_validos[-1]}'")
            else:
                print("No hay enlaces, procesando texto completo...")
            
            break

if __name__ == "__main__":
    debug_enlaces()