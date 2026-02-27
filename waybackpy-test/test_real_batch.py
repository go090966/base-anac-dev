#!/usr/bin/env python3
"""
Test batch indexing REALE da CDX API
"""

from search_engine import WaybackSearchEngine
from waybackpy.cdx_api import WaybackMachineCDXServerAPI
import time

def test_real_batch():
    """Testa indicizzazione batch da CDX API reale"""
    
    print("🌐 Test Batch Indexing REALE da CDX API\n")
    print("="*70)
    
    # Usa un dominio semplice con pochi archivi
    url = "example.com"
    
    print(f"\n📡 Recupero snapshot da CDX API per: {url}")
    print(f"   Periodo: Gennaio 2023")
    print(f"   Limite: 5 archivi\n")
    
    try:
        # Recupera snapshot reali
        cdx = WaybackMachineCDXServerAPI(
            url=url,
            start_timestamp="20230101",
            end_timestamp="20230131",
            filters=["statuscode:200"],
            limit=5
        )
        
        print("⏳ Recupero snapshot...")
        
        cdx_results = []
        for snapshot in cdx.snapshots():
            cdx_results.append({
                'original': snapshot.original,
                'timestamp': snapshot.datetime_timestamp.strftime("%Y%m%d%H%M%S"),
                'statuscode': snapshot.statuscode
            })
        
        print(f"✅ Trovati {len(cdx_results)} snapshot\n")
        
        if not cdx_results:
            print("⚠️  Nessuno snapshot trovato per questo periodo")
            return
        
        # Mostra snapshot trovati
        print("📋 Snapshot da indicizzare:")
        for i, snap in enumerate(cdx_results, 1):
            print(f"   {i}. {snap['timestamp']} - {snap['original']}")
        
        print(f"\n{'='*70}")
        print("📥 Indicizzazione in corso...")
        print('='*70 + "\n")
        
        # Indicizza
        engine = WaybackSearchEngine(db_path='real_batch.db')
        
        stats = {
            'total': 0,
            'success': 0,
            'skipped': 0,
            'errors': 0,
            'times': []
        }
        
        for i, result in enumerate(cdx_results, 1):
            print(f"[{i}/{len(cdx_results)}] Indicizzazione {result['timestamp']}...", end=' ')
            
            start = time.time()
            
            archive_url = f"https://web.archive.org/web/{result['timestamp']}/{result['original']}"
            
            index_result = engine.index_archive(
                archive_url=archive_url,
                original_url=result['original'],
                timestamp=result['timestamp']
            )
            
            elapsed = time.time() - start
            stats['times'].append(elapsed)
            stats['total'] += 1
            
            if index_result['status'] == 'success':
                stats['success'] += 1
                print(f"✅ OK ({elapsed:.1f}s)")
            elif index_result['status'] == 'skipped':
                stats['skipped'] += 1
                print(f"⏭️  Saltato")
            else:
                stats['errors'] += 1
                print(f"❌ Errore: {index_result.get('error', 'Unknown')[:50]}")
            
            # Pausa tra richieste (rate limiting)
            if i < len(cdx_results):
                time.sleep(2)
        
        # Risultati
        print(f"\n{'='*70}")
        print("📊 RISULTATI")
        print('='*70)
        
        print(f"\n✅ Completato!")
        print(f"   Totale:   {stats['total']}")
        print(f"   Successo: {stats['success']}")
        print(f"   Saltati:  {stats['skipped']}")
        print(f"   Errori:   {stats['errors']}")
        
        if stats['times']:
            avg_time = sum(stats['times']) / len(stats['times'])
            print(f"\n⏱️  Tempo medio: {avg_time:.2f}s per archivio")
        
        # Test ricerca
        if stats['success'] > 0:
            print(f"\n{'='*70}")
            print("🔍 TEST RICERCA")
            print('='*70)
            
            results = engine.search('example', limit=10)
            print(f"\n📊 Ricerca 'example': {len(results)} risultati")
            
            for r in results[:3]:
                print(f"\n   • {r['title']}")
                print(f"     {r['timestamp']} - {r['domain']}")
        
        engine.close()
        
    except Exception as e:
        print(f"\n❌ Errore: {str(e)}")
        print(f"\n💡 Possibili cause:")
        print(f"   - Nessuna connessione internet")
        print(f"   - CDX API non raggiungibile")
        print(f"   - Rate limiting attivo")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    test_real_batch()
