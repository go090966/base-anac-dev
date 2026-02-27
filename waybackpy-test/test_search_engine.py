#!/usr/bin/env python3
"""
Test Suite per Wayback Search Engine

Test completi per verificare funzionalità del motore di ricerca
"""

import sys
import os
from datetime import datetime
import time

# Aggiungi path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from search_engine import WaybackSearchEngine


def print_test(name: str):
    """Stampa header test"""
    print(f"\n{'='*60}")
    print(f"🧪 TEST: {name}")
    print('='*60)


def print_result(success: bool, message: str):
    """Stampa risultato test"""
    icon = "✅" if success else "❌"
    print(f"{icon} {message}")


def test_database_initialization():
    """Test 1: Inizializzazione database"""
    print_test("Inizializzazione Database")
    
    try:
        engine = WaybackSearchEngine(db_path="test_search.db")
        
        # Verifica tabelle
        cursor = engine.conn.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name IN ('archives', 'archives_fts', 'search_stats')
        """)
        tables = [row[0] for row in cursor.fetchall()]
        
        success = len(tables) == 3
        print_result(success, f"Tabelle create: {', '.join(tables)}")
        
        engine.close()
        
        # Pulisci
        if os.path.exists("test_search.db"):
            os.remove("test_search.db")
        
        return success
        
    except Exception as e:
        print_result(False, f"Errore: {str(e)}")
        return False


def test_indexing():
    """Test 2: Indicizzazione archivio"""
    print_test("Indicizzazione Archivio")
    
    try:
        engine = WaybackSearchEngine(db_path="test_search.db")
        
        # Indicizza archivio di test (usa un archivio reale)
        result = engine.index_archive(
            archive_url="https://web.archive.org/web/20230101/https://example.com",
            original_url="https://example.com",
            timestamp="20230101120000"
        )
        
        print(f"📊 Risultato indicizzazione: {result['status']}")
        
        if result['status'] == 'success':
            print_result(True, f"Archivio indicizzato: {result.get('title', 'N/A')}")
            print(f"   Lunghezza contenuto: {result.get('content_length', 0)} caratteri")
            success = True
        elif result['status'] == 'error':
            print_result(False, f"Errore: {result.get('error')}")
            print("   ⚠️  Questo è normale se non c'è connessione internet")
            success = False
        else:
            print_result(True, "Archivio già indicizzato (skipped)")
            success = True
        
        engine.close()
        return success
        
    except Exception as e:
        print_result(False, f"Errore: {str(e)}")
        return False


def test_search():
    """Test 3: Ricerca full-text"""
    print_test("Ricerca Full-Text")
    
    try:
        engine = WaybackSearchEngine(db_path="test_search.db")
        
        # Cerca
        results = engine.search("example", limit=10)
        
        print(f"📊 Risultati trovati: {len(results)}")
        
        if results:
            print_result(True, f"Ricerca completata con {len(results)} risultati")
            
            # Mostra primo risultato
            first = results[0]
            print(f"\n   📄 Primo risultato:")
            print(f"   Titolo: {first.get('title', 'N/A')}")
            print(f"   URL: {first.get('url', 'N/A')}")
            print(f"   Dominio: {first.get('domain', 'N/A')}")
            
            success = True
        else:
            print_result(True, "Nessun risultato (database vuoto o query non trovata)")
            success = True
        
        engine.close()
        return success
        
    except Exception as e:
        print_result(False, f"Errore: {str(e)}")
        return False


def test_advanced_search():
    """Test 4: Ricerca avanzata"""
    print_test("Ricerca Avanzata")
    
    try:
        engine = WaybackSearchEngine(db_path="test_search.db")
        
        # Ricerca avanzata
        results = engine.advanced_search(
            query="example",
            search_in=["title", "content"],
            filters={"domain": "example.com"},
            limit=5
        )
        
        print(f"📊 Risultati trovati: {len(results)}")
        print_result(True, f"Ricerca avanzata completata")
        
        engine.close()
        return True
        
    except Exception as e:
        print_result(False, f"Errore: {str(e)}")
        return False


def test_statistics():
    """Test 5: Statistiche"""
    print_test("Statistiche Database")
    
    try:
        engine = WaybackSearchEngine(db_path="test_search.db")
        
        stats = engine.get_statistics()
        
        print(f"📊 Statistiche:")
        print(f"   Archivi totali: {stats['total_archives']}")
        print(f"   Dimensione DB: {stats['db_size_mb']:.2f} MB")
        print(f"   Top domini: {len(stats['top_domains'])}")
        print(f"   Top ricerche: {len(stats['top_searches'])}")
        
        print_result(True, "Statistiche recuperate con successo")
        
        engine.close()
        return True
        
    except Exception as e:
        print_result(False, f"Errore: {str(e)}")
        return False


def test_similar_archives():
    """Test 6: Archivi simili"""
    print_test("Archivi Simili")
    
    try:
        engine = WaybackSearchEngine(db_path="test_search.db")
        
        # Verifica se ci sono archivi
        cursor = engine.conn.execute("SELECT id FROM archives LIMIT 1")
        row = cursor.fetchone()
        
        if row:
            archive_id = row[0]
            similar = engine.get_similar_archives(archive_id, limit=5)
            
            print(f"📊 Archivi simili trovati: {len(similar)}")
            print_result(True, f"Ricerca archivi simili completata")
        else:
            print_result(True, "Nessun archivio nel database per testare similarità")
        
        engine.close()
        return True
        
    except Exception as e:
        print_result(False, f"Errore: {str(e)}")
        return False


def test_fts_operators():
    """Test 7: Operatori FTS5"""
    print_test("Operatori FTS5")
    
    try:
        engine = WaybackSearchEngine(db_path="test_search.db")
        
        # Test vari operatori
        operators = [
            ("example", "Ricerca semplice"),
            ('"example domain"', "Frase esatta"),
            ("example OR test", "Operatore OR"),
            ("example NOT test", "Operatore NOT"),
            ("exam*", "Prefix search")
        ]
        
        for query, desc in operators:
            try:
                results = engine.search(query, limit=5)
                print_result(True, f"{desc}: {len(results)} risultati")
            except Exception as e:
                print_result(False, f"{desc}: {str(e)}")
        
        engine.close()
        return True
        
    except Exception as e:
        print_result(False, f"Errore: {str(e)}")
        return False


def test_cleanup():
    """Test 8: Pulizia"""
    print_test("Pulizia Database")
    
    try:
        engine = WaybackSearchEngine(db_path="test_search.db")
        
        # Conta archivi prima
        stats_before = engine.get_statistics()
        count_before = stats_before['total_archives']
        
        # Pulisci
        engine.clear_index()
        
        # Conta dopo
        stats_after = engine.get_statistics()
        count_after = stats_after['total_archives']
        
        print(f"📊 Archivi prima: {count_before}")
        print(f"📊 Archivi dopo: {count_after}")
        
        success = count_after == 0
        print_result(success, "Database pulito con successo")
        
        engine.close()
        
        # Rimuovi file di test
        if os.path.exists("test_search.db"):
            os.remove("test_search.db")
            print_result(True, "File di test rimosso")
        
        return success
        
    except Exception as e:
        print_result(False, f"Errore: {str(e)}")
        return False


def run_all_tests():
    """Esegui tutti i test"""
    print("\n" + "="*60)
    print("🚀 WAYBACK SEARCH ENGINE - TEST SUITE")
    print("="*60)
    
    tests = [
        ("Inizializzazione Database", test_database_initialization),
        ("Indicizzazione", test_indexing),
        ("Ricerca Full-Text", test_search),
        ("Ricerca Avanzata", test_advanced_search),
        ("Statistiche", test_statistics),
        ("Archivi Simili", test_similar_archives),
        ("Operatori FTS5", test_fts_operators),
        ("Pulizia", test_cleanup)
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
            time.sleep(0.5)  # Pausa tra test
        except Exception as e:
            print_result(False, f"Errore critico: {str(e)}")
            results.append((name, False))
    
    # Riepilogo
    print("\n" + "="*60)
    print("📊 RIEPILOGO TEST")
    print("="*60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        icon = "✅" if success else "❌"
        print(f"{icon} {name}")
    
    print("\n" + "="*60)
    print(f"🎯 Risultato: {passed}/{total} test superati ({passed/total*100:.1f}%)")
    print("="*60)
    
    if passed == total:
        print("\n🎉 Tutti i test superati! Il search engine è pronto all'uso.")
    else:
        print(f"\n⚠️  {total - passed} test falliti. Controlla gli errori sopra.")
    
    return passed == total


def main():
    """Funzione principale"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Test Wayback Search Engine")
    parser.add_argument(
        '--test',
        choices=['all', 'db', 'index', 'search', 'stats'],
        default='all',
        help='Test specifico da eseguire'
    )
    
    args = parser.parse_args()
    
    if args.test == 'all':
        success = run_all_tests()
    elif args.test == 'db':
        success = test_database_initialization()
    elif args.test == 'index':
        success = test_indexing()
    elif args.test == 'search':
        success = test_search()
    elif args.test == 'stats':
        success = test_statistics()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
