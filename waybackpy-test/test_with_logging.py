#!/usr/bin/env python3
"""
Esempio di Test delle API Wayback con Logging Avanzato

Questo script dimostra come utilizzare il sistema di logging
per monitorare le chiamate API e gestire gli errori.
"""

import sys
import os
import time
from datetime import datetime

# Aggiungi il percorso della libreria waybackpy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'waybackpy-master'))

# Importa il sistema di logging
from wayback_logger import get_logger, get_error_handler, log_session_summary

try:
    from waybackpy.availability_api import WaybackMachineAvailabilityAPI
    from waybackpy.save_api import WaybackMachineSaveAPI
    from waybackpy.cdx_api import WaybackMachineCDXServerAPI
    from waybackpy.exceptions import (
        ArchiveNotInAvailabilityAPIResponse,
        TooManyRequestsError,
        NoCDXRecordFound,
        WaybackError
    )
except ImportError as e:
    print(f"❌ Errore nell'importazione di waybackpy: {e}")
    print("💡 Assicurati che la cartella waybackpy-master sia presente")
    sys.exit(1)


class LoggedWaybackTester:
    """Tester delle API Wayback con logging integrato."""
    
    def __init__(self, log_level: str = "INFO"):
        self.logger = get_logger(log_level=log_level)
        self.error_handler = get_error_handler(max_retries=2)
        
        self.user_agent = (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        
        self.test_urls = [
            "https://example.com",
            "https://github.com",
            "https://stackoverflow.com",
            "https://nonexistent-website-12345.com"  # URL che probabilmente non esiste
        ]
    
    def test_availability_api_with_logging(self):
        """Testa l'Availability API con logging completo."""
        print("\n🔍 TESTING AVAILABILITY API CON LOGGING")
        print("=" * 50)
        
        for url in self.test_urls:
            print(f"\n📋 Testando: {url}")
            
            try:
                api = WaybackMachineAvailabilityAPI(url, self.user_agent)
                
                # Test oldest con logging
                print("   🥇 Cercando archivio più vecchio...")
                start_time = time.time()
                
                try:
                    oldest = api.oldest()
                    response_time = time.time() - start_time
                    
                    self.logger.log_api_call(
                        api_type="availability",
                        method="oldest",
                        url=url,
                        success=True,
                        response_time=response_time,
                        result_data={
                            'archive_url': oldest.archive_url,
                            'timestamp': oldest.timestamp().isoformat()
                        }
                    )
                    
                    print(f"      ✅ Trovato: {oldest.timestamp().strftime('%Y-%m-%d')}")
                    
                except ArchiveNotInAvailabilityAPIResponse as e:
                    response_time = time.time() - start_time
                    self.logger.log_api_call(
                        api_type="availability",
                        method="oldest",
                        url=url,
                        success=False,
                        response_time=response_time,
                        error=e
                    )
                    print(f"      ❌ Nessun archivio trovato")
                
                # Test newest con logging
                print("   🆕 Cercando archivio più recente...")
                start_time = time.time()
                
                try:
                    newest = api.newest()
                    response_time = time.time() - start_time
                    
                    self.logger.log_api_call(
                        api_type="availability",
                        method="newest",
                        url=url,
                        success=True,
                        response_time=response_time,
                        result_data={
                            'archive_url': newest.archive_url,
                            'timestamp': newest.timestamp().isoformat()
                        }
                    )
                    
                    print(f"      ✅ Trovato: {newest.timestamp().strftime('%Y-%m-%d')}")
                    
                except ArchiveNotInAvailabilityAPIResponse as e:
                    response_time = time.time() - start_time
                    self.logger.log_api_call(
                        api_type="availability",
                        method="newest",
                        url=url,
                        success=False,
                        response_time=response_time,
                        error=e
                    )
                    print(f"      ❌ Nessun archivio trovato")
                
            except Exception as e:
                self.logger.log_api_call(
                    api_type="availability",
                    method="general",
                    url=url,
                    success=False,
                    response_time=0.0,
                    error=e
                )
                print(f"      ❌ Errore generale: {e}")
            
            # Pausa tra le richieste per evitare rate limiting
            time.sleep(1)
    
    def test_cdx_api_with_logging(self):
        """Testa la CDX API con logging completo."""
        print("\n📸 TESTING CDX API CON LOGGING")
        print("=" * 40)
        
        # Testa solo i primi 2 URL per non sovraccaricare
        for url in self.test_urls[:2]:
            print(f"\n📋 Testando CDX per: {url}")
            
            try:
                cdx = WaybackMachineCDXServerAPI(
                    url=url,
                    user_agent=self.user_agent,
                    limit="5"
                )
                
                # Test snapshots con logging
                print("   📸 Recuperando snapshot...")
                start_time = time.time()
                
                try:
                    snapshots = list(cdx.snapshots())
                    response_time = time.time() - start_time
                    
                    result_data = {
                        'count': len(snapshots),
                        'url': url
                    }
                    
                    if snapshots:
                        result_data['date_range'] = {
                            'oldest': snapshots[-1].datetime_timestamp.isoformat(),
                            'newest': snapshots[0].datetime_timestamp.isoformat()
                        }
                    
                    self.logger.log_api_call(
                        api_type="cdx",
                        method="snapshots",
                        url=url,
                        params={'limit': '5'},
                        success=True,
                        response_time=response_time,
                        result_data=result_data
                    )
                    
                    print(f"      ✅ Trovati {len(snapshots)} snapshot")
                    
                    if snapshots:
                        print(f"      📅 Range: {snapshots[-1].datetime_timestamp.strftime('%Y-%m-%d')} - {snapshots[0].datetime_timestamp.strftime('%Y-%m-%d')}")
                    
                except NoCDXRecordFound as e:
                    response_time = time.time() - start_time
                    self.logger.log_api_call(
                        api_type="cdx",
                        method="snapshots",
                        url=url,
                        params={'limit': '5'},
                        success=False,
                        response_time=response_time,
                        error=e
                    )
                    print(f"      ❌ Nessuno snapshot trovato")
                
            except Exception as e:
                self.logger.log_api_call(
                    api_type="cdx",
                    method="general",
                    url=url,
                    success=False,
                    response_time=0.0,
                    error=e
                )
                print(f"      ❌ Errore generale: {e}")
            
            time.sleep(1)
    
    def test_error_scenarios(self):
        """Testa scenari di errore per verificare il logging."""
        print("\n🚨 TESTING SCENARI DI ERRORE")
        print("=" * 35)
        
        # Test con URL malformato
        invalid_urls = [
            "not-a-url",
            "ftp://invalid-protocol.com",
            "https://",
            ""
        ]
        
        for invalid_url in invalid_urls:
            if not invalid_url:
                continue
                
            print(f"\n📋 Testando URL non valido: '{invalid_url}'")
            
            try:
                start_time = time.time()
                api = WaybackMachineAvailabilityAPI(invalid_url, self.user_agent)
                oldest = api.oldest()
                
                # Se arriviamo qui, è inaspettato
                response_time = time.time() - start_time
                self.logger.log_api_call(
                    api_type="availability",
                    method="oldest",
                    url=invalid_url,
                    success=True,
                    response_time=response_time,
                    result_data={'unexpected_success': True}
                )
                print(f"      🤔 Successo inaspettato")
                
            except Exception as e:
                response_time = time.time() - start_time
                self.logger.log_api_call(
                    api_type="availability",
                    method="oldest",
                    url=invalid_url,
                    success=False,
                    response_time=response_time,
                    error=e
                )
                print(f"      ✅ Errore atteso: {type(e).__name__}")
    
    def simulate_rate_limiting(self):
        """Simula scenari di rate limiting (solo per test, non eseguire troppo spesso)."""
        print("\n⚡ SIMULAZIONE RATE LIMITING")
        print("=" * 35)
        print("⚠️  Questo test può causare rate limiting reale!")
        
        confirm = input("Vuoi continuare? (s/n): ")
        if confirm.lower() != 's':
            print("❌ Test annullato")
            return
        
        # Fai molte richieste rapide per testare il rate limiting
        test_url = "https://example.com"
        
        for i in range(5):
            print(f"\n📋 Richiesta rapida #{i+1}")
            
            try:
                start_time = time.time()
                api = WaybackMachineAvailabilityAPI(test_url, self.user_agent)
                oldest = api.oldest()
                response_time = time.time() - start_time
                
                self.logger.log_api_call(
                    api_type="availability",
                    method="oldest",
                    url=test_url,
                    success=True,
                    response_time=response_time,
                    result_data={'rapid_request': i+1}
                )
                
                print(f"      ✅ Successo in {response_time:.2f}s")
                
            except TooManyRequestsError as e:
                response_time = time.time() - start_time
                self.logger.log_api_call(
                    api_type="availability",
                    method="oldest",
                    url=test_url,
                    success=False,
                    response_time=response_time,
                    error=e
                )
                print(f"      🚫 Rate limit raggiunto alla richiesta #{i+1}")
                break
            
            except Exception as e:
                response_time = time.time() - start_time
                self.logger.log_api_call(
                    api_type="availability",
                    method="oldest",
                    url=test_url,
                    success=False,
                    response_time=response_time,
                    error=e
                )
                print(f"      ❌ Errore: {e}")
            
            # Pausa molto breve per simulare richieste rapide
            time.sleep(0.1)
    
    def run_comprehensive_test(self):
        """Esegue tutti i test con logging completo."""
        print("\n" + "="*60)
        print("🧪 TEST COMPLETO DELLE API WAYBACK CON LOGGING")
        print("="*60)
        
        start_time = datetime.now()
        
        try:
            # Test delle API principali
            self.test_availability_api_with_logging()
            self.test_cdx_api_with_logging()
            
            # Test degli errori
            self.test_error_scenarios()
            
            # Test rate limiting (opzionale)
            print("\n❓ Vuoi testare il rate limiting? (può causare blocchi temporanei)")
            if input("Risposta (s/n): ").lower() == 's':
                self.simulate_rate_limiting()
            
        except KeyboardInterrupt:
            print("\n⏹️  Test interrotto dall'utente")
        
        except Exception as e:
            print(f"\n❌ Errore durante i test: {e}")
            self.logger.log_api_call(
                api_type="test",
                method="comprehensive_test",
                url="N/A",
                success=False,
                response_time=0.0,
                error=e
            )
        
        finally:
            # Mostra sempre il report finale
            end_time = datetime.now()
            duration = end_time - start_time
            
            print(f"\n⏱️  Durata test: {duration}")
            print("\n" + "="*60)
            print("📊 REPORT FINALE DELLA SESSIONE")
            print("="*60)
            
            log_session_summary()


def main():
    """Funzione principale."""
    print("🚀 Avvio Test Wayback API con Logging Avanzato")
    
    # Chiedi il livello di logging
    print("\n📋 Seleziona il livello di logging:")
    print("1. INFO (normale)")
    print("2. DEBUG (dettagliato)")
    print("3. WARNING (solo errori importanti)")
    
    choice = input("\nScelta (default: 1): ").strip() or "1"
    
    log_levels = {"1": "INFO", "2": "DEBUG", "3": "WARNING"}
    log_level = log_levels.get(choice, "INFO")
    
    print(f"\n🔧 Configurazione logging: {log_level}")
    
    # Crea e avvia il tester
    tester = LoggedWaybackTester(log_level=log_level)
    tester.run_comprehensive_test()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Uscita forzata. Arrivederci!")
    except Exception as e:
        print(f"\n❌ Errore imprevisto: {e}")
        import traceback
        traceback.print_exc()