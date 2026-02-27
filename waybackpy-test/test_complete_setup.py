#!/usr/bin/env python3
"""
Test Completo del Setup

Questo script verifica che tutte le componenti dell'applicazione
Wayback Machine API Tester siano configurate correttamente.
"""

import sys
import os
import time
from pathlib import Path


def print_header():
    """Stampa l'intestazione del test."""
    print("\n" + "="*60)
    print("🧪 TEST COMPLETO WAYBACK MACHINE API TESTER")
    print("="*60)
    print("Verifica che tutte le componenti siano funzionanti")
    print("="*60)


def test_python_version():
    """Testa la versione di Python."""
    print("\n🐍 Test versione Python...")
    
    if sys.version_info >= (3, 7):
        print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
        return True
    else:
        print(f"❌ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} (richiesto 3.7+)")
        return False


def test_dependencies():
    """Testa le dipendenze principali."""
    print("\n📦 Test dipendenze...")
    
    dependencies = [
        ("streamlit", "Streamlit"),
        ("pandas", "Pandas"),
        ("plotly", "Plotly"),
        ("requests", "Requests"),
        ("json", "JSON (built-in)"),
        ("datetime", "DateTime (built-in)")
    ]
    
    all_ok = True
    
    for module, name in dependencies:
        try:
            __import__(module)
            print(f"✅ {name}")
        except ImportError:
            print(f"❌ {name} - NON INSTALLATO")
            all_ok = False
    
    return all_ok


def test_waybackpy():
    """Testa la libreria waybackpy."""
    print("\n📚 Test libreria waybackpy...")
    
    wayback_dir = Path("waybackpy-master")
    if not wayback_dir.exists():
        print("❌ Directory waybackpy-master non trovata")
        return False
    
    try:
        sys.path.insert(0, str(wayback_dir))
        
        # Test import delle API principali
        from waybackpy.availability_api import WaybackMachineAvailabilityAPI
        print("✅ Availability API")
        
        from waybackpy.save_api import WaybackMachineSaveAPI
        print("✅ Save API")
        
        from waybackpy.cdx_api import WaybackMachineCDXServerAPI
        print("✅ CDX API")
        
        from waybackpy.exceptions import WaybackError
        print("✅ Exceptions")
        
        return True
    
    except ImportError as e:
        print(f"❌ Errore importazione: {e}")
        return False


def test_project_files():
    """Testa la presenza dei file del progetto."""
    print("\n📄 Test file del progetto...")
    
    required_files = [
        ("streamlit_app.py", "Applicazione Streamlit principale"),
        ("wayback_logger.py", "Sistema di logging"),
        ("interactive_wayback_tester.py", "Interfaccia interattiva"),
        ("run_tests.py", "Launcher principale"),
        ("requirements.txt", "File dipendenze"),
        ("README.md", "Documentazione"),
        ("setup.py", "Script di setup"),
        ("start_app.py", "Script di avvio rapido")
    ]
    
    all_ok = True
    
    for filename, description in required_files:
        file_path = Path(filename)
        if file_path.exists():
            size = file_path.stat().st_size
            print(f"✅ {description} ({size:,} bytes)")
        else:
            print(f"❌ {description} - FILE MANCANTE")
            all_ok = False
    
    return all_ok


def test_directories():
    """Testa la presenza delle directory necessarie."""
    print("\n📁 Test directory...")
    
    directories = [
        ("logs", "Directory log"),
        ("waybackpy-master", "Libreria waybackpy"),
        (".streamlit", "Configurazioni Streamlit"),
        ("Risultati", "Directory risultati")
    ]
    
    all_ok = True
    
    for dirname, description in directories:
        dir_path = Path(dirname)
        if dir_path.exists() and dir_path.is_dir():
            print(f"✅ {description}")
        else:
            print(f"❌ {description} - DIRECTORY MANCANTE")
            all_ok = False
    
    return all_ok


def test_logger_functionality():
    """Testa il sistema di logging."""
    print("\n📊 Test sistema di logging...")
    
    try:
        from wayback_logger import get_logger, WaybackAPILogger
        
        # Crea un logger di test
        logger = get_logger(log_level="INFO")
        print("✅ Logger creato")
        
        # Test log di una chiamata API fittizia
        logger.log_api_call(
            api_type="test",
            method="test_method",
            url="https://example.com",
            success=True,
            response_time=0.5,
            apply_rate_limit=False  # Evita il rate limiting nei test
        )
        print("✅ Log API call")
        
        # Test metriche
        metrics = logger.get_metrics_summary()
        if 'total_api_calls' in metrics:
            print("✅ Metriche generate")
        else:
            print("❌ Metriche non generate")
            return False
        
        return True
    
    except Exception as e:
        print(f"❌ Errore nel sistema di logging: {e}")
        return False


