#!/usr/bin/env python3
"""
Demo Pratico - Wayback Machine Toolkit
Esempi concreti di utilizzo di tutte le funzionalità
"""

import sys
import os
import time
from datetime import datetime, timedelta

# Aggiungi il percorso per waybackpy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'waybackpy-master'))

try:
    from waybackpy.availability_api import WaybackMachineAvailabilityAPI
    from waybackpy.save_api import WaybackMachineSaveAPI
    from waybackpy.cdx_api import WaybackMachineCDXServerAPI
    from waybackpy.exceptions import WaybackError
except ImportError as e:
    print(f"❌ Errore nell'importazione di waybackpy: {e}")
    print("💡 Esegui prima: python setup.py")
    sys.exit(1)

def print_header(title):
    """Stampa un header formattato."""
    print("\n" + "="*60)
    print(f"🎯 {title}")
    print("="*60)

def print_step(step, description):
    """Stampa un passo della demo."""
    print(f"\n📋 Passo {step}: {description}")
    print("-" * 40)

def demo_availability_api():
    """Demo dell'Availability API."""
    print_header("DEMO AVAILABILITY API - Trovare Archivi")
    
    # URL di test noti per avere archivi
    test_urls = [
        "https://example.com",
        "https://github.com", 
        "https://python.org"
    ]
    
    user_agent = "Mozilla/5.0 (compatible; WaybackDemo/1.0)"
    
    for i, url in enumerate(test_urls, 1):
        print_step(i, f"Test con {url}")
        
        try:
            # Crea l'API
            api = WaybackMachineAvailabilityAPI(url, user_agent=user_agent)
            
            print(f"🔍 Cercando archivio più recente per: {url}")
            
            # Trova archivio più recente
            newest = api.newest()
            
            if newest:
                print(f"✅ Trovato!")
                print(f"   📅 Data: {newest.timestamp}")
                print(f"   🔗 URL Archivio: {newest.archive_url}")
                print(f"   🌐 URL Originale: {newest.url}")
            else:
                print(f"❌ Nessun archivio trovato")
                
        except Exception as e:
            print(f"❌ Errore: {str(e)}")
        
        # Pausa per rate limiting
        if i < len(test_urls):
            print("⏳ Attesa 4 secondi per rate limiting...")
            time.sleep(4)

def demo_cdx_api():
    """Demo della CDX API."""
    print_header("DEMO CDX API - Esplorare Snapshot Storici")
    
    url = "https://example.com"
    user_agent = "Mozilla/5.0 (compatible; WaybackDemo/1.0)"
    
    print_step(1, f"Ricerca snapshot per {url}")
    
    try:
        # Configura ricerca per ultimo anno
        end_date = datetime.now()
        start_date = end_date - timedelta(days=365)
        
        api = WaybackMachineCDXServerAPI(
            url=url,
            user_agent=user_agent,
            start_timestamp=start_date.strftime("%Y%m%d"),
            end_timestamp=end_date.strftime("%Y%m%d"),
            limit="10"
        )
        
        print(f"🔍 Cercando snapshot dal {start_date.strftime('%Y-%m-%d')} al {end_date.strftime('%Y-%m-%d')}")
        
        snapshots = list(api.snapshots())
        
        if snapshots:
            print(f"✅ Trovati {len(snapshots)} snapshot!")
            print("\n📊 Primi 5 risultati:")
            
            for i, snapshot in enumerate(snapshots[:5], 1):
                # Formatta timestamp
                timestamp = snapshot.timestamp
                if len(timestamp) >= 14:
                    dt = datetime.strptime(timestamp[:14], '%Y%m%d%H%M%S')
                    formatted_date = dt.strftime('%Y-%m-%d %H:%M:%S')
                else:
                    formatted_date = timestamp
                
                print(f"   {i}. 📅 {formatted_date}")
                print(f"      🌐 {snapshot.original}")
                print(f"      📄 {snapshot.mimetype}")
                print(f"      🔢 Status: {snapshot.statuscode}")
                print()
        else:
            print("❌ Nessun snapshot trovato nel periodo specificato")
            
    except Exception as e:
        print(f"❌ Errore: {str(e)}")

