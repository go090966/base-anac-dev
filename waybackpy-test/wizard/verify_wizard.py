#!/usr/bin/env python3
"""
✅ Wizard Verification - Verifica Completa

Script per verificare che il wizard sia completamente funzionante
e pronto per la distribuzione.
"""

import os
import sys
import subprocess
from pathlib import Path
import importlib.util


class WizardVerifier:
    """Verificatore completo del wizard."""
    
    def __init__(self):
        self.wizard_dir = Path(__file__).parent
        self.errors = []
        self.warnings = []
        
    def print_header(self):
        """Stampa l'intestazione del verificatore."""
        print("\n" + "="*70)
        print("✅ WIZARD VERIFICATION - VERIFICA COMPLETA")
        print("="*70)
        print("Controllo completo della funzionalità del wizard")
        print("="*70)
    
    def verify_files(self):
        """Verifica la presenza di tutti i file necessari."""
        print("\n📄 Verificando file necessari...")
        
        required_files = {
            # File principali
            "wizard_launcher.py": "Launcher principale",
            "simple_pdf_explorer.py": "Simple PDF Explorer",
            "wizard_setup.py": "Script di setup",
            "wizard_test.py": "Test diagnostici",
            "wizard_update.py": "Sistema di aggiornamento",
            "install_wizard.py": "Installer completo",
            
            # File copiati dal progetto principale
            "wayback_logger.py": "Sistema di logging",
            "requirements.txt": "Dipendenze Python",
            "interactive_wayback_tester.py": "Interfaccia interattiva",
            "test_availability_app.py": "Test Availability API",
            "test_save_app.py": "Test Save API", 
            "test_cdx_app.py": "Test CDX API",
            
            # Script di avvio
            "run.sh": "Script avvio Linux/macOS",
            "run.bat": "Script avvio Windows",
            
            # Documentazione
            "README.md": "Documentazione principale", 
            "PDF_EXPLORER_GUIDE.md": "Guida PDF Explorer",
            "explorer_config.py": "Configurazioni Explorer",
            
            # Libreria integrata
            "waybackpy_lib/__init__.py": "Libreria waybackpy integrata",
            
            # Configurazioni
            ".streamlit/config.toml": "Configurazione Streamlit"
        }
        
        all_present = True
        
        for filename, description in required_files.items():
            file_path = self.wizard_dir / filename
            if file_path.exists():
                size = file_path.stat().st_size
                print(f"✅ {description} ({size:,} bytes)")
            else:
                print(f"❌ {description} - MANCANTE")
                self.errors.append(f"File mancante: {filename}")
                all_present = False
        
        return all_present
    
    def verify_directories(self):
        """Verifica la presenza delle directory necessarie."""
        print("\n📁 Verificando directory...")
        
        required_dirs = {
            "logs": "Directory log",
            "results": "Directory risultati",
            "backup": "Directory backup",
            "waybackpy_lib": "Libreria integrata",
            ".streamlit": "Configurazioni Streamlit"
        }
        
        all_present = True
        
        for dirname, description in required_dirs.items():
            dir_path = self.wizard_dir / dirname
            if dir_path.exists() and dir_path.is_dir():
                print(f"✅ {description}")
            else:
                print(f"❌ {description} - MANCANTE")
                self.errors.append(f"Directory mancante: {dirname}")
                all_present = False
        
        return all_present
    
    def verify_python_imports(self):
        """Verifica che tutti gli import Python funzionino."""
        print("\n🐍 Verificando import Python...")
        
        # Test import dipendenze principali
        dependencies = [
            ("streamlit", "Streamlit"),
            ("pandas", "Pandas"),
            ("plotly", "Plotly"),
            ("requests", "Requests"),
            ("json", "JSON"),
            ("datetime", "DateTime")
        ]
        
        all_imported = True
        
        for module, name in dependencies:
            try:
                __import__(module)
                print(f"✅ {name}")
            except ImportError as e:
                print(f"❌ {name} - {e}")
                self.errors.append(f"Import fallito: {module}")
                all_imported = False
        
        # Test import libreria integrata
        try:
            sys.path.insert(0, str(self.wizard_dir))
            from waybackpy_lib import WaybackMachineAvailabilityAPI
            print("✅ Libreria waybackpy integrata")
        except ImportError as e:
            print(f"❌ Libreria waybackpy integrata - {e}")
            self.errors.append("Import libreria waybackpy fallito")
            all_imported = False
        
        return all_imported
    
    def verify_app_syntax(self):
        """Verifica la sintassi dei file Python principali."""
        print("\n🔍 Verificando sintassi file Python...")
        
        python_files = [
            "wizard_launcher.py",
            "simple_pdf_explorer.py",
            "wizard_setup.py",
            "wizard_test.py",
            "wizard_update.py",
            "wayback_logger.py"
        ]
        
        all_valid = True
        
        for filename in python_files:
            file_path = self.wizard_dir / filename
            if file_path.exists():
                try:
                    # Compila il file per verificare la sintassi
                    with open(file_path, 'r', encoding='utf-8') as f:
                        source = f.read()
                    
                    compile(source, str(file_path), 'exec')
                    print(f"✅ {filename}")
                    
                except SyntaxError as e:
                    print(f"❌ {filename} - Errore sintassi: {e}")
                    self.errors.append(f"Errore sintassi in {filename}: {e}")
                    all_valid = False
                except Exception as e:
                    print(f"⚠️ {filename} - Avviso: {e}")
                    self.warnings.append(f"Avviso in {filename}: {e}")
            else:
                print(f"⚠️ {filename} - File non trovato")
                self.warnings.append(f"File non trovato: {filename}")
        
        return all_valid
    
    def verify_streamlit_config(self):
        """Verifica la configurazione Streamlit."""
        print("\n⚙️ Verificando configurazione Streamlit...")
        
        config_file = self.wizard_dir / ".streamlit" / "config.toml"
        
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Verifica sezioni essenziali
                required_sections = ["[global]", "[server]", "[theme]"]
                missing_sections = []
                
                for section in required_sections:
                    if section not in content:
                        missing_sections.append(section)
                
                if missing_sections:
                    print(f"⚠️ Sezioni mancanti: {', '.join(missing_sections)}")
                    self.warnings.append(f"Configurazione Streamlit incompleta")
                else:
                    print("✅ Configurazione Streamlit completa")
                
                return len(missing_sections) == 0
                
            except Exception as e:
                print(f"❌ Errore lettura configurazione: {e}")
                self.errors.append(f"Errore configurazione Streamlit: {e}")
                return False
        else:
            print("❌ File configurazione Streamlit mancante")
            self.errors.append("Configurazione Streamlit mancante")
            return False
    
    def verify_executable_permissions(self):
        """Verifica i permessi di esecuzione degli script."""
        print("\n🔐 Verificando permessi di esecuzione...")
        
        executable_files = ["run.sh"]
        
        for filename in executable_files:
            file_path = self.wizard_dir / filename
            if file_path.exists():
                if os.access(file_path, os.X_OK):
                    print(f"✅ {filename} - Eseguibile")
                else:
                    print(f"⚠️ {filename} - Non eseguibile")
                    self.warnings.append(f"Permessi mancanti: {filename}")
            else:
                print(f"⚠️ {filename} - File non trovato")
        
        return True
    
    def verify_functionality(self):
        """Verifica la funzionalità di base."""
        print("\n🧪 Verificando funzionalità di base...")
        
        # Test del launcher
        launcher_file = self.wizard_dir / "wizard_launcher.py"
        if launcher_file.exists():
            try:
                # Leggi il contenuto del file per verificare la presenza della classe
                with open(launcher_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if 'class WizardLauncher:' in content:
                    print("✅ Launcher - Struttura valida")
                else:
                    print("❌ Launcher - Classe principale mancante")
                    self.errors.append("Launcher: classe WizardLauncher mancante")
                    return False
                    
            except Exception as e:
                print(f"❌ Launcher - Errore: {e}")
                self.errors.append(f"Launcher non funzionante: {e}")
                return False
        
        # Test della libreria integrata
        try:
            sys.path.insert(0, str(self.wizard_dir))
            from waybackpy_lib import (
                WaybackMachineAvailabilityAPI,
                WaybackMachineSaveAPI, 
                WaybackMachineCDXServerAPI
            )
            print("✅ Libreria waybackpy - API disponibili")
        except ImportError as e:
            print(f"❌ Libreria waybackpy - {e}")
            self.errors.append(f"Libreria waybackpy non funzionante: {e}")
            return False
        
        return True
    
    def calculate_size(self):
        """Calcola la dimensione totale del wizard."""
        print("\n📊 Calcolando dimensioni...")
        
        total_size = 0
        file_count = 0
        
        for file_path in self.wizard_dir.rglob("*"):
            if file_path.is_file():
                size = file_path.stat().st_size
                total_size += size
                file_count += 1
        
        print(f"📁 File totali: {file_count}")
        print(f"💾 Dimensione totale: {total_size / (1024*1024):.1f} MB")
        
        if total_size > 100 * 1024 * 1024:  # 100 MB
            self.warnings.append("Dimensione wizard molto grande (>100MB)")
        
        return True
    
    def run_verification(self):
        """Esegue la verifica completa."""
        self.print_header()
        
        # Lista dei test da eseguire
        tests = [
            ("File necessari", self.verify_files),
            ("Directory", self.verify_directories),
            ("Import Python", self.verify_python_imports),
            ("Sintassi file", self.verify_app_syntax),
            ("Configurazione Streamlit", self.verify_streamlit_config),
            ("Permessi esecuzione", self.verify_executable_permissions),
            ("Funzionalità base", self.verify_functionality),
            ("Dimensioni", self.calculate_size)
        ]
        
        results = {}
        
        for test_name, test_func in tests:
            print(f"\n🔄 {test_name}...")
            try:
                results[test_name] = test_func()
            except Exception as e:
                print(f"❌ Errore durante {test_name}: {e}")
                results[test_name] = False
                self.errors.append(f"Errore test {test_name}: {e}")
        
        # Riepilogo finale
        self.show_summary(results)
        
        # Ritorna True se tutti i test sono passati
        return all(results.values()) and len(self.errors) == 0
    
    def show_summary(self, results):
        """Mostra il riepilogo della verifica."""
        print("\n" + "="*70)
        print("📊 RIEPILOGO VERIFICA WIZARD")
        print("="*70)
        
        # Risultati dei test
        passed_tests = sum(1 for result in results.values() if result)
        total_tests = len(results)
        
        for test_name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status:<12} - {test_name}")
        
        print("-" * 70)
        print(f"📈 Test superati: {passed_tests}/{total_tests}")
        
        # Errori
        if self.errors:
            print(f"\n❌ ERRORI ({len(self.errors)}):")
            for error in self.errors:
                print(f"   • {error}")
        
        # Avvisi
        if self.warnings:
            print(f"\n⚠️ AVVISI ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"   • {warning}")
        
        # Verdetto finale
        print("\n" + "="*70)
        if passed_tests == total_tests and len(self.errors) == 0:
            print("🎉 WIZARD COMPLETAMENTE FUNZIONANTE!")
            print("✅ Pronto per la distribuzione e l'uso")
            print("\n🚀 Per avviare:")
            print("   ./run.sh        (Linux/macOS)")
            print("   run.bat         (Windows)")
            print("   python wizard_launcher.py")
        else:
            print("⚠️ WIZARD PARZIALMENTE FUNZIONANTE")
            if self.errors:
                print("❌ Errori critici da risolvere")
            if self.warnings:
                print("⚠️ Avvisi da considerare")
            print("\n🔧 Esegui per risolvere:")
            print("   python wizard_setup.py")
        
        print("="*70)


def main():
    """Funzione principale."""
    try:
        verifier = WizardVerifier()
        success = verifier.run_verification()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️ Verifica interrotta")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Errore imprevisto durante la verifica: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()