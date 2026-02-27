#!/usr/bin/env python3
"""
Wayback Archive Search Engine - Motore di ricerca full-text per archivi Wayback

Indicizza e permette la ricerca full-text nei contenuti degli archivi scaricati.
Utilizza SQLite FTS5 per performance ottimali e supporta ricerca semantica.
"""

import sqlite3
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import re
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse
import time


class WaybackSearchEngine:
    """Motore di ricerca full-text per archivi Wayback Machine"""
    
    def __init__(self, db_path: str = "wayback_search.db"):
        """
        Inizializza il motore di ricerca
        
        Args:
            db_path: Percorso del database SQLite
        """
        self.db_path = db_path
        self.conn = None
        self._init_database()
    
    def _init_database(self):
        """Inizializza il database con tabelle FTS5"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        
        # Tabella principale per metadati
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS archives (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                archive_url TEXT UNIQUE NOT NULL,
                timestamp TEXT NOT NULL,
                title TEXT,
                domain TEXT,
                content_type TEXT,
                status_code INTEGER,
                content_hash TEXT,
                indexed_at TEXT NOT NULL,
                last_accessed TEXT
            )
        """)
        
        # Tabella FTS5 per ricerca full-text
        self.conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS archives_fts USING fts5(
                url,
                title,
                content,
                meta_description,
                meta_keywords,
                headers,
                links
            )
        """)
        
        # Trigger per mantenere sincronizzata la tabella FTS
        # Nota: I trigger vengono gestiti manualmente per maggiore controllo
        
        # Tabella per statistiche di ricerca
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS search_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                results_count INTEGER,
                searched_at TEXT NOT NULL,
                execution_time REAL
            )
        """)
        
        # Indici per performance
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_domain ON archives(domain)")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON archives(timestamp)")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_content_type ON archives(content_type)")
        
        self.conn.commit()
    
    def index_archive(self, archive_url: str, original_url: str, 
                     timestamp: str, force_reindex: bool = False) -> Dict:
        """
        Indicizza un archivio Wayback
        
        Args:
            archive_url: URL dell'archivio Wayback
            original_url: URL originale della pagina
            timestamp: Timestamp dell'archivio
            force_reindex: Forza la reindicizzazione se già presente
            
        Returns:
            Dict con risultato dell'indicizzazione
        """
        # Verifica se già indicizzato
        if not force_reindex:
            cursor = self.conn.execute(
                "SELECT id FROM archives WHERE archive_url = ?",
                (archive_url,)
            )
            if cursor.fetchone():
                return {"status": "skipped", "reason": "already_indexed"}
        
        try:
            # Scarica il contenuto
            headers = {
                'User-Agent': 'Mozilla/5.0 (compatible; WaybackSearchBot/1.0)'
            }
            response = requests.get(archive_url, headers=headers, timeout=30)
            response.raise_for_status()
            
            # Estrai contenuto
            content_data = self._extract_content(response.text, response.headers)
            
            # Calcola hash del contenuto
            content_hash = hashlib.sha256(
                response.text.encode('utf-8')
            ).hexdigest()
            
            # Estrai dominio
            domain = urlparse(original_url).netloc
            
            # Inserisci/aggiorna nel database
            now = datetime.now().isoformat()
            
            cursor = self.conn.execute("""
                INSERT OR REPLACE INTO archives 
                (url, archive_url, timestamp, title, domain, content_type, 
                 status_code, content_hash, indexed_at, last_accessed)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                original_url,
                archive_url,
                timestamp,
                content_data['title'],
                domain,
                response.headers.get('Content-Type', 'text/html'),
                response.status_code,
                content_hash,
                now,
                now
            ))
            
            archive_id = cursor.lastrowid
            
            # Aggiorna tabella FTS
            self.conn.execute("""
                INSERT OR REPLACE INTO archives_fts 
                (rowid, url, title, content, meta_description, meta_keywords, headers, links)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                archive_id,
                original_url,
                content_data['title'],
                content_data['text_content'],
                content_data['meta_description'],
                content_data['meta_keywords'],
                content_data['headers'],
                content_data['links']
            ))
            
            self.conn.commit()
            
            return {
                "status": "success",
                "archive_id": archive_id,
                "title": content_data['title'],
                "content_length": len(content_data['text_content'])
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _extract_content(self, html: str, headers: Dict) -> Dict:
        """
        Estrae contenuto strutturato da HTML
        
        Args:
            html: Contenuto HTML
            headers: Headers HTTP della risposta
            
        Returns:
            Dict con contenuto estratto
        """
        soup = BeautifulSoup(html, 'html.parser')
        
        # Rimuovi script e style
        for element in soup(['script', 'style', 'nav', 'footer']):
            element.decompose()
        
        # Estrai titolo
        title = ''
        if soup.title:
            title = soup.title.string or ''
        elif soup.find('h1'):
            title = soup.find('h1').get_text(strip=True)
        
        # Estrai meta tags
        meta_description = ''
        meta_keywords = ''
        
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            meta_description = meta_desc['content']
        
        meta_keys = soup.find('meta', attrs={'name': 'keywords'})
        if meta_keys and meta_keys.get('content'):
            meta_keywords = meta_keys['content']
        
        # Estrai headers (h1-h6)
        headers_list = []
        for i in range(1, 7):
            for header in soup.find_all(f'h{i}'):
                text = header.get_text(strip=True)
                if text:
                    headers_list.append(text)
        
        # Estrai links
        links = []
        for link in soup.find_all('a', href=True):
            link_text = link.get_text(strip=True)
            if link_text:
                links.append(f"{link_text} ({link['href']})")
        
        # Estrai testo principale
        text_content = soup.get_text(separator=' ', strip=True)
        # Pulisci spazi multipli
        text_content = re.sub(r'\s+', ' ', text_content)
        
        return {
            'title': title[:500],  # Limita lunghezza
            'meta_description': meta_description[:1000],
            'meta_keywords': meta_keywords[:500],
            'headers': ' | '.join(headers_list[:50]),  # Prime 50 intestazioni
            'links': ' | '.join(links[:100]),  # Primi 100 link
            'text_content': text_content[:50000]  # Primi 50k caratteri
        }
    
    def search(self, query: str, filters: Optional[Dict] = None, 
               limit: int = 50, offset: int = 0) -> List[Dict]:
        """
        Cerca negli archivi indicizzati
        
        Args:
            query: Query di ricerca
            filters: Filtri opzionali (domain, date_from, date_to, content_type)
            limit: Numero massimo di risultati
            offset: Offset per paginazione
            
        Returns:
            Lista di risultati
        """
        start_time = time.time()
        
        # Prepara query FTS5
        # Supporta operatori: AND, OR, NOT, "frase esatta", prefix*
        fts_query = self._prepare_fts_query(query)
        
        # Base query
        sql = """
            SELECT 
                a.id,
                a.url,
                a.archive_url,
                a.timestamp,
                a.title,
                a.domain,
                a.content_type,
                snippet(archives_fts, 2, '<mark>', '</mark>', '...', 30) as snippet
            FROM archives_fts
            JOIN archives a ON archives_fts.rowid = a.id
            WHERE archives_fts MATCH ?
        """
        
        params = [fts_query]
        
        # Aggiungi filtri
        if filters:
            if filters.get('domain'):
                sql += " AND a.domain = ?"
                params.append(filters['domain'])
            
            if filters.get('date_from'):
                sql += " AND a.timestamp >= ?"
                params.append(filters['date_from'])
            
            if filters.get('date_to'):
                sql += " AND a.timestamp <= ?"
                params.append(filters['date_to'])
            
            if filters.get('content_type'):
                sql += " AND a.content_type LIKE ?"
                params.append(f"%{filters['content_type']}%")
        
        # Ordina per rilevanza (FTS5 ordina automaticamente per rank)
        sql += " LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        # Esegui query
        cursor = self.conn.execute(sql, params)
        results = [dict(row) for row in cursor.fetchall()]
        
        # Registra statistiche
        execution_time = time.time() - start_time
        self._log_search(query, len(results), execution_time)
        
        return results
    
    def _prepare_fts_query(self, query: str) -> str:
        """
        Prepara query per FTS5 con supporto operatori
        
        Args:
            query: Query utente
            
        Returns:
            Query FTS5 formattata
        """
        # Se contiene già operatori FTS5, usa così com'è
        if any(op in query for op in ['"', 'AND', 'OR', 'NOT', '*']):
            return query
        
        # Altrimenti, cerca tutte le parole (AND implicito)
        words = query.split()
        return ' '.join(words)
    
    def advanced_search(self, query: str, search_in: List[str] = None,
                       filters: Optional[Dict] = None, limit: int = 50) -> List[Dict]:
        """
        Ricerca avanzata con selezione campi
        
        Args:
            query: Query di ricerca
            search_in: Lista di campi dove cercare (title, content, meta_description, etc.)
            filters: Filtri aggiuntivi
            limit: Numero massimo risultati
            
        Returns:
            Lista risultati
        """
        if not search_in:
            search_in = ['title', 'content']
        
        # Costruisci query FTS5 per campi specifici
        field_queries = [f"{field}:{query}" for field in search_in]
        fts_query = ' OR '.join(field_queries)
        
        return self.search(fts_query, filters, limit)
    
    def get_statistics(self) -> Dict:
        """
        Ottieni statistiche del database
        
        Returns:
            Dict con statistiche
        """
        stats = {}
        
        # Totale archivi indicizzati
        cursor = self.conn.execute("SELECT COUNT(*) as count FROM archives")
        stats['total_archives'] = cursor.fetchone()['count']
        
        # Archivi per dominio
        cursor = self.conn.execute("""
            SELECT domain, COUNT(*) as count 
            FROM archives 
            GROUP BY domain 
            ORDER BY count DESC 
            LIMIT 10
        """)
        stats['top_domains'] = [dict(row) for row in cursor.fetchall()]
        
        # Ricerche più frequenti
        cursor = self.conn.execute("""
            SELECT query, COUNT(*) as count, AVG(execution_time) as avg_time
            FROM search_stats 
            GROUP BY query 
            ORDER BY count DESC 
            LIMIT 10
        """)
        stats['top_searches'] = [dict(row) for row in cursor.fetchall()]
        
        # Dimensione database
        stats['db_size_mb'] = Path(self.db_path).stat().st_size / (1024 * 1024)
        
        return stats
    
    def _log_search(self, query: str, results_count: int, execution_time: float):
        """Registra statistiche di ricerca"""
        self.conn.execute("""
            INSERT INTO search_stats (query, results_count, searched_at, execution_time)
            VALUES (?, ?, ?, ?)
        """, (query, results_count, datetime.now().isoformat(), execution_time))
        self.conn.commit()
    
    def get_similar_archives(self, archive_id: int, limit: int = 10) -> List[Dict]:
        """
        Trova archivi simili basandosi sul contenuto
        
        Args:
            archive_id: ID dell'archivio di riferimento
            limit: Numero massimo di risultati
            
        Returns:
            Lista di archivi simili
        """
        # Ottieni titolo e contenuto dell'archivio
        cursor = self.conn.execute("""
            SELECT title, content FROM archives_fts WHERE rowid = ?
        """, (archive_id,))
        
        row = cursor.fetchone()
        if not row:
            return []
        
        # Estrai parole chiave (prime 10 parole più lunghe)
        title = row['title'] or ''
        words = re.findall(r'\w+', title.lower())
        keywords = sorted(set(words), key=len, reverse=True)[:10]
        
        if not keywords:
            return []
        
        # Cerca archivi con parole chiave simili
        query = ' OR '.join(keywords)
        results = self.search(query, limit=limit + 1)
        
        # Rimuovi l'archivio originale
        return [r for r in results if r['id'] != archive_id][:limit]
    
    def delete_archive(self, archive_id: int) -> bool:
        """
        Elimina un archivio dall'indice
        
        Args:
            archive_id: ID dell'archivio da eliminare
            
        Returns:
            True se eliminato con successo
        """
        try:
            self.conn.execute("DELETE FROM archives WHERE id = ?", (archive_id,))
            self.conn.execute("DELETE FROM archives_fts WHERE rowid = ?", (archive_id,))
            self.conn.commit()
            return True
        except Exception:
            return False
    
    def clear_index(self):
        """Svuota completamente l'indice"""
        self.conn.execute("DELETE FROM archives")
        self.conn.execute("DELETE FROM archives_fts")
        self.conn.execute("DELETE FROM search_stats")
        self.conn.commit()
    
    def close(self):
        """Chiudi connessione database"""
        if self.conn:
            self.conn.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


# Funzioni di utilità per batch processing
def batch_index_from_cdx(search_engine: WaybackSearchEngine, 
                         cdx_results: List[Dict],
                         max_archives: int = 100,
                         delay: float = 2.0) -> Dict:
    """
    Indicizza in batch risultati da CDX API
    
    Args:
        search_engine: Istanza del motore di ricerca
        cdx_results: Lista di risultati CDX
        max_archives: Numero massimo di archivi da indicizzare
        delay: Ritardo tra richieste (secondi)
        
    Returns:
        Dict con statistiche dell'indicizzazione
    """
    stats = {
        'total': 0,
        'success': 0,
        'skipped': 0,
        'errors': 0,
        'error_details': []
    }
    
    for i, result in enumerate(cdx_results[:max_archives]):
        if i > 0:
            time.sleep(delay)
        
        stats['total'] += 1
        
        archive_url = f"https://web.archive.org/web/{result['timestamp']}/{result['original']}"
        
        index_result = search_engine.index_archive(
            archive_url=archive_url,
            original_url=result['original'],
            timestamp=result['timestamp']
        )
        
        if index_result['status'] == 'success':
            stats['success'] += 1
        elif index_result['status'] == 'skipped':
            stats['skipped'] += 1
        else:
            stats['errors'] += 1
            stats['error_details'].append({
                'url': result['original'],
                'error': index_result.get('error')
            })
    
    return stats
