#!/usr/bin/env python3
"""
Applicazione di test per le API di Wayback Machine - CDX API

Questa applicazione dimostra l'uso delle API CDX di waybackpy per:
- Recuperare snapshot storici con filtri temporali
- Utilizzare diversi tipi di match e collapse
- Navigare attraverso grandi dataset con paginazione
- Trovare snapshot specifici (oldest, newest, near)
- Analizzare pattern temporali negli archivi
"""

import sys
import os
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from collections import defaultdict

# Aggiungi il percorso della libreria waybackpy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'waybackpy-master'))

from waybackpy.cdx_api import WaybackMachineCDXServerAPI
from waybackpy.cdx_snapshot import CDXSnapshot
from waybackpy.exceptions import NoCDXRecordFound, WaybackError


class WaybackCDXTester:
    """Classe per testare le funzionalità dell'API CDX."""
    
    def __init__(self, user_agent: Optional[str] = None):
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        self.test_urls = [
            "https://example.com",
            "https://github.com",
            "https://python.org",
            "https://stackoverflow.com"
        ]
        self.snapshot_stats: Dict[str, Any] = defaultdict(list)
    
    def print_separator(self, title: str):
        """Stampa un separatore con titolo."""
        print("\n" + "="*60)
        print(f" {title} ")
        print("="*60)
    
    def print_snapshot_info(self, snapshot: CDXSnapshot, index: int = None):
        """Stampa informazioni dettagliate su uno snapshot."""
        prefix = f"   {index}. " if index is not None else "   "
        print(f"{prefix}📅 {snapshot.datetime_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{prefix}🔗 {snapshot.original}")
        print(f"{prefix}📊 Status: {snapshot.statuscode}")
        print(f"{prefix}📏 Length: {snapshot.length} bytes")
        print(f"{prefix}🎭 MIME: {snapshot.mimetype}")
        if hasattr(snapshot, 'digest'):
            print(f"{prefix}🔐 Digest: {snapshot.digest[:16]}...")
    
    def test_basic_snapshots(self, url: str, limit: int = 10):
        """Testa il recupero base di snapshot."""
        print(f"\n📸 Recuperando {limit} snapshot per: {url}")
        
        try:
            cdx = WaybackMachineCDXServerAPI(
                url=url,
                user_agent=self.user_agent,
                limit=str(limit)
            )
            
            snapshots = list(cdx.snapshots())
            
            if not snapshots:
                print(f"   ❌ Nessuno snapshot trovato per {url}")
                return []
            
            print(f"   ✅ Trovati {len(snapshots)} snapshot:")
            
            for i, snapshot in enumerate(snapshots[:5], 1):  # Mostra solo i primi 5
                self.print_snapshot_info(snapshot, i)
            
            if len(snapshots) > 5:
                print(f"   ... e altri {len(snapshots) - 5} snapshot")
            
            # Salva statistiche
            self.snapshot_stats[url].extend(snapshots)
            
            return snapshots
            
        except NoCDXRecordFound:
            print(f"   ❌ Nessun record CDX trovato per {url}")
        except WaybackError as e:
            print(f"   ❌ Errore Wayback: {e}")
        except Exception as e:
            print(f"   ❌ Errore imprevisto: {e}")
        
        return []
    
    def test_time_filtered_snapshots(self, url: str):
        """Testa snapshot con filtri temporali."""
        print(f"\n🕐 Testando filtri temporali per: {url}")
        
        # Test diversi periodi temporali
        time_periods = [
            ("2020-2021", "202001", "202112"),
            ("2015-2016", "201501", "201612"),
            ("2010-2011", "201001", "201112")
        ]
        
        for period_name, start, end in time_periods:
            print(f"\n   📅 Periodo {period_name} ({start} - {end}):")
            
            try:
                cdx = WaybackMachineCDXServerAPI(
                    url=url,
                    user_agent=self.user_agent,
                    start_timestamp=start,
                    end_timestamp=end,
                    limit="5"
                )
                
                snapshots = list(cdx.snapshots())
                
                if snapshots:
                    print(f"      ✅ {len(snapshots)} snapshot trovati")
                    # Mostra il primo e l'ultimo
                    if len(snapshots) >= 1:
                        print(f"      🥇 Primo: {snapshots[0].datetime_timestamp.strftime('%Y-%m-%d')}")
                    if len(snapshots) >= 2:
                        print(f"      🥉 Ultimo: {snapshots[-1].datetime_timestamp.strftime('%Y-%m-%d')}")
                else:
                    print(f"      ❌ Nessuno snapshot in questo periodo")
                    
            except Exception as e:
                print(f"      ❌ Errore: {e}")
    
    def test_match_types(self, url: str):
        """Testa diversi tipi di match."""
        print(f"\n🎯 Testando tipi di match per: {url}")
        
        match_types = [
            ("exact", "Match esatto"),
            ("prefix", "Match prefisso"),
            ("host", "Match host"),
            ("domain", "Match dominio")
        ]
        
        for match_type, description in match_types:
            print(f"\n   🔍 {description} ({match_type}):")
            
            try:
                cdx = WaybackMachineCDXServerAPI(
                    url=url,
                    user_agent=self.user_agent,
                    match_type=match_type,
                    limit="3"
                )
                
                snapshots = list(cdx.snapshots())
                
                if snapshots:
                    print(f"      ✅ {len(snapshots)} risultati")
                    for snapshot in snapshots[:2]:  # Mostra solo i primi 2
                        print(f"         🔗 {snapshot.original}")
                else:
                    print(f"      ❌ Nessun risultato")
                    
            except Exception as e:
                print(f"      ❌ Errore: {e}")
    
    def test_collapses(self, url: str):
        """Testa diversi tipi di collapse."""
        print(f"\n📦 Testando collapse per: {url}")
        
        collapse_types = [
            (["urlkey"], "Collapse per URL key"),
            (["timestamp:6"], "Collapse per ora (6 cifre)"),
            (["digest"], "Collapse per digest"),
            (["urlkey", "timestamp:8"], "Collapse multiplo")
        ]
        
        for collapses, description in collapse_types:
            print(f"\n   📊 {description}:")
            
            try:
                # Prima senza collapse
                cdx_normal = WaybackMachineCDXServerAPI(
                    url=url,
                    user_agent=self.user_agent,
                    limit="10"
                )
                normal_count = len(list(cdx_normal.snapshots()))
                
                # Poi con collapse
                cdx_collapsed = WaybackMachineCDXServerAPI(
                    url=url,
                    user_agent=self.user_agent,
                    collapses=collapses,
                    limit="10"
                )
                collapsed_count = len(list(cdx_collapsed.snapshots()))
                
                print(f"      📈 Normale: {normal_count} snapshot")
                print(f"      📉 Collapsed: {collapsed_count} snapshot")
                
                if normal_count > 0:
                    reduction = (1 - collapsed_count/normal_count) * 100
                    print(f"      📊 Riduzione: {reduction:.1f}%")
                    
            except Exception as e:
                print(f"      ❌ Errore: {e}")
    
    def test_specific_snapshots(self, url: str):
        """Testa il recupero di snapshot specifici (oldest, newest, near)."""
        print(f"\n🎯 Testando snapshot specifici per: {url}")
        
        try:
            cdx = WaybackMachineCDXServerAPI(url=url, user_agent=self.user_agent)
            
            # Test oldest
            print(f"\n   🥇 Snapshot più vecchio:")
            try:
                oldest = cdx.oldest()
                self.print_snapshot_info(oldest)
            except NoCDXRecordFound:
                print(f"      ❌ Nessun snapshot vecchio trovato")
            
            # Test newest
            print(f"\n   🆕 Snapshot più recente:")
            try:
                newest = cdx.newest()
                self.print_snapshot_info(newest)
            except NoCDXRecordFound:
                print(f"      ❌ Nessun snapshot recente trovato")
            
            # Test near specific dates
            test_dates = [
                datetime(2020, 1, 1),
                datetime(2015, 6, 15),
                datetime(2010, 12, 31)
            ]
            
            for test_date in test_dates:
                print(f"\n   📅 Snapshot vicino al {test_date.strftime('%Y-%m-%d')}:")
                try:
                    near = cdx.near(
                        year=test_date.year,
                        month=test_date.month,
                        day=test_date.day
                    )
                    self.print_snapshot_info(near)
                    
                    # Calcola la distanza temporale
                    distance = abs((near.datetime_timestamp - test_date).days)
                    print(f"      📏 Distanza: {distance} giorni")
                    
                except NoCDXRecordFound:
                    print(f"      ❌ Nessun snapshot vicino a questa data")
                    
        except Exception as e:
            print(f"   ❌ Errore nei test specifici: {e}")
    
    def test_filters(self, url: str):
        """Testa l'uso di filtri CDX."""
        print(f"\n🔧 Testando filtri per: {url}")
        
        filter_tests = [
            (["statuscode:200"], "Solo status 200"),
            (["mimetype:text/html"], "Solo HTML"),
            (["!statuscode:404"], "Escludi 404"),
            (["statuscode:200", "mimetype:text/html"], "200 E HTML")
        ]
        
        for filters, description in filter_tests:
            print(f"\n   🔍 {description}:")
            
            try:
                cdx = WaybackMachineCDXServerAPI(
                    url=url,
                    user_agent=self.user_agent,
                    filters=filters,
                    limit="5"
                )
                
                snapshots = list(cdx.snapshots())
                
                if snapshots:
                    print(f"      ✅ {len(snapshots)} snapshot filtrati")
                    # Verifica che i filtri funzionino
                    for snapshot in snapshots[:2]:
                        print(f"         📊 Status: {snapshot.statuscode}, MIME: {snapshot.mimetype}")
                else:
                    print(f"      ❌ Nessun snapshot passa i filtri")
                    
            except Exception as e:
                print(f"      ❌ Errore: {e}")
    
    def analyze_snapshot_patterns(self, url: str):
        """Analizza i pattern temporali negli snapshot."""
        if url not in self.snapshot_stats or not self.snapshot_stats[url]:
            print(f"\n📊 Nessun dato per analizzare {url}")
            return
        
        snapshots = self.snapshot_stats[url]
        print(f"\n📊 Analisi pattern per {url} ({len(snapshots)} snapshot):")
        
        # Analisi per anno
        years: Dict[int, int] = defaultdict(int)
        status_codes: Dict[str, int] = defaultdict(int)
        mime_types: Dict[str, int] = defaultdict(int)
        
        for snapshot in snapshots:
            year = snapshot.datetime_timestamp.year
            years[year] += 1
            status_codes[snapshot.statuscode] += 1
            mime_types[snapshot.mimetype] += 1
        
        # Stampa statistiche per anno
        print(f"\n   📅 Distribuzione per anno:")
        for year in sorted(years.keys()):
            count = years[year]
            percentage = (count / len(snapshots)) * 100
            print(f"      {year}: {count} snapshot ({percentage:.1f}%)")
        
        # Stampa status codes più comuni
        print(f"\n   📊 Status codes più comuni:")
        for status, count in sorted(status_codes.items(), key=lambda x: x[1], reverse=True)[:3]:
            percentage = (count / len(snapshots)) * 100
            print(f"      {status}: {count} ({percentage:.1f}%)")
        
        # Stampa MIME types più comuni
        print(f"\n   🎭 MIME types più comuni:")
        for mime, count in sorted(mime_types.items(), key=lambda x: x[1], reverse=True)[:3]:
            percentage = (count / len(snapshots)) * 100
            print(f"      {mime}: {count} ({percentage:.1f}%)")
    
    def run_comprehensive_test(self, url: str):
        """Esegue un test completo per un singolo URL."""
        self.print_separator(f"TEST COMPLETO CDX API: {url}")
        
        # Test base
        self.test_basic_snapshots(url, 20)
        
        # Test filtri temporali
        self.test_time_filtered_snapshots(url)
        
        # Test tipi di match
        self.test_match_types(url)
        
        # Test collapse
        self.test_collapses(url)
        
        # Test snapshot specifici
        self.test_specific_snapshots(url)
        
        # Test filtri
        self.test_filters(url)
        
        # Analisi pattern
        self.analyze_snapshot_patterns(url)
    
    def run_all_tests(self):
        """Esegue tutti i test per tutti gli URL."""
        self.print_separator("AVVIO TEST DELLE API CDX")
        print(f"User Agent: {self.user_agent}")
        print(f"URL di test: {len(self.test_urls)}")
        
        for i, url in enumerate(self.test_urls, 1):
            print(f"\n🚀 Test {i}/{len(self.test_urls)}")
            self.run_comprehensive_test(url)
            
            # Pausa tra i test
            if i < len(self.test_urls):
                print("\n⏳ Pausa di 3 secondi...")
                import time
                time.sleep(3)
        
        # Riepilogo finale
        self.print_separator("RIEPILOGO FINALE")
        total_snapshots = sum(len(snapshots) for snapshots in self.snapshot_stats.values())
        print(f"📊 Totale snapshot analizzati: {total_snapshots}")
        print(f"🌐 URL testati: {len(self.snapshot_stats)}")
        
        for url, snapshots in self.snapshot_stats.items():
            if snapshots:
                oldest_date = min(s.datetime_timestamp for s in snapshots)
                newest_date = max(s.datetime_timestamp for s in snapshots)
                span = (newest_date - oldest_date).days
                print(f"   📈 {url}: {len(snapshots)} snapshot, span {span} giorni")
        
        self.print_separator("TUTTI I TEST CDX COMPLETATI")


def main():
    """Funzione principale."""
    print("📸 Wayback Machine CDX API Tester")
    print("==================================")
    
    # Crea il tester
    tester = WaybackCDXTester()
    
    # Esegui tutti i test
    tester.run_all_tests()
    
    print("\n✨ Test CDX API completati con successo!")
    print("💡 Suggerimento: Usa questi pattern per esplorare archivi storici")


if __name__ == "__main__":
    main()