#!/usr/bin/env python3
"""
🔄 Wizard Update - Aggiornamento Automatico

Script per aggiornare il wizard con le ultime funzionalità.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
from datetime import datetime


class WizardUpdater:
    """Gestore degli aggiornamenti del wizard."""
    
    def __init__(self):
        self.wizard_dir = Path(__file__).parent
        self.parent_dir = self.wizard_dir.parent
        self.backup_dir = self.wizard_dir / "backup"
        
    def print_header(self):
        """Stampa l'intestazione dell'updater."""
        print("\n" + "="*60)
        print("🔄 WIZARD UPDATE - AGGIORNAMENTO AUTOMATICO")
        print("="*60)
        print("Aggiorna il wizard con le ultime funzionalità")
        print("="*60)
    
    def create_backup(self):
        """Crea un backup della configurazione attuale."""
        print("\n💾 Creando backup...")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.backup_dir / f"wizard_backup_{timestamp}"
        
        try:
            # Crea directory di backup
            backup_path.mkdir(parents=True, exist_ok=True)
            
            # File da salvare nel backup
            backup_files = [
                "wizard_app.py",
                "wizard_logger.py", 
                "waybackpy_lib/__init__.py",
                "config",
                "logs"
            ]
            
            for item in backup_files:
                source = self.wizard_dir / item
                if source.exists():
                    if source.is_file():
                        shutil.copy2(source, backup_path / item)
                    else:
                        shutil.copytree(source, backup_path / item, dirs_exist_ok=True)
            
            print(f"✅ Backup creato in: {backup_path}")
            return True
            
        except Exception as e:
            print(f"❌ Errore nel backup: {e}")
            return False
    
    def update_from_parent(self):
        """Aggiorna i file dal progetto principale."""
        print("\n🔄 Aggiornando file dal progetto principale...")
        
        # Mappatura file sorgente -> destinazione
        file_mappings = {
            "streamlit_app.py": "wizard_app.py",
            "wayback_logger.py": "wizard_logger.py",
            "requirements.txt": "requirements.txt"
        }
        
        for source_name, target_name in file_mappings.items():
            source_file = self.parent_dir / source_name
            target_file = self.wizard_dir / target_name
            
            if source_file.exists():
                try:
                    # Leggi il contenuto del file sorgente
                    with open(source_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Applica modifiche specifiche per il wizard
                    if source_name == "streamlit_app.py":
                        content = self.adapt_streamlit_app(content)
                    
                    # Scrivi il file aggiornato
                    with open(target_file, 'w', encoding='utf-8') as f:
                        f.write(content)
                    
                    print(f"✅ Aggiornato: {target_name}")
                    
                except Exception as e:
                    print(f"❌ Errore aggiornando {target_name}: {e}")
                    return False
            else:
                print(f"⚠️ File sorgente non trovato: {source_name}")
        
        return True
    
    def adapt_streamlit_app(self, content: str) -> str:
        """Adatta il contenuto di streamlit_app.py per il wizard."""
        
        # Modifica gli import per usare la libreria integrata
        adaptations = [
            ("from waybackpy.availability_api import WaybackMachineAvailabilityAPI",
             "from waybackpy_lib import WaybackMachineAvailabilityAPI"),
            ("from waybackpy.save_api import WaybackMachineSaveAPI", 
             "from waybackpy_lib import WaybackMachineSaveAPI"),
            ("from waybackpy.cdx_api import WaybackMachineCDXServerAPI",
             "from waybackpy_lib import WaybackMachineCDXServerAPI"),
            ("from waybackpy.exceptions import WaybackError",
             "from waybackpy_lib import WaybackError"),
            ("from wayback_logger import",
             "from wizard_logger import")
        ]
        
        for old, new in adaptations:
            content = content.replace(old, new)
        
        return content
    
    def update_waybackpy_lib(self):
        """Aggiorna la libreria waybackpy integrata."""
        print("\n📚 Aggiornando libreria waybackpy...")
        
        # Verifica se esiste una versione più recente nel progetto principale
        parent_wayback = self.parent_dir / "waybackpy-master"
        
        if parent_wayback.exists():
            print("ℹ️ Libreria waybackpy trovata nel progetto principale")
            print("💡 La libreria integrata rimane invariata per compatibilità")
        else:
            print("ℹ️ Nessun aggiornamento necessario per la libreria")
        
        return True
    
    def update_dependencies(self):
        """Aggiorna le dipendenze Python."""
        print("\n📦 Aggiornando dipendenze...")
        
        try:
            # Aggiorna pip
            subprocess.run([
                sys.executable, "-m", "pip", "install", "--upgrade", "pip"
            ], check=True, capture_output=True)
            
            # Aggiorna le dipendenze dal requirements.txt
            req_file = self.wizard_dir / "requirements.txt"
            if req_file.exists():
                subprocess.run([
                    sys.executable, "-m", "pip", "install", "-r", str(req_file), "--upgrade"
                ], check=True, capture_output=True)
                
                print("✅ Dipendenze aggiornate")
            else:
                print("⚠️ File requirements.txt non trovato")
            
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Errore nell'aggiornamento dipendenze: {e}")
            return False
    
    def cleanup_old_files(self):
        """Pulisce file vecchi e temporanei."""
        print("\n🧹 Pulizia file temporanei...")
        
        # Directory e file da pulire
        cleanup_items = [
            "logs/*.log",
            "__pycache__",
            "*.pyc",
            ".DS_Store"
        ]
        
        cleaned_count = 0
        
        for pattern in cleanup_items:
            if "*" in pattern:
                # Usa glob per pattern
                for item in self.wizard_dir.rglob(pattern.split("/")[-1]):
                    try:
                        if item.is_file():
                            item.unlink()
                        elif item.is_dir():
                            shutil.rmtree(item)
                        cleaned_count += 1
                    except:
                        pass
            else:
                # File/directory specifici
                item = self.wizard_dir / pattern
                if item.exists():
                    try:
                        if item.is_file():
                            item.unlink()
                        elif item.is_dir():
                            shutil.rmtree(item)
                        cleaned_count += 1
                    except:
                        pass
        
        print(f"✅ {cleaned_count} elementi puliti")
        return True
    
    def verify_update(self):
        """Verifica che l'aggiornamento sia andato a buon fine."""
        print("\n🧪 Verificando aggiornamento...")
        
        # Esegui test diagnostici
        test_script = self.wizard_dir / "wizard_test.py"
        
        if test_script.exists():
            try:
                result = subprocess.run([
                    sys.executable, str(test_script)
                ], cwd=self.wizard_dir, capture_output=True, text=True)
                
                if result.returncode == 0:
                    print("✅ Verifica completata con successo")
                    return True
                else:
                    print("❌ Verifica fallita")
                    print(result.stdout)
                    return False
                    
            except Exception as e:
                print(f"❌ Errore nella verifica: {e}")
                return False
        else:
            print("⚠️ Script di test non trovato")
            return True
    
    def run_update(self):
        """Esegue l'aggiornamento completo."""
        self.print_header()
        
        print("🔍 Verificando aggiornamenti disponibili...")
        
        # Controlla se il progetto principale esiste
        if not self.parent_dir.exists():
            print("❌ Progetto principale non trovato")
            return False
        
        # Conferma dall'utente
        response = input("\n❓ Procedere con l'aggiornamento? (s/n): ").lower()
        if response != 's':
            print("❌ Aggiornamento annullato")
            return False
        
        # Esegui i passi dell'aggiornamento
        steps = [
            ("Backup configurazione", self.create_backup),
            ("Aggiornamento file", self.update_from_parent),
            ("Aggiornamento libreria", self.update_waybackpy_lib),
            ("Aggiornamento dipendenze", self.update_dependencies),
            ("Pulizia file", self.cleanup_old_files),
            ("Verifica finale", self.verify_update)
        ]
        
        for step_name, step_func in steps:
            print(f"\n🔄 {step_name}...")
            if not step_func():
                print(f"❌ Errore in: {step_name}")
                return False
        
        print("\n" + "="*60)
        print("🎉 AGGIORNAMENTO COMPLETATO CON SUCCESSO!")
        print("="*60)
        print("\n🚀 Il wizard è stato aggiornato all'ultima versione")
        print("💾 Backup salvato nella cartella backup/")
        print("\n🧙‍♂️ Per avviare il wizard aggiornato:")
        print("   python wizard_launcher.py")
        print("="*60)
        
        return True


def main():
    """Funzione principale."""
    try:
        updater = WizardUpdater()
        success = updater.run_update()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️ Aggiornamento interrotto")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Errore imprevisto: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()