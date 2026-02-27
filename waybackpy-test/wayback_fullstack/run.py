#!/usr/bin/env python3
"""
Wayback Machine API - Launcher Script
Avvia l'applicazione Flask con configurazioni ottimizzate
"""

import os
import sys
from app import app

def main():
    """Avvia l'applicazione Flask."""
    
    # Configurazioni per l'ambiente
    debug_mode = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5050))
    
    print("🚀 Avvio Wayback Machine API Server")
    print(f"📍 URL: http://{host}:{port}")
    print(f"🔧 Debug: {'Attivo' if debug_mode else 'Disattivo'}")
    print("📚 Documentazione: http://localhost:5000/api")
    print("-" * 50)
    
    try:
        app.run(
            debug=debug_mode,
            host=host,
            port=port,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\n👋 Server arrestato dall'utente")
    except Exception as e:
        print(f"❌ Errore nell'avvio del server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()