#!/usr/bin/env python3
"""
Esempi Pratici di Utilizzo del Wayback Search Engine

Dimostra casi d'uso reali del motore di ricerca
"""

from search_engine import WaybackSearchEngine, batch_index_from_cdx
from waybackpy.cdx_api import WaybackMachineCDXServerAPI
import time


def example_1_basic_indexing():
    """Esempio 1: Indicizzazione base"""
    print("\n" + "="*60)
    print("📚 ESEMPIO 1: Indicizzazione Base")
    print("="*60)
    
    with WaybackSearchEngine() as engine:
        print("\n🔧 Indicizzazione di example.com...")
        
        result = engine.index_archive(
            archive_url="https://web.archive.org/web/20230101/https://example.com",
            original_url="https://example.com",
            timestamp="20230101120000"
        )
        
        if result['status'] == 'success':
            print(f"✅ Indicizzato: {result['title']}")
            print(f"📊 Contenuto: {result['content_length']} caratteri")
        elif result['status'] == 'skipped':
            print("ℹ️  Archivio già presente nel database")
        else:
            print(f"❌ Errore: {result.get('error')}")


def example_2_simple_search():
    """Esempio 2: Ricerca semplice"""
    print("\n" + "="*60)
    print("🔍 ESEMPIO 2: Ricerca Semplice")
    print("="*60)
    
    with WaybackSearchEngine() as engine:
        print("\n🔎 Cercando 'example'...")
        
        results = engine.search("example", limit=5)
        
        print(f"\n📊 Trovati {len(results)} risultati:\n")
        
        for i, result in enumerate(results, 1):
            print(f"{i}. {result['title']}")
            print(f"   🌐 {result['url']}")
            print(f"   📅 {result['timestamp']}")
            print(f"   🔗 {result['archive_url']}\n")


def example_3_advanced_search():
    """Esempio 3: Ricerca avanzata con filtri"""
    print("\n" + "="*60)
    print("🎯 ESEMPIO 3: Ricerca Avanzata")
    print("="*60)
    
    with WaybackSearchEngine() as engine:
        print("\n🔬 Ricerca avanzata con filtri...")
        
        # Cerca solo nei titoli
        results = engine.advanced_search(
            query="example",
            search_in=["title"],
            filters={
                "domain": "example.com",
                "date_from": "20200101",
                "date_to": "20231231"
            },
            limit=10
        )
        
        print(f"\n📊 Trovati {len(results)} risultati nel dominio example.com (2020-2023)")
        
        for result in results[:3]:
            print(f"\n📄 {result['title']}")
            print(f"   Data: {result['timestamp']}")


def example_4_fts_operators():
    """Esempio 4: Operatori FTS5"""
    print("\n" + "="*60)
    print("⚡ ESEMPIO 4: Operatori FTS5")
    print("="*60)
    
    with WaybackSearchEngine() as engine:
        queries = [
            ("example", "Ricerca semplice"),
            ('"example domain"', "Frase esatta"),
            ("example OR test", "Operatore OR"),
            ("example AND domain", "Operatore AND"),
            ("example NOT test", "Operatore NOT"),
            ("exam*", "Prefix search")
        ]
        
        print("\n🧪 Test operatori FTS5:\n")
        
        for query, description in queries:
            results = engine.search(query, limit=5)
            print(f"• {description:20} → Query: '{query:20}' → {len(results)} risultati")


def example_5_batch_indexing():
    """Esempio 5: Indicizzazione batch da CDX"""
    print("\n" + "="*60)
    print("📦 ESEMPIO 5: Indicizzazione Batch")
    print("="*60)
    
    print("\n⚠️  Questo esempio richiede connessione internet e può richiedere tempo")
    print("🔧 Indicizzazione di archivi example.com dal 2023...\n")
    
    try:
        with WaybackSearchEngine() as engine:
            # Recupera snapshot da CDX
            print("📡 Recupero snapshot da CDX API...")
            
            cdx = WaybackMachineCDXServerAPI(
                url="example.com",
                start_timestamp="20230101",
                end_timestamp="20230131",
                filters=["statuscode:200"],
                limit=10  # Limitato per esempio
            )
            
            cdx_results = []
            for snapshot in cdx.snapshots():
                cdx_results.append({
                    'original': snapshot.original,
                    'timestamp': snapshot.datetime_timestamp.strftime("%Y%m%d%H%M%S")
                })
            
            print(f"✅ Trovati {len(cdx_results)} snapshot\n")
            
            if cdx_results:
                print("📥 Indicizzazione in corso...")
                
                stats = batch_index_from_cdx(
                    search_engine=engine,
                    cdx_results=cdx_results,
                    max_archives=10,
                    delay=2.0
                )
                
                print(f"\n📊 Risultati:")
                print(f"   Totale: {stats['total']}")
                print(f"   ✅ Successo: {stats['success']}")
                print(f"   ⏭️  Saltati: {stats['skipped']}")
                print(f"   ❌ Errori: {stats['errors']}")
            else:
                print("ℹ️  Nessuno snapshot trovato per il periodo specificato")
                
    except Exception as e:
        print(f"❌ Errore: {str(e)}")
        print("💡 Verifica la connessione internet e riprova")


