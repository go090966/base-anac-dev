#!/usr/bin/env python3
"""
Script per creare un archivio di test per verificare la funzionalità di estrazione.
"""

import zipfile
import os
import tempfile
from pathlib import Path

def create_test_archive():
    """Crea un archivio ZIP di test con alcuni file di esempio."""
    
    # Crea una cartella temporanea per i file di test
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Crea alcuni file di test
        files_to_create = [
            ("readme.txt", "Questo è un file di test per l'estrazione degli archivi.\nCreato dal wizard di Wayback Machine."),
            ("data/config.json", '{"name": "test", "version": "1.0", "description": "File di configurazione di test"}'),
            ("data/info.md", "# File di Test\n\nQuesto è un file Markdown di esempio.\n\n- Item 1\n- Item 2\n- Item 3"),
            ("scripts/hello.py", 'print("Ciao dal file Python di test!")\nprint("Estrazione completata con successo!")')
        ]
        
        # Crea i file e le cartelle
        for file_path, content in files_to_create:
            full_path = temp_path / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_text(content, encoding='utf-8')
        
        # Crea l'archivio ZIP
        archive_path = Path("test_archive.zip")
        
        with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path, _ in files_to_create:
                full_path = temp_path / file_path
                zipf.write(full_path, file_path)
        
        print(f"✅ Archivio di test creato: {archive_path.absolute()}")
        print(f"📊 Dimensione: {archive_path.stat().st_size} bytes")
        
        # Mostra il contenuto dell'archivio
        print("\n📁 Contenuto dell'archivio:")
        with zipfile.ZipFile(archive_path, 'r') as zipf:
            for info in zipf.infolist():
                print(f"  - {info.filename} ({info.file_size} bytes)")
        
        return str(archive_path.absolute())

if __name__ == "__main__":
    create_test_archive()