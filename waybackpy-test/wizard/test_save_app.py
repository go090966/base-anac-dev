#!/usr/bin/env python3
"""
Applicazione di test per le API di Wayback Machine - Save API

Questa applicazione dimostra l'uso delle API Save di waybackpy per:
- Salvare URL nella Wayback Machine
- Gestire salvataggi cached e nuovi
- Monitorare il processo di salvataggio
- Gestire errori e rate limiting
"""

import sys
import os
import time
from datetime import datetime
from typing import Optional, List, Any

# Aggiungi il percorso della libreria waybackpy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'waybackpy-master'))

from waybackpy.save_api import WaybackMachineSaveAPI
from waybackpy.exceptions import (
    MaximumSaveRetriesExceeded,
    TooManyRequestsError,
    WaybackError
)


class WaybackSaveTester:
    """Classe per testare le funzionalità dell'API Save."""
    
    def __init__(self, user_agent: Optional[str] = None, max_tries: int = 3):
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        self.max_tries = max_tries
        self.test_urls = [
            "https://httpbin.org/json",  # API semplice che cambia
            "https://httpbin.org/uuid",  # Genera UUID casuali
            "https://example.com",      # Sito statico
        ]
        self.save_results: List[Any] = []
    
    def print_separator(self, title: str):
        """Stampa un separatore con titolo."""
        print("\n" + "="*60)
        print(f" {title} ")
        print("="*60)
    
    def test_save_url(self, url: str, description: str = "") -> Optional[dict]:
        """Testa il salvataggio di un singolo URL."""
        print(f"\n💾 Salvando: {url}")
        if description:
            print(f"   📝 Descrizione: {description}")
        
        try:
            # Crea l'istanza dell'API Save
            save_api = WaybackMachineSaveAPI(url, self.user_agent, self.max_tries)
            
            print(f"   ⏳ Avvio processo di salvataggio...")
            start_time = time.time()
            
            # Esegui il salvataggio
            archive_url = save_api.save()
            
            end_time = time.time()
            duration = end_time - start_time
            
            # Raccogli informazioni sul salvataggio
            result = {
                'url': url,
                'archive_url': archive_url,
                'timestamp': save_api.timestamp(),
                'cached_save': save_api.cached_save,
                'status_code': save_api.status_code,
                'duration': duration,
                'headers': dict(save_api.headers) if save_api.headers else None
            }
            
            # Stampa i risultati
            print(f"   ✅ Salvataggio completato in {duration:.2f} secondi")
            print(f"   🔗 URL archivio: {archive_url}")
            print(f"   📅 Timestamp: {save_api.timestamp()}")
            print(f"   💾 Cached: {'Sì' if save_api.cached_save else 'No'}")
            print(f"   📊 Status Code: {save_api.status_code}")
            
            if save_api.cached_save:
                print(f"   ℹ️  Questo URL era già stato salvato di recente")
            else:
                print(f"   🆕 Nuovo salvataggio creato")
            
            self.save_results.append(result)
            return result
            
        except TooManyRequestsError as e:
            print(f"   ⚠️  Rate limit raggiunto: {e}")
            print(f"   💡 Suggerimento: Attendi qualche minuto prima di riprovare")
        except MaximumSaveRetriesExceeded as e:
            print(f"   ❌ Numero massimo di tentativi superato: {e}")
        except WaybackError as e:
            print(f"   ❌ Errore Wayback Machine: {e}")
        except Exception as e:
            print(f"   ❌ Errore imprevisto: {e}")
        
        return None
    
    def test_archive_url_property(self, url: str):
        """Testa la proprietà archive_url che può fare lazy loading."""
        print(f"\n🔍 Testando proprietà archive_url per: {url}")
        
        try:
            save_api = WaybackMachineSaveAPI(url, self.user_agent, self.max_tries)
            
            print(f"   📋 Prima chiamata alla proprietà archive_url...")
            start_time = time.time()
            archive_url1 = save_api.archive_url
            duration1 = time.time() - start_time
            
            print(f"   📋 Seconda chiamata alla proprietà archive_url...")
            start_time = time.time()
            archive_url2 = save_api.archive_url
            duration2 = time.time() - start_time
            
            print(f"   ✅ Prima chiamata: {duration1:.2f}s - {archive_url1}")
            print(f"   ✅ Seconda chiamata: {duration2:.2f}s - {archive_url2}")
            print(f"   📊 URLs identici: {'Sì' if archive_url1 == archive_url2 else 'No'}")
            print(f"   ⚡ Speedup cache: {duration1/duration2:.1f}x" if duration2 > 0 else "   ⚡ Cache istantanea")
            
        except Exception as e:
            print(f"   ❌ Errore nel test della proprietà: {e}")
    
    def test_save_with_different_max_tries(self, url: str):
        """Testa il salvataggio con diversi valori di max_tries."""
        print(f"\n🔄 Testando diversi valori di max_tries per: {url}")
        
        for tries in [1, 3, 5]:
            print(f"\n   🎯 Testando con max_tries = {tries}")
            try:
                save_api = WaybackMachineSaveAPI(url, self.user_agent, tries)
                start_time = time.time()
                archive_url = save_api.save()
                duration = time.time() - start_time
                
                print(f"      ✅ Successo in {duration:.2f}s: {archive_url}")
                
            except Exception as e:
                print(f"      ❌ Fallito con max_tries={tries}: {e}")
    
    def analyze_save_results(self):
        """Analizza i risultati dei salvataggi."""
        if not self.save_results:
            print("\n📊 Nessun risultato da analizzare")
            return
        
        self.print_separator("ANALISI RISULTATI SALVATAGGI")
        
        total_saves = len(self.save_results)
        cached_saves = sum(1 for r in self.save_results if r['cached_save'])
        new_saves = total_saves - cached_saves
        
        print(f"📈 Statistiche generali:")
        print(f"   🔢 Totale salvataggi: {total_saves}")
        print(f"   💾 Salvataggi cached: {cached_saves} ({cached_saves/total_saves*100:.1f}%)")
        print(f"   🆕 Nuovi salvataggi: {new_saves} ({new_saves/total_saves*100:.1f}%)")
        
        if self.save_results:
            avg_duration = sum(r['duration'] for r in self.save_results) / len(self.save_results)
            print(f"   ⏱️  Durata media: {avg_duration:.2f} secondi")
        
        print(f"\n📋 Dettagli per URL:")
        for i, result in enumerate(self.save_results, 1):
            print(f"   {i}. {result['url']}")
            print(f"      📅 {result['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"      ⏱️  {result['duration']:.2f}s")
            print(f"      💾 {'Cached' if result['cached_save'] else 'Nuovo'}")
    
    def test_timestamp_functionality(self, url: str):
        """Testa la funzionalità timestamp."""
        print(f"\n📅 Testando funzionalità timestamp per: {url}")
        
        try:
            save_api = WaybackMachineSaveAPI(url, self.user_agent)
            
            # Salva l'URL
            archive_url = save_api.save()
            timestamp = save_api.timestamp()
            
            print(f"   ✅ Timestamp ottenuto: {timestamp}")
            print(f"   📊 Tipo: {type(timestamp)}")
            print(f"   🕐 Formato ISO: {timestamp.isoformat()}")
            print(f"   🌍 UTC: {timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}")
            
            # Verifica che il timestamp sia recente (entro gli ultimi 10 minuti)
            now = datetime.utcnow()
            time_diff = abs((now - timestamp).total_seconds())
            
            if time_diff < 600:  # 10 minuti
                print(f"   ✅ Timestamp recente: {time_diff:.0f} secondi fa")
            else:
                print(f"   ⚠️  Timestamp non recente: {time_diff:.0f} secondi fa")
            
        except Exception as e:
            print(f"   ❌ Errore nel test timestamp: {e}")
    
    def run_comprehensive_test(self, url: str, description: str = ""):
        """Esegue un test completo per un singolo URL."""
        self.print_separator(f"TEST COMPLETO SAVE API: {url}")
        
        # Test salvataggio base
        result = self.test_save_url(url, description)
        
        if result:
            # Test proprietà archive_url
            self.test_archive_url_property(url)
            
            # Test timestamp
            self.test_timestamp_functionality(url)
        
        # Test con diversi max_tries (solo per il primo URL per evitare spam)
        if url == self.test_urls[0]:
            self.test_save_with_different_max_tries(url)
    
    def run_all_tests(self):
        """Esegue tutti i test per tutti gli URL."""
        self.print_separator("AVVIO TEST DELLE API SAVE")
        print(f"User Agent: {self.user_agent}")
        print(f"Max Tries: {self.max_tries}")
        print(f"URL di test: {len(self.test_urls)}")
        
        descriptions = [
            "API JSON che restituisce dati casuali",
            "Generatore di UUID casuali", 
            "Sito web statico di esempio"
        ]
        
        for i, (url, desc) in enumerate(zip(self.test_urls, descriptions), 1):
            print(f"\n🚀 Test {i}/{len(self.test_urls)}")
            self.run_comprehensive_test(url, desc)
            
            # Pausa tra i test per evitare rate limiting
            if i < len(self.test_urls):
                print("\n⏳ Pausa di 5 secondi per evitare rate limiting...")
                time.sleep(5)
        
        # Analizza i risultati
        self.analyze_save_results()
        
        self.print_separator("TUTTI I TEST SAVE COMPLETATI")


def main():
    """Funzione principale."""
    print("💾 Wayback Machine Save API Tester")
    print("===================================")
    print("⚠️  ATTENZIONE: Questo script salverà realmente URL nella Wayback Machine")
    print("   Usa responsabilmente per evitare spam o rate limiting")
    
    # Crea il tester
    tester = WaybackSaveTester(max_tries=3)
    
    # Esegui tutti i test
    tester.run_all_tests()
    
    print("\n✨ Test Save API completati con successo!")
    print("💡 Suggerimento: Controlla gli URL salvati visitandoli nel browser")


if __name__ == "__main__":
    main()