def example_6_statistics():
    """Esempio 6: Statistiche e analytics"""
    print("\n" + "="*60)
    print("📊 ESEMPIO 6: Statistiche")
    print("="*60)
    
    with WaybackSearchEngine() as engine:
        stats = engine.get_statistics()
        
        print(f"\n📈 Statistiche Database:")
        print(f"   Archivi totali: {stats['total_archives']:,}")
        print(f"   Dimensione DB: {stats['db_size_mb']:.2f} MB")
        
        if stats['top_domains']:
            print(f"\n🌐 Top 5 Domini:")
            for domain in stats['top_domains'][:5]:
                print(f"   • {domain['domain']:30} → {domain['count']:3} archivi")
        
        if stats['top_searches']:
            print(f"\n🔥 Top 5 Ricerche:")
            for search in stats['top_searches'][:5]:
                print(f"   • {search['query']:30} → {search['count']:3} volte")


def example_7_similar_archives():
    """Esempio 7: Trova archivi simili"""
    print("\n" + "="*60)
    print("🔗 ESEMPIO 7: Archivi Simili")
    print("="*60)
    
    with WaybackSearchEngine() as engine:
        # Cerca un archivio
        results = engine.search("example", limit=1)
        
        if results:
            archive_id = results[0]['id']
            print(f"\n📄 Archivio di riferimento: {results[0]['title']}")
            
            # Trova simili
            similar = engine.get_similar_archives(archive_id, limit=5)
            
            if similar:
                print(f"\n🔍 Trovati {len(similar)} archivi simili:\n")
                for arch in similar:
                    print(f"• {arch['title']}")
                    print(f"  {arch['domain']} - {arch['timestamp']}\n")
            else:
                print("\nℹ️  Nessun archivio simile trovato")
        else:
            print("\nℹ️  Database vuoto, indicizza alcuni archivi prima")


def example_8_practical_use_case():
    """Esempio 8: Caso d'uso pratico - Ricerca documentazione"""
    print("\n" + "="*60)
    print("💼 ESEMPIO 8: Caso d'Uso Pratico")
    print("="*60)
    
    print("\n📚 Scenario: Cercare documentazione Python storica\n")
    
    with WaybackSearchEngine() as engine:
        # Simula ricerca di tutorial Python
        print("🔎 Cercando 'python tutorial'...")
        
        results = engine.search(
            "python tutorial",
            filters={"domain": "python.org"},
            limit=5
        )
        
        if results:
            print(f"\n✅ Trovati {len(results)} tutorial:\n")
            
            for i, result in enumerate(results, 1):
                print(f"{i}. {result['title']}")
                print(f"   📅 Archiviato: {result['timestamp']}")
                print(f"   🔗 {result['archive_url']}\n")
        else:
            print("\nℹ️  Nessun risultato. Prova a:")
            print("   1. Indicizzare archivi python.org")
            print("   2. Usare query più generiche")


def main():
    """Esegui tutti gli esempi"""
    print("\n" + "="*70)
    print("🚀 WAYBACK SEARCH ENGINE - ESEMPI PRATICI")
    print("="*70)
    
    examples = [
        ("Indicizzazione Base", example_1_basic_indexing),
        ("Ricerca Semplice", example_2_simple_search),
        ("Ricerca Avanzata", example_3_advanced_search),
        ("Operatori FTS5", example_4_fts_operators),
        ("Indicizzazione Batch", example_5_batch_indexing),
        ("Statistiche", example_6_statistics),
        ("Archivi Simili", example_7_similar_archives),
        ("Caso d'Uso Pratico", example_8_practical_use_case)
    ]
    
    print("\n📋 Esempi disponibili:\n")
    for i, (name, _) in enumerate(examples, 1):
        print(f"   {i}. {name}")
    
    print("\n" + "="*70)
    
    choice = input("\n🎯 Quale esempio vuoi eseguire? (1-8, 'all' per tutti, 'q' per uscire): ").strip().lower()
    
    if choice == 'q':
        print("\n👋 Arrivederci!")
        return
    
    if choice == 'all':
        for name, func in examples:
            func()
            time.sleep(1)
    else:
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(examples):
                examples[idx][1]()
            else:
                print("❌ Scelta non valida")
        except ValueError:
            print("❌ Inserisci un numero valido")
    
    print("\n" + "="*70)
    print("✨ Esempi completati!")
    print("💡 Esplora search_interface.py per l'interfaccia web completa")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
