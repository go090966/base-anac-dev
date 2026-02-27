#!/usr/bin/env python3
"""
Script di Avvio per i Test delle API Wayback Machine

Questo script fornisce un menu per eseguire tutti i test disponibili:
- Test individuali per ogni API
- Interfaccia interattiva
- Test completi automatici
"""

import sys
import os
import subprocess
from pathlib import Path


def print_header():
    """Stampa l'intestazione del launcher."""
    print("\n" + "="*60)
    print("🚀 WAYBACK MACHINE API TEST LAUNCHER")
    print("="*60)
    print("Scegli quale test eseguire:")
    print("="*60)


def print_menu():
    """Stampa il menu principale."""
    print("\n📋 MENU TEST DISPONIBILI")
    print("-" * 35)
    print("1. 🔍 Test Availability API")
    print("2. 💾 Test Save API")
    print("3. 📸 Test CDX API")
    print("4. 🎮 Interfaccia Interattiva")
    print("5. 🔧 Test Completo Automatico")
    print("6. 📁 Mostra Struttura Progetto")
    print("0. 🚪 Esci")
    print("-" * 35)


def run_script(script_name: str, description: str):
    """Esegue uno script Python."""
    script_path = Path(script_name)
    
    if not script_path.exists():
        print(f"❌ File {script_name} non trovato")
        return False
    
    print(f"\n🚀 Avviando {description}...")
    print(f"📄 File: {script_name}")
    print("-" * 50)
    
    try:
        # Esegui lo script
        result = subprocess.run(
            [sys.executable, script_name],
            cwd=os.getcwd(),
            check=False
        )
        
        print("-" * 50)
        if result.returncode == 0:
            print(f"✅ {description} completato con successo")
        else:
            print(f"⚠️  {description} terminato con codice {result.returncode}")
        
        return result.returncode == 0
        
    except KeyboardInterrupt:
        print(f"\n⏹️  {description} interrotto dall'utente")
        return False
    except Exception as e:
        print(f"❌ Errore nell'esecuzione di {description}: {e}")
        return False


def run_all_tests():
    """Esegue tutti i test in sequenza."""
    tests = [
        ("test_availability_app.py", "Test Availability API"),
        ("test_save_app.py", "Test Save API"),
        ("test_cdx_app.py", "Test CDX API")
    ]
    
    print("\n🔧 ESECUZIONE TEST COMPLETO")
    print("=" * 40)
    
    results = []
    
    for script, description in tests:
        print(f"\n📋 {description}")
        success = run_script(script, description)
        results.append((description, success))
        
        if not success:
            print(f"⚠️  Errore in {description}")
        
        input("\n⏎ Premi Invio per continuare al prossimo test...")
    
    # Riepilogo finale
    print("\n" + "="*50)
    print("📊 RIEPILOGO RISULTATI TEST")
    print("="*50)
    
    for description, success in results:
        status = "✅ SUCCESSO" if success else "❌ ERRORE"
        print(f"{status:<12} - {description}")
    
    successful = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"\n📈 Risultato: {successful}/{total} test completati con successo")
    
    if successful == total:
        print("🎉 Tutti i test sono stati eseguiti correttamente!")
    else:
        print("⚠️  Alcuni test hanno riscontrato problemi")


def show_project_structure():
    """Mostra la struttura del progetto."""
    print("\n📁 STRUTTURA PROGETTO")
    print("=" * 30)
    
    current_dir = Path(".")
    
    # File Python principali
    python_files = list(current_dir.glob("*.py"))
    
    if python_files:
        print("\n🐍 FILE PYTHON:")
        for file in sorted(python_files):
            size = file.stat().st_size
            print(f"   📄 {file.name:<30} ({size:,} bytes)")
    
    # Directory waybackpy
    wayback_dir = current_dir / "waybackpy-master"
    if wayback_dir.exists():
        print(f"\n📦 LIBRERIA WAYBACKPY:")
        print(f"   📁 {wayback_dir.name}/")
        
        wayback_py_dir = wayback_dir / "waybackpy"
        if wayback_py_dir.exists():
            py_files = list(wayback_py_dir.glob("*.py"))
            for file in sorted(py_files[:5]):  # Mostra solo i primi 5
                print(f"      📄 {file.name}")
            if len(py_files) > 5:
                print(f"      ... e altri {len(py_files) - 5} file")
    
    # File di configurazione
    config_files = ["requirements.txt", "README.md", ".gitignore"]
    existing_configs = [f for f in config_files if Path(f).exists()]
    
    if existing_configs:
        print("\n⚙️  FILE DI CONFIGURAZIONE:")
        for file in existing_configs:
            print(f"   📄 {file}")
    
    print("\n💡 SUGGERIMENTI:")
    print("   - Inizia con l'interfaccia interattiva (opzione 4)")
    print("   - Usa i test individuali per debug specifici")
    print("   - Il test completo esegue tutti i test in sequenza")


def main():
    """Funzione principale del launcher."""
    print_header()
    
    while True:
        print_menu()
        choice = input("\nScelta: ").strip()
        
        if choice == '1':
            run_script("test_availability_app.py", "Test Availability API")
        
        elif choice == '2':
            run_script("test_save_app.py", "Test Save API")
        
        elif choice == '3':
            run_script("test_cdx_app.py", "Test CDX API")
        
        elif choice == '4':
            run_script("interactive_wayback_tester.py", "Interfaccia Interattiva")
        
        elif choice == '5':
            run_all_tests()
        
        elif choice == '6':
            show_project_structure()
        
        elif choice == '0':
            print("\n👋 Arrivederci!")
            break
        
        else:
            print("❌ Scelta non valida. Riprova.")
        
        if choice != '0':
            input("\n⏎ Premi Invio per tornare al menu principale...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Uscita forzata. Arrivederci!")
    except Exception as e:
        print(f"\n❌ Errore imprevisto: {e}")