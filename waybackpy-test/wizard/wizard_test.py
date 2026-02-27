#!/usr/bin/env python3
"""
🧪 Wizard Test - Test Diagnostici

Test per verificare il funzionamento del wizard.
"""

import sys
import os
from pathlib import Path


def test_imports():
    """Testa gli import delle dipendenze."""
    print("📦 Test import...")
    
    try:
        import streamlit
        print("✅ Streamlit")
    except ImportError:
        print("❌ Streamlit")
        return False
    
    try:
        import pandas
        print("✅ Pandas")
    except ImportError:
        print("❌ Pandas")
        return False
    
    try:
        import plotly
        print("✅ Plotly")
    except ImportError:
        print("❌ Plotly")
        return False
    
    try:
        from waybackpy_lib import WaybackMachineAvailabilityAPI
        print("✅ Waybackpy Library")
    except ImportError:
        print("❌ Waybackpy Library")
        return False
    
    return True


def test_files():
    """Testa la presenza dei file necessari."""
    print("\n📄 Test file...")
    
    wizard_dir = Path(__file__).parent
    required_files = [
        "simple_pdf_explorer.py",
        "wizard_logger.py",
        "waybackpy_lib/__init__.py",
        "requirements.txt"
    ]
    
    for filename in required_files:
        file_path = wizard_dir / filename
        if file_path.exists():
            print(f"✅ {filename}")
        else:
            print(f"❌ {filename}")
            return False
    
    return True


def main():
    """Test principale."""
    print("🧪 WIZARD DIAGNOSTIC TEST")
    print("=" * 40)
    
    success = True
    
    if not test_imports():
        success = False
    
    if not test_files():
        success = False
    
    print("\n" + "=" * 40)
    if success:
        print("✅ Tutti i test superati!")
    else:
        print("❌ Alcuni test falliti")
    
    return success


if __name__ == "__main__":
    main()
