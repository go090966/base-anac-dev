#!/usr/bin/env python3
"""
Applicazione di test per le API di Wayback Machine - Availability API

Questa applicazione dimostra l'uso delle API di Availability di waybackpy per:
- Trovare l'archivio più vecchio di un URL
- Trovare l'archivio più recente di un URL  
- Trovare archivi vicini a date specifiche
- Gestire errori e eccezioni
"""

import sys
import os
from datetime import datetime, timedelta
from typing import Optional

# Aggiungi il percorso della libreria waybackpy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'waybackpy-master'))

from waybackpy.availability_api import WaybackMachineAvailabilityAPI
from waybackpy.exceptions import (
    ArchiveNotInAvailabilityAPIResponse,
    InvalidJSONInAvailabilityAPIResponse,
)


class WaybackAvailabilityTester:
    """Classe per testare le funzionalità dell'API di Availability."""
    
    def __init__(self, user_agent: Optional[str] = None):
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        self.test_urls = [
            "https://example.com",
            "https://github.com", 
            "https://python.org",
            "https://stackoverflow.com"
        ]
    
    def print_separator(self, title: str):
        """Stampa un separatore con titolo."""
        print("\n" + "="*60)
        print(f" {title} ")
        print("="*60)
    
    def test_oldest_archive(self, url: str):
        """Testa la ricerca dell'archivio più vecchio."""
        print(f"\n🔍 Cercando l'archivio più vecchio per: {url}")
        
        try:
            api = WaybackMachineAvailabilityAPI(url, self.user_agent)
            oldest = api.oldest()
            
            print(f"✅ Archivio più vecchio trovato:")
            print(f"   📅 Data: {oldest.timestamp()}")
            print(f"   🔗 URL: {oldest.archive_url}")
            
            # Calcola l'età dell'archivio
            age = datetime.utcnow() - oldest.timestamp()
            print(f"   ⏰ Età: {age.days} giorni ({age.days // 365} anni)")
            
            return oldest
            
        except ArchiveNotInAvailabilityAPIResponse:
            print(f"❌ Nessun archivio trovato per {url}")
        except InvalidJSONInAvailabilityAPIResponse:
            print(f"❌ Risposta JSON non valida dall'API per {url}")
        except Exception as e:
            print(f"❌ Errore imprevisto: {e}")
        
        return None
    
    def test_newest_archive(self, url: str):
        """Testa la ricerca dell'archivio più recente."""
        print(f"\n🔍 Cercando l'archivio più recente per: {url}")
        
        try:
            api = WaybackMachineAvailabilityAPI(url, self.user_agent)
            newest = api.newest()
            
            print(f"✅ Archivio più recente trovato:")
            print(f"   📅 Data: {newest.timestamp()}")
            print(f"   🔗 URL: {newest.archive_url}")
            
            # Calcola quanto tempo fa è stato archiviato
            time_diff = datetime.utcnow() - newest.timestamp()
            if time_diff.days > 0:
                print(f"   ⏰ Archiviato {time_diff.days} giorni fa")
            else:
                print(f"   ⏰ Archiviato {time_diff.seconds // 3600} ore fa")
            
            return newest
            
        except ArchiveNotInAvailabilityAPIResponse:
            print(f"❌ Nessun archivio trovato per {url}")
        except InvalidJSONInAvailabilityAPIResponse:
            print(f"❌ Risposta JSON non valida dall'API per {url}")
        except Exception as e:
            print(f"❌ Errore imprevisto: {e}")
        
        return None
    
    def test_near_archive(self, url: str, target_date: datetime):
        """Testa la ricerca di archivi vicini a una data specifica."""
        print(f"\n🔍 Cercando archivi vicini al {target_date.strftime('%Y-%m-%d')} per: {url}")
        
        try:
            api = WaybackMachineAvailabilityAPI(url, self.user_agent)
            near = api.near(
                year=target_date.year,
                month=target_date.month,
                day=target_date.day
            )
            
            print(f"✅ Archivio vicino trovato:")
            print(f"   📅 Data: {near.timestamp()}")
            print(f"   🔗 URL: {near.archive_url}")
            
            # Calcola la differenza dalla data target
            diff = abs((near.timestamp() - target_date).days)
            print(f"   📏 Distanza dalla data target: {diff} giorni")
            
            return near
            
        except ArchiveNotInAvailabilityAPIResponse:
            print(f"❌ Nessun archivio trovato vicino alla data per {url}")
        except InvalidJSONInAvailabilityAPIResponse:
            print(f"❌ Risposta JSON non valida dall'API per {url}")
        except Exception as e:
            print(f"❌ Errore imprevisto: {e}")
        
        return None
    
    def test_string_representation(self, url: str):
        """Testa le rappresentazioni string dell'oggetto API."""
        print(f"\n🔍 Testando rappresentazioni string per: {url}")
        
        try:
            api = WaybackMachineAvailabilityAPI(url, self.user_agent)
            
            # Prima della chiamata API
            print(f"   Prima della chiamata API: '{str(api)}'")
            print(f"   Repr prima della chiamata: '{repr(api)}'")
            
            # Dopo la chiamata API
            oldest = api.oldest()
            print(f"   Dopo la chiamata API: '{str(api)}'")
            print(f"   Repr dopo la chiamata: '{repr(api)}'")
            
        except Exception as e:
            print(f"❌ Errore nel test delle rappresentazioni: {e}")
    
    def run_comprehensive_test(self, url: str):
        """Esegue un test completo per un singolo URL."""
        self.print_separator(f"TEST COMPLETO PER: {url}")
        
        # Test archivio più vecchio
        oldest = self.test_oldest_archive(url)
        
        # Test archivio più recente
        newest = self.test_newest_archive(url)
        
        # Test archivi vicini a date specifiche
        test_dates = [
            datetime(2020, 1, 1),  # Inizio 2020
            datetime(2015, 6, 15), # Metà 2015
            datetime(2010, 12, 31) # Fine 2010
        ]
        
        for date in test_dates:
            self.test_near_archive(url, date)
        
        # Test rappresentazioni string
        self.test_string_representation(url)
        
        # Riepilogo
        print(f"\n📊 RIEPILOGO per {url}:")
        if oldest and newest:
            total_span = newest.timestamp() - oldest.timestamp()
            print(f"   📈 Span temporale degli archivi: {total_span.days} giorni")
            print(f"   📅 Dal {oldest.timestamp().strftime('%Y-%m-%d')} al {newest.timestamp().strftime('%Y-%m-%d')}")
    
    def run_all_tests(self):
        """Esegue tutti i test per tutti gli URL di test."""
        self.print_separator("AVVIO TEST DELLE API DI AVAILABILITY")
        print(f"User Agent: {self.user_agent}")
        print(f"URL di test: {len(self.test_urls)}")
        
        for i, url in enumerate(self.test_urls, 1):
            print(f"\n🚀 Test {i}/{len(self.test_urls)}")
            self.run_comprehensive_test(url)
            
            # Pausa tra i test per evitare rate limiting
            if i < len(self.test_urls):
                print("\n⏳ Pausa di 2 secondi per evitare rate limiting...")
                import time
                time.sleep(2)
        
        self.print_separator("TUTTI I TEST COMPLETATI")


def main():
    """Funzione principale."""
    print("🌐 Wayback Machine Availability API Tester")
    print("===========================================")
    
    # Crea il tester
    tester = WaybackAvailabilityTester()
    
    # Esegui tutti i test
    tester.run_all_tests()
    
    print("\n✨ Test completati con successo!")


if __name__ == "__main__":
    main()