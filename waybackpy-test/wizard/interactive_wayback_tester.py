#!/usr/bin/env python3
"""
Interfaccia Interattiva per Testare le API di Wayback Machine

Questa applicazione fornisce un'interfaccia utente semplice per testare
tutte le funzionalità delle API di waybackpy:
- Availability API (archivi più vecchi, recenti, vicini)
- Save API (salvataggio di nuovi URL)
- CDX API (ricerca snapshot storici)
"""

import sys
import os
import time
from datetime import datetime
from typing import Optional

# Aggiungi il percorso della libreria waybackpy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'waybackpy-master'))

try:
    from waybackpy.availability_api import WaybackMachineAvailabilityAPI
    from waybackpy.save_api import WaybackMachineSaveAPI
    from waybackpy.cdx_api import WaybackMachineCDXServerAPI
    from waybackpy.exceptions import (
        ArchiveNotInAvailabilityAPIResponse,
        InvalidJSONInAvailabilityAPIResponse,
        MaximumSaveRetriesExceeded,
        TooManyRequestsError,
        NoCDXRecordFound,
        WaybackError
    )
except ImportError as e:
    print(f"❌ Errore nell'importazione di waybackpy: {e}")
    print("💡 Assicurati che la cartella waybackpy-master sia presente")
    sys.exit(1)


