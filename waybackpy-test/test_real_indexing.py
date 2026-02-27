#!/usr/bin/env python3
"""
Test indicizzazione REALE da Wayback Machine
"""

from search_engine import WaybackSearchEngine
import time

def test_real_archive():
    """Testa indicizzazione di un archivio reale"""
    
    print("🌐 Test Indicizzazione Archivio REALE da Wayback Machine\n")
    print("="*70)
    
    engine = WaybackSearchEngine(db_path='real_test.db')
    
    # Archivio reale di example.com (molto semplice, carica veloce)
    test_url = "https://web.archive.org/web/20230101120000/https://example.com"
    
    print(f"\n📡 Scaricamento e indicizzazione da:")
    print(f"   {test_url}")
    print(f"\n⏳ Attendere... (può richiedere 5-10 secondi)\n")
    
    start_time = time.time()
    
    result = engine.index_archive(
        archive_url=test_url,
        original_url="https://example.com",
        timestamp="20230101120000"
    )
    
    elapsed = time.time() - start_time
    
    print("="*70)
    
    if result['status'] == 'success':
        print(f"\n✅ SUCCESSO! Archivio indicizzato in {elapsed:.2f}s")
        print(f"\n📄 Dettagli:")
        print(f"   Titolo: {result.get('title', 'N/A')}")
        print(f"   Contenuto: {result.get('content_length', 0)} caratteri")
        
        # Prova ricerca
        print(f"\n🔍 Test ricerca 'example':")
        results = engine.search('example', limit=5)
        print(f"   Trovati {len(results)} risultati")
        
        if results:
            for r in results:
                print(f"\n   📌 {r['title']}")
                print(f"      URL: {r['url']}")
                print(f"      Archivio: {r['archive_url']}")
                if r.get('snippet'):
                    print(f"      Snippet: {r['snippet'][:100]}...")
        
        print(f"\n✅ Test completato con successo!")
        
    elif result['status'] == 'error':
        print(f"\n❌ ERRORE durante l'indicizzazione:")
        print(f"   {result.get('error', 'Errore sconosciuto')}")
        print(f"\n💡 Possibili cause:")
        print(f"   - Nessuna connessione internet")
        print(f"   - Wayback Machine non raggiungibile")
        print(f"   - Timeout della richiesta")
        
    else:
        print(f"\nℹ️  Archivio già presente nel database")
    
    engine.close()
    
    print("\n" + "="*70)


if __name__ == "__main__":
    test_real_archive()