def demo_save_api():
    """Demo della Save API (solo simulazione)."""
    print_header("DEMO SAVE API - Salvare Pagine (Simulazione)")
    
    print("⚠️  NOTA: Il Save API è commentato per evitare spam")
    print("    In un uso reale, decommentare il codice seguente:")
    
    print("""
    # Esempio di codice per Save API:
    
    url = "https://httpbin.org/json"  # URL che cambia contenuto
    user_agent = "Mozilla/5.0 (compatible; WaybackDemo/1.0)"
    
    try:
        api = WaybackMachineSaveAPI(url, user_agent=user_agent)
        print(f"💾 Salvando: {url}")
        
        result = api.save()
        
        if result:
            print("✅ Salvato con successo!")
            print(f"   🔗 URL Archivio: {result.archive_url}")
            print(f"   📅 Timestamp: {result.timestamp}")
        else:
            print("❌ Salvataggio fallito")
            
    except Exception as e:
        print(f"❌ Errore: {str(e)}")
    """)
    
    print("\n💡 Per testare realmente il Save API:")
    print("   1. Decommentare il codice sopra")
    print("   2. Usare URL che cambiano contenuto (es: API, news)")
    print("   3. Attendere 30+ secondi per il completamento")
    print("   4. Rispettare i rate limits (max 1 salvataggio ogni 5 minuti)")

def demo_pdf_scanner():
    """Demo del PDF Scanner."""
    print_header("DEMO PDF SCANNER - Trovare Documenti PDF")
    
    print("📄 Il PDF Scanner usa la CDX API con filtri specifici")
    print("   per trovare solo file PDF negli archivi.")
    
    # Esempio di URL che spesso contengono PDF
    pdf_urls = [
        "https://www.sec.gov/*",
        "https://www.governo.it/*", 
        "https://www.mit.edu/*"
    ]
    
    print("\n🎯 URL consigliati per trovare PDF:")
    for i, url in enumerate(pdf_urls, 1):
        print(f"   {i}. {url}")
        
    print("\n💡 Come usare il PDF Scanner:")
    print("   1. Avvia: streamlit run 'Ricerca Cartografica/simple_pdf_tester.py'")
    print("   2. Inserisci URL con wildcard (*)")
    print("   3. Imposta range temporale")
    print("   4. Clicca 'Cerca PDF'")
    print("   5. Scarica i PDF trovati")
    
    print("\n⚠️  Suggerimenti:")
    print("   - Usa sempre /* alla fine dell'URL")
    print("   - I siti governativi hanno più PDF")
    print("   - Limita il range temporale per risultati più rapidi")

def demo_logging_e_metriche():
    """Demo del sistema di logging."""
    print_header("DEMO LOGGING E METRICHE")
    
    print("📊 Il sistema di logging traccia automaticamente:")
    print("   ✅ Tutte le chiamate API")
    print("   ✅ Tempi di risposta")
    print("   ✅ Successi e fallimenti")
    print("   ✅ Rate limiting automatico")
    
    print("\n📁 File di log creati:")
    print("   📄 logs/wayback_api_YYYYMMDD.log - Log giornalieri")
    print("   📊 logs/metrics.json - Metriche aggregate")
    
    print("\n🚦 Rate Limiting Automatico:")
    print("   ⏱️  15 richieste per minuto massimo")
    print("   ⏳ 4 secondi di attesa tra richieste")
    print("   🔄 Retry automatico per errori temporanei")
    
    # Mostra esempio di log
    print("\n📋 Esempio di log:")
    print("""
    2024-01-15 10:30:15 | INFO | Richiesta API: availability per https://example.com
    2024-01-15 10:30:16 | INFO | ✅ Successo in 1.234s
    2024-01-15 10:30:20 | INFO | ⏳ Rate limiting: attesa di 4.0s
    2024-01-15 10:30:24 | INFO | 📊 Richiesta 2/15 nella finestra corrente
    """)

