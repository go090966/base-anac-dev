#!/usr/bin/env python3
"""
🧪 Test PDF Search - Debug della Ricerca PDF

Script per testare e debuggare la funzione di ricerca PDF
per identificare problemi nella logica di ricerca.
"""

import sys
import os
from datetime import datetime, timedelta

# Setup waybackpy
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from waybackpy_lib import WaybackMachineCDXServerAPI, WaybackError
except ImportError as e:
    print(f"❌ Errore nell'importazione: {e}")
    sys.exit(1)


def test_basic_cdx_search():
    """Test base della CDX API senza filtri PDF."""
    
    print("🧪 Test 1: Ricerca CDX base (senza filtri PDF)")
    print("-" * 50)
    
    try:
        # Test con un dominio noto che ha molti contenuti
        test_url = "https://example.com/*"
        
        cdx_api = WaybackMachineCDXServerAPI(
            url=test_url,
            start_timestamp="20200101",
            end_timestamp="20231231",
            limit="10"
        )
        
        snapshots = list(cdx_api.snapshots())
        
        print(f"✅ Trovati {len(snapshots)} snapshot per {test_url}")
        
        if snapshots:
            for i, snapshot in enumerate(snapshots[:3]):
                print(f"  {i+1}. {snapshot.original} - {snapshot.mimetype} - {snapshot.datetime_timestamp}")
        
        return len(snapshots) > 0
        
    except Exception as e:
        print(f"❌ Errore nel test base: {e}")
        return False


def test_pdf_filter_search():
    """Test ricerca con filtro PDF."""
    
    print("\n🧪 Test 2: Ricerca con filtro PDF")
    print("-" * 50)
    
    try:
        # Test con domini noti per avere PDF
        test_domains = [
            "https://arxiv.org/*",
            "https://www.w3.org/*", 
            "https://tools.ietf.org/*"
        ]
        
        for domain in test_domains:
            print(f"\n🔍 Testando: {domain}")
            
            cdx_api = WaybackMachineCDXServerAPI(
                url=domain,
                start_timestamp="20200101",
                end_timestamp="20231231",
                filters=["mimetype:application/pdf"],
                limit="5"
            )
            
            snapshots = list(cdx_api.snapshots())
            
            print(f"  📄 Trovati {len(snapshots)} PDF")
            
            if snapshots:
                for snapshot in snapshots[:2]:
                    print(f"    - {snapshot.original}")
                return True
        
        return False
        
    except Exception as e:
        print(f"❌ Errore nel test PDF: {e}")
        return False


def test_user_domain(domain):
    """Test ricerca per dominio utente."""
    
    print(f"\n🧪 Test 3: Ricerca per dominio utente: {domain}")
    print("-" * 50)
    
    # Normalizza dominio
    normalized_domain = domain.strip().lower()
    if normalized_domain.startswith(('http://', 'https://')):
        normalized_domain = normalized_domain.split('://', 1)[1]
    if normalized_domain.startswith('www.'):
        normalized_domain = normalized_domain[4:]
    normalized_domain = normalized_domain.rstrip('/')
    
    print(f"🔧 Dominio normalizzato: {normalized_domain}")
    
    # Pattern di ricerca
    patterns = [
        f"https://{normalized_domain}/*",
        f"http://{normalized_domain}/*",
        f"https://www.{normalized_domain}/*",
        f"http://www.{normalized_domain}/*"
    ]
    
    total_found = 0
    
    for pattern in patterns:
        print(f"\n🔍 Pattern: {pattern}")
        
        try:
            # Prima prova senza filtri
            cdx_api = WaybackMachineCDXServerAPI(
                url=pattern,
                start_timestamp="20200101",
                end_timestamp="20231231",
                limit="10"
            )
            
            all_snapshots = list(cdx_api.snapshots())
            print(f"  📊 Snapshot totali: {len(all_snapshots)}")
            
            if all_snapshots:
                # Analizza tipi MIME
                mime_types = {}
                for snapshot in all_snapshots:
                    mime = snapshot.mimetype
                    mime_types[mime] = mime_types.get(mime, 0) + 1
                
                print("  📋 Tipi MIME trovati:")
                for mime, count in sorted(mime_types.items()):
                    print(f"    - {mime}: {count}")
            
            # Ora prova con filtro PDF
            cdx_api_pdf = WaybackMachineCDXServerAPI(
                url=pattern,
                start_timestamp="20200101",
                end_timestamp="20231231",
                filters=["mimetype:application/pdf"],
                limit="10"
            )
            
            pdf_snapshots = list(cdx_api_pdf.snapshots())
            print(f"  📄 PDF trovati: {len(pdf_snapshots)}")
            
            if pdf_snapshots:
                for pdf in pdf_snapshots[:3]:
                    filename = os.path.basename(pdf.original)
                    print(f"    - {filename} ({pdf.datetime_timestamp.strftime('%Y-%m-%d')})")
            
            total_found += len(pdf_snapshots)
            
        except Exception as e:
            print(f"  ❌ Errore con pattern {pattern}: {e}")
            continue
    
    print(f"\n📊 TOTALE PDF TROVATI: {total_found}")
    return total_found > 0


def test_wayback_connectivity():
    """Test connettività base con Wayback Machine."""
    
    print("\n🧪 Test 0: Connettività Wayback Machine")
    print("-" * 50)
    
    try:
        # Test molto semplice
        cdx_api = WaybackMachineCDXServerAPI(
            url="https://example.com",
            limit="1"
        )
        
        snapshots = list(cdx_api.snapshots())
        
        if snapshots:
            print("✅ Connessione a Wayback Machine OK")
            print(f"  📊 Test snapshot: {snapshots[0].original}")
            return True
        else:
            print("⚠️ Connessione OK ma nessun risultato")
            return False
            
    except Exception as e:
        print(f"❌ Errore di connettività: {e}")
        return False


def main():
    """Test principale."""
    
    print("🔍 PDF SEARCH DEBUG TOOL")
    print("=" * 60)
    
    # Test connettività
    if not test_wayback_connectivity():
        print("\n❌ Problemi di connettività base. Verifica la connessione internet.")
        return
    
    # Test base CDX
    if not test_basic_cdx_search():
        print("\n❌ Problemi con la CDX API base.")
        return
    
    # Test filtri PDF
    if not test_pdf_filter_search():
        print("\n⚠️ Problemi con i filtri PDF o domini di test.")
    
    # Test dominio utente
    print("\n" + "=" * 60)
    domain = input("🌐 Inserisci un dominio da testare (es: university.edu): ").strip()
    
    if domain:
        success = test_user_domain(domain)
        
        if success:
            print(f"\n✅ SUCCESSO: Trovati PDF per {domain}")
        else:
            print(f"\n❌ NESSUN PDF: Non trovati PDF per {domain}")
            print("\n💡 SUGGERIMENTI:")
            print("  - Prova un dominio diverso (es: arxiv.org, nih.gov)")
            print("  - Verifica che il dominio pubblichi effettivamente PDF")
            print("  - Amplia il periodo di ricerca")
    
    print("\n🎯 Test completati!")


if __name__ == "__main__":
    main()