class InteractiveWaybackTester:
    """Interfaccia interattiva per testare le API di Wayback Machine."""
    
    def __init__(self):
        self.user_agent = (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        self.current_url = ""
    
    def print_header(self):
        """Stampa l'intestazione dell'applicazione."""
        print("\n" + "="*60)
        print("🌐 WAYBACK MACHINE API TESTER INTERATTIVO")
        print("="*60)
        print("Testa tutte le funzionalità delle API di Wayback Machine")
        print("Sviluppato per esplorare archivi web storici")
        print("="*60)
    
    def print_menu(self):
        """Stampa il menu principale."""
        print("\n📋 MENU PRINCIPALE")
        print("-" * 30)
        print("1. 🔍 Availability API - Trova archivi")
        print("2. 💾 Save API - Salva URL")
        print("3. 📸 CDX API - Esplora snapshot")
        print("4. ⚙️  Impostazioni")
        print("5. ❓ Aiuto")
        print("0. 🚪 Esci")
        print("-" * 30)
        if self.current_url:
            print(f"🔗 URL corrente: {self.current_url}")
        else:
            print("🔗 Nessun URL impostato")
    
    def get_url_input(self, prompt: str = "Inserisci URL") -> str:
        """Ottiene un URL dall'utente con validazione base."""
        while True:
            url = input(f"\n{prompt}: ").strip()
            
            if not url:
                print("❌ URL non può essere vuoto")
                continue
            
            # Aggiungi https:// se manca il protocollo
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
                print(f"💡 URL modificato in: {url}")
            
            return url
    
    def get_date_input(self, prompt: str = "Inserisci data") -> Optional[datetime]:
        """Ottiene una data dall'utente."""
        print(f"\n{prompt} (formato: YYYY-MM-DD o YYYY-MM o YYYY):")
        date_str = input("> ").strip()
        
        if not date_str:
            return None
        
        try:
            # Prova diversi formati
            if len(date_str) == 4:  # YYYY
                return datetime(int(date_str), 1, 1)
            elif len(date_str) == 7:  # YYYY-MM
                year, month = date_str.split('-')
                return datetime(int(year), int(month), 1)
            elif len(date_str) == 10:  # YYYY-MM-DD
                year, month, day = date_str.split('-')
                return datetime(int(year), int(month), int(day))
            else:
                print("❌ Formato data non valido")
                return None
        except ValueError:
            print("❌ Data non valida")
            return None
    
    def availability_api_menu(self):
        """Menu per l'Availability API."""
        if not self.current_url:
            self.current_url = self.get_url_input("URL da testare")
        
        while True:
            print("\n🔍 AVAILABILITY API")
            print("-" * 25)
            print("1. 🥇 Trova archivio più vecchio")
            print("2. 🆕 Trova archivio più recente")
            print("3. 📅 Trova archivio vicino a data")
            print("4. 🔄 Cambia URL")
            print("0. ⬅️  Torna al menu principale")
            
            choice = input("\nScelta: ").strip()
            
            if choice == '1':
                self.test_oldest_archive()
            elif choice == '2':
                self.test_newest_archive()
            elif choice == '3':
                self.test_near_archive()
            elif choice == '4':
                self.current_url = self.get_url_input("Nuovo URL")
            elif choice == '0':
                break
            else:
                print("❌ Scelta non valida")
    
    def test_oldest_archive(self):
        """Testa la ricerca dell'archivio più vecchio."""
        print(f"\n🔍 Cercando l'archivio più vecchio per: {self.current_url}")
        
        try:
            api = WaybackMachineAvailabilityAPI(self.current_url, self.user_agent)
            print("⏳ Ricerca in corso...")
            
            oldest = api.oldest()
            
            print("\n✅ ARCHIVIO PIÙ VECCHIO TROVATO:")
            print(f"📅 Data: {oldest.timestamp().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"🔗 URL: {oldest.archive_url}")
            
            age = datetime.utcnow() - oldest.timestamp()
            print(f"⏰ Età: {age.days} giorni ({age.days // 365} anni)")
            
            # Chiedi se aprire nel browser
            if input("\n🌐 Vuoi copiare l'URL negli appunti? (s/n): ").lower() == 's':
                try:
                    import subprocess
                    subprocess.run(['pbcopy'], input=oldest.archive_url.encode(), check=True)
                    print("✅ URL copiato negli appunti!")
                except:
                    print(f"📋 Copia manualmente: {oldest.archive_url}")
            
        except ArchiveNotInAvailabilityAPIResponse:
            print("❌ Nessun archivio trovato")
        except Exception as e:
            print(f"❌ Errore: {e}")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def test_newest_archive(self):
        """Testa la ricerca dell'archivio più recente."""
        print(f"\n🔍 Cercando l'archivio più recente per: {self.current_url}")
        
        try:
            api = WaybackMachineAvailabilityAPI(self.current_url, self.user_agent)
            print("⏳ Ricerca in corso...")
            
            newest = api.newest()
            
            print("\n✅ ARCHIVIO PIÙ RECENTE TROVATO:")
            print(f"📅 Data: {newest.timestamp().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"🔗 URL: {newest.archive_url}")
            
            time_diff = datetime.utcnow() - newest.timestamp()
            if time_diff.days > 0:
                print(f"⏰ Archiviato {time_diff.days} giorni fa")
            else:
                print(f"⏰ Archiviato {time_diff.seconds // 3600} ore fa")
            
        except ArchiveNotInAvailabilityAPIResponse:
            print("❌ Nessun archivio trovato")
        except Exception as e:
            print(f"❌ Errore: {e}")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def test_near_archive(self):
        """Testa la ricerca di archivi vicini a una data."""
        target_date = self.get_date_input("Data target")
        if not target_date:
            return
        
        print(f"\n🔍 Cercando archivi vicini al {target_date.strftime('%Y-%m-%d')}")
        
        try:
            api = WaybackMachineAvailabilityAPI(self.current_url, self.user_agent)
            print("⏳ Ricerca in corso...")
            
            near = api.near(
                year=target_date.year,
                month=target_date.month,
                day=target_date.day
            )
            
            print("\n✅ ARCHIVIO VICINO TROVATO:")
            print(f"📅 Data: {near.timestamp().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"🔗 URL: {near.archive_url}")
            
            diff = abs((near.timestamp() - target_date).days)
            print(f"📏 Distanza dalla data target: {diff} giorni")
            
        except ArchiveNotInAvailabilityAPIResponse:
            print("❌ Nessun archivio trovato vicino alla data")
        except Exception as e:
            print(f"❌ Errore: {e}")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def save_api_menu(self):
        """Menu per la Save API."""
        print("\n💾 SAVE API")
        print("-" * 15)
        print("⚠️  ATTENZIONE: Questa funzione salverà realmente l'URL")
        print("   nella Wayback Machine. Usa responsabilmente.")
        
        url = self.get_url_input("URL da salvare")
        
        confirm = input(f"\n❓ Confermi il salvataggio di '{url}'? (s/n): ")
        if confirm.lower() != 's':
            print("❌ Salvataggio annullato")
            return
        
        try:
            save_api = WaybackMachineSaveAPI(url, self.user_agent)
            print("\n⏳ Salvataggio in corso... (può richiedere tempo)")
            
            start_time = time.time()
            archive_url = save_api.save()
            duration = time.time() - start_time
            
            print("\n✅ SALVATAGGIO COMPLETATO!")
            print(f"🔗 URL archivio: {archive_url}")
            print(f"📅 Timestamp: {save_api.timestamp().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"⏱️  Durata: {duration:.2f} secondi")
            print(f"💾 Cached: {'Sì' if save_api.cached_save else 'No'}")
            
            if save_api.cached_save:
                print("ℹ️  Questo URL era già stato salvato di recente")
            
        except TooManyRequestsError:
            print("❌ Rate limit raggiunto. Riprova tra qualche minuto.")
        except MaximumSaveRetriesExceeded:
            print("❌ Numero massimo di tentativi superato")
        except Exception as e:
            print(f"❌ Errore: {e}")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def cdx_api_menu(self):
        """Menu per la CDX API."""
        if not self.current_url:
            self.current_url = self.get_url_input("URL da esplorare")
        
        while True:
            print("\n📸 CDX API")
            print("-" * 15)
            print("1. 📋 Lista snapshot base")
            print("2. 🕐 Snapshot in periodo temporale")
            print("3. 🥇 Snapshot più vecchio")
            print("4. 🆕 Snapshot più recente")
            print("5. 📅 Snapshot vicino a data")
            print("6. 🔄 Cambia URL")
            print("0. ⬅️  Torna al menu principale")
            
            choice = input("\nScelta: ").strip()
            
            if choice == '1':
                self.test_basic_snapshots()
            elif choice == '2':
                self.test_time_filtered_snapshots()
            elif choice == '3':
                self.test_cdx_oldest()
            elif choice == '4':
                self.test_cdx_newest()
            elif choice == '5':
                self.test_cdx_near()
            elif choice == '6':
                self.current_url = self.get_url_input("Nuovo URL")
            elif choice == '0':
                break
            else:
                print("❌ Scelta non valida")
    
    def test_basic_snapshots(self):
        """Testa il recupero base di snapshot."""
        limit_str = input("\nNumero di snapshot da recuperare (default 10): ").strip()
        limit = int(limit_str) if limit_str.isdigit() else 10
        
        print(f"\n📸 Recuperando {limit} snapshot per: {self.current_url}")
        
        try:
            cdx = WaybackMachineCDXServerAPI(
                url=self.current_url,
                user_agent=self.user_agent,
                limit=str(limit)
            )
            
            print("⏳ Ricerca in corso...")
            snapshots = list(cdx.snapshots())
            
            if not snapshots:
                print("❌ Nessuno snapshot trovato")
                return
            
            print(f"\n✅ Trovati {len(snapshots)} snapshot:")
            
            for i, snapshot in enumerate(snapshots[:10], 1):  # Mostra max 10
                print(f"\n{i}. 📅 {snapshot.datetime_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
                print(f"   🔗 {snapshot.original}")
                print(f"   📊 Status: {snapshot.statuscode}")
                print(f"   📏 Size: {snapshot.length} bytes")
                print(f"   🎭 MIME: {snapshot.mimetype}")
            
            if len(snapshots) > 10:
                print(f"\n... e altri {len(snapshots) - 10} snapshot")
            
        except NoCDXRecordFound:
            print("❌ Nessun record CDX trovato")
        except Exception as e:
            print(f"❌ Errore: {e}")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def test_time_filtered_snapshots(self):
        """Testa snapshot con filtri temporali."""
        print("\n📅 Inserisci il periodo temporale:")
        start_date = self.get_date_input("Data inizio")
        end_date = self.get_date_input("Data fine")
        
        if not start_date or not end_date:
            print("❌ Date non valide")
            return
        
        # Converti in formato wayback
        start_ts = start_date.strftime('%Y%m%d')
        end_ts = end_date.strftime('%Y%m%d')
        
        print(f"\n🔍 Cercando snapshot dal {start_ts} al {end_ts}")
        
        try:
            cdx = WaybackMachineCDXServerAPI(
                url=self.current_url,
                user_agent=self.user_agent,
                start_timestamp=start_ts,
                end_timestamp=end_ts,
                limit="10"
            )
            
            snapshots = list(cdx.snapshots())
            
            if snapshots:
                print(f"\n✅ Trovati {len(snapshots)} snapshot nel periodo")
                for i, snapshot in enumerate(snapshots[:5], 1):
                    print(f"{i}. {snapshot.datetime_timestamp.strftime('%Y-%m-%d')} - Status: {snapshot.statuscode}")
            else:
                print("❌ Nessuno snapshot trovato nel periodo")
            
        except Exception as e:
            print(f"❌ Errore: {e}")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def test_cdx_oldest(self):
        """Testa il recupero dello snapshot più vecchio via CDX."""
        print(f"\n🔍 Cercando lo snapshot più vecchio per: {self.current_url}")
        
        try:
            cdx = WaybackMachineCDXServerAPI(url=self.current_url, user_agent=self.user_agent)
            oldest = cdx.oldest()
            
            print("\n✅ SNAPSHOT PIÙ VECCHIO:")
            print(f"📅 Data: {oldest.datetime_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"🔗 URL: {oldest.original}")
            print(f"📊 Status: {oldest.statuscode}")
            print(f"📏 Size: {oldest.length} bytes")
            
        except NoCDXRecordFound:
            print("❌ Nessuno snapshot trovato")
        except Exception as e:
            print(f"❌ Errore: {e}")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def test_cdx_newest(self):
        """Testa il recupero dello snapshot più recente via CDX."""
        print(f"\n🔍 Cercando lo snapshot più recente per: {self.current_url}")
        
        try:
            cdx = WaybackMachineCDXServerAPI(url=self.current_url, user_agent=self.user_agent)
            newest = cdx.newest()
            
            print("\n✅ SNAPSHOT PIÙ RECENTE:")
            print(f"📅 Data: {newest.datetime_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"🔗 URL: {newest.original}")
            print(f"📊 Status: {newest.statuscode}")
            print(f"📏 Size: {newest.length} bytes")
            
        except NoCDXRecordFound:
            print("❌ Nessuno snapshot trovato")
        except Exception as e:
            print(f"❌ Errore: {e}")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def test_cdx_near(self):
        """Testa il recupero di snapshot vicini a una data via CDX."""
        target_date = self.get_date_input("Data target")
        if not target_date:
            return
        
        print(f"\n🔍 Cercando snapshot vicini al {target_date.strftime('%Y-%m-%d')}")
        
        try:
            cdx = WaybackMachineCDXServerAPI(url=self.current_url, user_agent=self.user_agent)
            near = cdx.near(
                year=target_date.year,
                month=target_date.month,
                day=target_date.day
            )
            
            print("\n✅ SNAPSHOT VICINO:")
            print(f"📅 Data: {near.datetime_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"🔗 URL: {near.original}")
            print(f"📊 Status: {near.statuscode}")
            
            diff = abs((near.datetime_timestamp - target_date).days)
            print(f"📏 Distanza: {diff} giorni")
            
        except NoCDXRecordFound:
            print("❌ Nessuno snapshot trovato")
        except Exception as e:
            print(f"❌ Errore: {e}")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def settings_menu(self):
        """Menu delle impostazioni."""
        while True:
            print("\n⚙️  IMPOSTAZIONI")
            print("-" * 20)
            print(f"1. 🌐 User Agent: {self.user_agent[:50]}...")
            print(f"2. 🔗 URL corrente: {self.current_url or 'Nessuno'}")
            print("3. 🔄 Reset impostazioni")
            print("0. ⬅️  Torna al menu principale")
            
            choice = input("\nScelta: ").strip()
            
            if choice == '1':
                new_ua = input("\nNuovo User Agent: ").strip()
                if new_ua:
                    self.user_agent = new_ua
                    print("✅ User Agent aggiornato")
            elif choice == '2':
                self.current_url = self.get_url_input("Nuovo URL corrente")
            elif choice == '3':
                self.user_agent = (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                )
                self.current_url = ""
                print("✅ Impostazioni ripristinate")
            elif choice == '0':
                break
            else:
                print("❌ Scelta non valida")
    
    def show_help(self):
        """Mostra l'aiuto."""
        print("\n❓ AIUTO")
        print("=" * 50)
        print("\n🔍 AVAILABILITY API:")
        print("   - Trova archivi esistenti di un URL")
        print("   - Cerca per data specifica o più vecchio/recente")
        print("\n💾 SAVE API:")
        print("   - Salva un nuovo URL nella Wayback Machine")
        print("   - ⚠️  Usa responsabilmente per evitare spam")
        print("\n📸 CDX API:")
        print("   - Esplora tutti gli snapshot storici")
        print("   - Filtra per periodo temporale")
        print("   - Analizza pattern di archiviazione")
        print("\n💡 SUGGERIMENTI:")
        print("   - Inizia sempre con Availability API")
        print("   - Usa CDX API per analisi dettagliate")
        print("   - Rispetta i rate limits delle API")
        print("\n🌐 FORMATI URL SUPPORTATI:")
        print("   - https://example.com")
        print("   - example.com (aggiunge automaticamente https://)")
        print("\n📅 FORMATI DATA:")
        print("   - 2020 (anno)")
        print("   - 2020-06 (anno-mese)")
        print("   - 2020-06-15 (anno-mese-giorno)")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def run(self):
        """Esegue l'interfaccia interattiva."""
        self.print_header()
        
        while True:
            self.print_menu()
            choice = input("\nScelta: ").strip()
            
            if choice == '1':
                self.availability_api_menu()
            elif choice == '2':
                self.save_api_menu()
            elif choice == '3':
                self.cdx_api_menu()
            elif choice == '4':
                self.settings_menu()
            elif choice == '5':
                self.show_help()
            elif choice == '0':
                print("\n👋 Arrivederci!")
                break
            else:
                print("❌ Scelta non valida. Riprova.")


def main():
    """Funzione principale."""
    try:
        tester = InteractiveWaybackTester()
        tester.run()
    except KeyboardInterrupt:
        print("\n\n👋 Uscita forzata. Arrivederci!")
    except Exception as e:
        print(f"\n❌ Errore imprevisto: {e}")
        print("💡 Riavvia l'applicazione per continuare")


if __name__ == "__main__":
    main()