def test_api_functionality():
    """Testa le funzionalità API di base (senza chiamate reali)."""
    print("\n🌐 Test funzionalità API...")
    
    try:
        # Test creazione oggetti API
        sys.path.insert(0, str(Path("waybackpy-master")))
        
        from waybackpy.availability_api import WaybackMachineAvailabilityAPI
        from waybackpy.save_api import WaybackMachineSaveAPI
        from waybackpy.cdx_api import WaybackMachineCDXServerAPI
        
        # Test creazione istanze (senza chiamate API)
        test_url = "https://example.com"
        user_agent = "Test Agent"
        
        availability_api = WaybackMachineAvailabilityAPI(test_url, user_agent)
        print("✅ Availability API istanziata")
        
        save_api = WaybackMachineSaveAPI(test_url, user_agent)
        print("✅ Save API istanziata")
        
        cdx_api = WaybackMachineCDXServerAPI(test_url, user_agent)
        print("✅ CDX API istanziata")
        
        return True
    
    except Exception as e:
        print(f"❌ Errore nelle API: {e}")
        return False


def test_streamlit_app():
    """Testa che l'app Streamlit possa essere importata."""
    print("\n🎨 Test applicazione Streamlit...")
    
    try:
        # Aggiungi il path per waybackpy
        sys.path.insert(0, str(Path("waybackpy-master")))
        
        # Test import dell'app (senza eseguirla)
        import streamlit_app
        print("✅ Streamlit app importata")
        
        # Verifica che le funzioni principali esistano
        required_functions = [
            'main',
            'show_dashboard',
            'show_availability_api',
            'show_save_api',
            'show_cdx_api',
            'show_analytics',
            'show_settings'
        ]
        
        for func_name in required_functions:
            if hasattr(streamlit_app, func_name):
                print(f"✅ Funzione {func_name}")
            else:
                print(f"❌ Funzione {func_name} mancante")
                return False
        
        return True
    
    except Exception as e:
        print(f"❌ Errore nell'app Streamlit: {e}")
        return False


def run_performance_test():
    """Esegue un test di performance di base."""
    print("\n⚡ Test performance...")
    
    try:
        # Test velocità import
        start_time = time.time()
        
        import pandas as pd
        import plotly.express as px
        sys.path.insert(0, str(Path("waybackpy-master")))
        from waybackpy.availability_api import WaybackMachineAvailabilityAPI
        
        import_time = time.time() - start_time
        
        print(f"✅ Import completati in {import_time:.2f}s")
        
        if import_time < 5.0:
            print("✅ Performance import: BUONA")
        elif import_time < 10.0:
            print("⚠️ Performance import: ACCETTABILE")
        else:
            print("❌ Performance import: LENTA")
            return False
        
        return True
    
    except Exception as e:
        print(f"❌ Errore nel test performance: {e}")
        return False


def show_summary(results):
    """Mostra il riepilogo dei test."""
    print("\n" + "="*60)
    print("📊 RIEPILOGO TEST")
    print("="*60)
    
    total_tests = len(results)
    passed_tests = sum(1 for result in results.values() if result)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:<10} - {test_name}")
    
    print("-" * 60)
    print(f"📈 Risultato: {passed_tests}/{total_tests} test superati")
    
    if passed_tests == total_tests:
        print("\n🎉 TUTTI I TEST SUPERATI!")
        print("✅ L'applicazione è pronta per l'uso")
        print("\n🚀 Per iniziare:")
        print("   python start_app.py")
    else:
        print(f"\n⚠️ {total_tests - passed_tests} test falliti")
        print("💡 Esegui: python setup.py")
    
    print("="*60)


def main():
    """Funzione principale del test."""
    print_header()
    
    # Esegui tutti i test
    results = {
        "Versione Python": test_python_version(),
        "Dipendenze": test_dependencies(),
        "Libreria waybackpy": test_waybackpy(),
        "File del progetto": test_project_files(),
        "Directory": test_directories(),
        "Sistema di logging": test_logger_functionality(),
        "Funzionalità API": test_api_functionality(),
        "Applicazione Streamlit": test_streamlit_app(),
        "Performance": run_performance_test()
    }
    
    # Mostra riepilogo
    show_summary(results)
    
    # Ritorna True se tutti i test sono passati
    return all(results.values())


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️ Test interrotto dall'utente")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Errore imprevisto durante i test: {e}")
        sys.exit(1)