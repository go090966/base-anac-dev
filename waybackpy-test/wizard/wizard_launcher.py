#!/usr/bin/env python3
"""
🧙‍♂️ Wayback Machine API Tester - Wizard Launcher

Launcher principale per la versione wizard dell'applicazione.
Gestisce setup automatico, verifica dipendenze e avvio dell'interfaccia.
"""

import os
import sys
import subprocess
import time
from pathlib import Path


class WizardLauncher:
    """Launcher principale del wizard."""
    
    def __init__(self):
        self.wizard_dir = Path(__file__).parent
        self.setup_complete_file = self.wizard_dir / "logs" / ".wizard_setup_complete"
        
    def print_banner(self):
        """Stampa il banner del wizard."""
        print("\n" + "="*70)
        print("🧙‍♂️ WAYBACK MACHINE API TESTER - WIZARD EDITION")
        print("="*70)
        print("🚀 Versione autonoma e portatile")
        print("🌐 Setup automatico e interfaccia web integrata")
        print("📊 Test completi delle API Wayback Machine")
        print("="*70)
    
    def check_python_version(self):
        """Verifica la versione di Python."""
        print("\n🐍 Verificando Python...")
        
        if sys.version_info < (3, 7):
            print(f"❌ Python 3.7+ richiesto (trovato {sys.version_info.major}.{sys.version_info.minor})")
            print("💡 Scarica Python da: https://python.org/downloads/")
            return False
        
        print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
        return True
    
    def check_pip(self):
        """Verifica che pip sia disponibile."""
        print("🔧 Verificando pip...")
        
        try:
            subprocess.run([sys.executable, "-m", "pip", "--version"], 
                         check=True, capture_output=True)
            print("✅ pip disponibile")
            return True
        except subprocess.CalledProcessError:
            print("❌ pip non trovato")
            print("💡 Installando pip...")
            try:
                subprocess.run([sys.executable, "-m", "ensurepip", "--upgrade"], 
                             check=True)
                print("✅ pip installato")
                return True
            except subprocess.CalledProcessError:
                print("❌ Impossibile installare pip")
                return False
    
    def run_setup(self):
        """Esegue il setup del wizard."""
        print("\n🔧 Eseguendo setup wizard...")
        
        setup_script = self.wizard_dir / "wizard_setup.py"
        
        try:
            result = subprocess.run([
                sys.executable, str(setup_script)
            ], cwd=self.wizard_dir, check=True)
            
            # Marca il setup come completato
            self.setup_complete_file.parent.mkdir(exist_ok=True)
            self.setup_complete_file.touch()
            
            print("✅ Setup completato con successo!")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Setup fallito: {e}")
            return False
    
    def is_setup_needed(self):
        """Verifica se è necessario eseguire il setup."""
        
        # Controlla se il setup è già stato completato
        if self.setup_complete_file.exists():
            return False
        
        # Controlla se i file essenziali esistono
        essential_files = [
            "wizard_app.py",
            "wizard_logger.py", 
            "waybackpy_lib.py"
        ]
        
        for filename in essential_files:
            if not (self.wizard_dir / filename).exists():
                return True
        
        return False
    
    def launch_app(self):
        """Avvia l'applicazione Streamlit."""
        print("\n🚀 Avviando Simple PDF Explorer...")
        print("🌐 L'applicazione sarà disponibile su: http://localhost:8505")
        print("⏹️  Premi Ctrl+C per fermare")
        print("-" * 50)
        
        app_script = self.wizard_dir / "simple_pdf_explorer.py"
        
        try:
            # Cambia directory di lavoro
            os.chdir(self.wizard_dir)
            
            # Avvia Streamlit
            subprocess.run([
                sys.executable, "-m", "streamlit", "run", str(app_script),
                "--server.port", "8505",
                "--server.address", "localhost", 
                "--browser.gatherUsageStats", "false",
                "--server.headless", "true"
            ])
            
        except KeyboardInterrupt:
            print("\n👋 Applicazione fermata dall'utente")
        except FileNotFoundError:
            print("❌ Streamlit non trovato. Eseguendo setup...")
            if self.run_setup():
                self.launch_app()
        except Exception as e:
            print(f"❌ Errore nell'avvio: {e}")
    
    def show_menu(self):
        """Mostra il menu principale."""
        while True:
            print("\n📋 MENU WIZARD")
            print("-" * 30)
            print("1. 🌐 Avvia Interfaccia Web")
            print("2. 🔧 Esegui Setup")
            print("3. 🧪 Test Sistema")
            print("4. 📊 Informazioni")
            print("0. 🚪 Esci")
            print("-" * 30)
            
            choice = input("Scelta: ").strip()
            
            if choice == "1":
                self.launch_app()
            elif choice == "2":
                self.run_setup()
            elif choice == "3":
                self.run_tests()
            elif choice == "4":
                self.show_info()
            elif choice == "0":
                print("👋 Arrivederci!")
                break
            else:
                print("❌ Scelta non valida")
    
    def run_tests(self):
        """Esegue i test del sistema."""
        print("\n🧪 Eseguendo test sistema...")
        
        test_script = self.wizard_dir / "wizard_test.py"
        
        if test_script.exists():
            try:
                subprocess.run([sys.executable, str(test_script)], 
                             cwd=self.wizard_dir, check=True)
            except subprocess.CalledProcessError:
                print("❌ Alcuni test sono falliti")
        else:
            print("❌ Script di test non trovato")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def show_info(self):
        """Mostra informazioni sul sistema."""
        print("\n📊 INFORMAZIONI SISTEMA")
        print("=" * 40)
        print(f"🐍 Python: {sys.version}")
        print(f"📁 Directory Wizard: {self.wizard_dir}")
        print(f"🔧 Setup Completato: {'Sì' if self.setup_complete_file.exists() else 'No'}")
        print(f"💾 Spazio Disponibile: {self.get_disk_space()}")
        
        # Verifica dipendenze
        print("\n📦 DIPENDENZE:")
        deps = ["streamlit", "pandas", "plotly", "requests"]
        for dep in deps:
            try:
                __import__(dep)
                print(f"✅ {dep}")
            except ImportError:
                print(f"❌ {dep}")
        
        input("\n⏎ Premi Invio per continuare...")
    
    def get_disk_space(self):
        """Ottiene lo spazio disponibile su disco."""
        try:
            import shutil
            total, used, free = shutil.disk_usage(self.wizard_dir)
            return f"{free // (1024**3)} GB"
        except:
            return "N/A"
    
    def run(self):
        """Esegue il launcher principale."""
        self.print_banner()
        
        # Verifica Python
        if not self.check_python_version():
            input("\n⏎ Premi Invio per uscire...")
            return False
        
        # Verifica pip
        if not self.check_pip():
            input("\n⏎ Premi Invio per uscire...")
            return False
        
        # Setup se necessario
        if self.is_setup_needed():
            print("\n🔧 Primo avvio - setup necessario")
            if not self.run_setup():
                input("\n⏎ Premi Invio per uscire...")
                return False
        
        # Avvio diretto o menu
        if len(sys.argv) > 1 and sys.argv[1] == "--direct":
            self.launch_app()
        else:
            self.show_menu()
        
        return True


def main():
    """Funzione principale."""
    try:
        launcher = WizardLauncher()
        launcher.run()
    except KeyboardInterrupt:
        print("\n\n👋 Uscita forzata")
    except Exception as e:
        print(f"\n❌ Errore imprevisto: {e}")
        input("⏎ Premi Invio per uscire...")


if __name__ == "__main__":
    main()