def demo_interfacce_multiple():
    """Demo delle diverse interfacce."""
    print_header("DEMO INTERFACCE MULTIPLE")
    
    interfaces = [
        {
            "nome": "🌐 Interfaccia Web Streamlit",
            "comando": "python start_app.py",
            "descrizione": "Interfaccia grafica moderna, ideale per principianti",
            "url": "http://localhost:8501",
            "caratteristiche": [
                "Dashboard con metriche",
                "Wizard guidato step-by-step", 
                "Grafici interattivi",
                "Export risultati CSV/JSON"
            ]
        },
        {
            "nome": "🖥️ Interfaccia Console",
            "comando": "python interactive_wayback_tester.py",
            "descrizione": "Menu testuale interattivo, per utenti tecnici",
            "url": "Terminale",
            "caratteristiche": [
                "Menu numerici semplici",
                "Gestione URL corrente",
                "Copia automatica negli appunti",
                "Formati data flessibili"
            ]
        },
        {
            "nome": "🔧 API Fullstack",
            "comando": "cd wayback_fullstack && python run.py",
            "descrizione": "Server API REST per integrazioni",
            "url": "http://localhost:5001",
            "caratteristiche": [
                "Endpoint unificato /api/wayback",
                "Validazione parametri robusta",
                "Documentazione integrata",
                "Risposte JSON strutturate"
            ]
        },
        {
            "nome": "📄 PDF Scanner Specializzato",
            "comando": "cd 'Ricerca Cartografica' && streamlit run simple_pdf_tester.py",
            "descrizione": "Interfaccia dedicata per ricerca PDF",
            "url": "http://localhost:8501",
            "caratteristiche": [
                "Focus specifico su PDF",
                "URL predefiniti governativi",
                "Download diretto file",
                "Filtri temporali semplificati"
            ]
        }
    ]
    
    for i, interface in enumerate(interfaces, 1):
        print(f"\n{i}. {interface['nome']}")
        print(f"   🚀 Avvio: {interface['comando']}")
        print(f"   📍 URL: {interface['url']}")
        print(f"   📝 {interface['descrizione']}")
        print("   ✨ Caratteristiche:")
        for caratteristica in interface['caratteristiche']:
            print(f"      • {caratteristica}")

def main():
    """Funzione principale della demo."""
    print("🎉 BENVENUTO NELLA DEMO PRATICA DEL WAYBACK MACHINE TOOLKIT!")
    print("Questa demo ti mostra come usare tutte le funzionalità con esempi concreti.")
    
    demos = [
        ("Availability API - Trovare Archivi", demo_availability_api),
        ("CDX API - Esplorare Snapshot", demo_cdx_api),
        ("Save API - Salvare Pagine", demo_save_api),
        ("PDF Scanner - Trovare Documenti", demo_pdf_scanner),
        ("Logging e Metriche", demo_logging_e_metriche),
        ("Interfacce Multiple", demo_interfacce_multiple)
    ]
    
    print(f"\n📋 Demo disponibili:")
    for i, (nome, _) in enumerate(demos, 1):
        print(f"   {i}. {nome}")
    print("   0. Esegui tutte le demo")
    print("   q. Esci")
    
    while True:
        try:
            scelta = input(f"\n🎯 Scegli demo (1-{len(demos)}, 0 per tutte, q per uscire): ").strip().lower()
            
            if scelta == 'q':
                print("👋 Arrivederci!")
                break
            elif scelta == '0':
                print("🚀 Eseguendo tutte le demo...")
                for nome, demo_func in demos:
                    demo_func()
                    input("\n⏸️  Premi INVIO per continuare alla prossima demo...")
                break
            else:
                demo_index = int(scelta) - 1
                if 0 <= demo_index < len(demos):
                    nome, demo_func = demos[demo_index]
                    demo_func()
                    input(f"\n✅ Demo '{nome}' completata. Premi INVIO per tornare al menu...")
                else:
                    print("❌ Scelta non valida")
        except (ValueError, KeyboardInterrupt):
            print("\n👋 Uscita...")
            break
    
    print("\n🎉 DEMO COMPLETATA!")
    print("\n📚 Prossimi passi:")
    print("   1. Leggi GUIDA_PRATICA_UTILIZZO.md per dettagli")
    print("   2. Prova le interfacce: python start_app.py")
    print("   3. Esplora il codice per personalizzazioni")
    print("   4. Controlla i log in logs/ per monitoraggio")

if __name__ == "__main__":
    main()