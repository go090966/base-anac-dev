#!/usr/bin/env python3
"""
Demo rapida del Search Engine senza connessione internet
Crea dati di test per mostrare le funzionalità
"""

from search_engine import WaybackSearchEngine
import sqlite3
from datetime import datetime

def create_demo_data():
    """Crea dati di test nel database"""
    print("🔧 Creazione dati di test...\n")
    
    engine = WaybackSearchEngine(db_path='demo_search.db')
    
    # Dati di esempio
    test_archives = [
        {
            'url': 'https://example.com',
            'archive_url': 'https://web.archive.org/web/20230101/https://example.com',
            'timestamp': '20230101120000',
            'title': 'Example Domain - Tutorial Python',
            'domain': 'example.com',
            'content': 'This is a comprehensive Python tutorial for beginners. Learn programming with examples.',
            'meta_description': 'Python tutorial for beginners',
            'meta_keywords': 'python, tutorial, programming',
            'headers': 'Introduction | Getting Started | Advanced Topics',
            'links': 'Home | About | Contact'
        },
        {
            'url': 'https://test.com',
            'archive_url': 'https://web.archive.org/web/20230201/https://test.com',
            'timestamp': '20230201120000',
            'title': 'Test Site - Machine Learning Guide',
            'domain': 'test.com',
            'content': 'Machine learning and artificial intelligence guide. Deep learning tutorials and examples.',
            'meta_description': 'ML and AI guide',
            'meta_keywords': 'machine learning, AI, deep learning',
            'headers': 'ML Basics | Neural Networks | Applications',
            'links': 'Tutorials | Resources | Community'
        },
        {
            'url': 'https://demo.org',
            'archive_url': 'https://web.archive.org/web/20230301/https://demo.org',
            'timestamp': '20230301120000',
            'title': 'Demo Organization - Web Development',
            'domain': 'demo.org',
            'content': 'Web development tutorials covering HTML, CSS, JavaScript and modern frameworks.',
            'meta_description': 'Web dev tutorials',
            'meta_keywords': 'web development, HTML, CSS, JavaScript',
            'headers': 'Frontend | Backend | Full Stack',
            'links': 'Courses | Blog | Forum'
        }
    ]
    
    # Inserisci dati
    for i, archive in enumerate(test_archives, 1):
        # Inserisci in archives
        cursor = engine.conn.execute("""
            INSERT INTO archives 
            (url, archive_url, timestamp, title, domain, content_type, 
             status_code, content_hash, indexed_at, last_accessed)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            archive['url'],
            archive['archive_url'],
            archive['timestamp'],
            archive['title'],
            archive['domain'],
            'text/html',
            200,
            f'hash{i}',
            datetime.now().isoformat(),
            datetime.now().isoformat()
        ))
        
        archive_id = cursor.lastrowid
        
        # Inserisci in FTS
        engine.conn.execute("""
            INSERT INTO archives_fts 
            (rowid, url, title, content, meta_description, meta_keywords, headers, links)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            archive_id,
            archive['url'],
            archive['title'],
            archive['content'],
            archive['meta_description'],
            archive['meta_keywords'],
            archive['headers'],
            archive['links']
        ))
        
        print(f"✅ Indicizzato: {archive['title']}")
    
    engine.conn.commit()
    engine.close()
    
    print(f"\n🎉 Creati {len(test_archives)} archivi di test!")


def demo_searches():
    """Dimostra varie ricerche"""
    print("\n" + "="*60)
    print("🔍 DEMO RICERCHE")
    print("="*60 + "\n")
    
    engine = WaybackSearchEngine(db_path='demo_search.db')
    
    # Test 1: Ricerca semplice
    print("1️⃣  Ricerca semplice: 'python'")
    results = engine.search('python', limit=5)
    print(f"   Trovati {len(results)} risultati")
    for r in results:
        print(f"   • {r['title']}")
    
    # Test 2: Ricerca con operatore OR
    print("\n2️⃣  Ricerca con OR: 'python OR javascript'")
    results = engine.search('python OR javascript', limit=5)
    print(f"   Trovati {len(results)} risultati")
    for r in results:
        print(f"   • {r['title']}")
    
    # Test 3: Frase esatta
    print("\n3️⃣  Frase esatta: '\"machine learning\"'")
    results = engine.search('"machine learning"', limit=5)
    print(f"   Trovati {len(results)} risultati")
    for r in results:
        print(f"   • {r['title']}")
    
    # Test 4: Ricerca avanzata
    print("\n4️⃣  Ricerca avanzata: 'tutorial' solo in title")
    results = engine.advanced_search('tutorial', search_in=['title'], limit=5)
    print(f"   Trovati {len(results)} risultati")
    for r in results:
        print(f"   • {r['title']}")
    
    # Test 5: Con filtro dominio
    print("\n5️⃣  Ricerca con filtro: 'tutorial' in example.com")
    results = engine.search('tutorial', filters={'domain': 'example.com'}, limit=5)
    print(f"   Trovati {len(results)} risultati")
    for r in results:
        print(f"   • {r['title']} ({r['domain']})")
    
    # Statistiche
    print("\n" + "="*60)
    print("📊 STATISTICHE")
    print("="*60)
    
    stats = engine.get_statistics()
    print(f"\n📚 Archivi totali: {stats['total_archives']}")
    print(f"💾 Dimensione DB: {stats['db_size_mb']:.2f} MB")
    
    if stats['top_domains']:
        print(f"\n🌐 Domini:")
        for domain in stats['top_domains']:
            print(f"   • {domain['domain']}: {domain['count']} archivi")
    
    if stats['top_searches']:
        print(f"\n🔥 Ricerche effettuate:")
        for search in stats['top_searches']:
            print(f"   • '{search['query']}': {search['count']} volte")
    
    engine.close()


def main():
    """Funzione principale"""
    print("\n" + "="*60)
    print("🔍 WAYBACK SEARCH ENGINE - DEMO")
    print("="*60 + "\n")
    
    import os
    
    # Rimuovi database esistente
    if os.path.exists('demo_search.db'):
        os.remove('demo_search.db')
        print("🗑️  Database precedente rimosso\n")
    
    # Crea dati di test
    create_demo_data()
    
    # Esegui demo ricerche
    demo_searches()
    
    print("\n" + "="*60)
    print("✅ DEMO COMPLETATA!")
    print("="*60)
    
    print("\n💡 Prossimi passi:")
    print("   1. Avvia interfaccia web: python3 start_search_engine.py")
    print("   2. Apri browser: http://localhost:8502")
    print("   3. Esplora le funzionalità nell'interfaccia grafica")
    print("\n   Il database demo è salvato in: demo_search.db")
    print("   Puoi usarlo nell'interfaccia web!\n")


if __name__ == "__main__":
    main()
