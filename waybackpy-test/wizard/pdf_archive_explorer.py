#!/usr/bin/env python3
"""
🔍 PDF Archive Explorer - Internet Archive PDF Search Tool

Applicazione specializzata per la ricerca e analisi di documenti PDF
negli archivi storici di Internet Archive tramite Wayback Machine.

Funzionalità principali:
- Ricerca PDF per URL/dominio in periodi specifici
- Analisi temporale della distribuzione dei documenti
- Download e visualizzazione metadati PDF
- Export risultati per analisi offline

Autore: PDF Archive Explorer Team
Versione: 2.0 - Specialized Edition
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import json
import re
import urllib.parse
from typing import Dict, List, Any, Optional
import sys
import os

# Configurazione waybackpy
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from waybackpy_lib import WaybackMachineCDXServerAPI, WaybackError
except ImportError as e:
    st.error(f"❌ Errore nell'importazione di waybackpy: {e}")
    st.stop()

from wayback_logger import get_rate_limited_logger

# Configurazione pagina
st.set_page_config(
    page_title="PDF Archive Explorer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizzato
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #e74c3c;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .subtitle {
        font-size: 1.2rem;
        color: #7f8c8d;
        text-align: center;
        margin-bottom: 2rem;
    }
    .search-section {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        margin: 1rem 0;
        color: white;
    }
    .results-section {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 5px solid #e74c3c;
    }
    .pdf-card {
        background-color: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border: 1px solid #ddd;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .metric-highlight {
        background: linear-gradient(45deg, #ff6b6b, #ee5a24);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
        margin: 0.2rem;
    }
    .timeline-section {
        background-color: #ecf0f1;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Inizializzazione stato sessione
if 'logger' not in st.session_state:
    st.session_state.logger = get_rate_limited_logger(requests_per_minute=12, delay_seconds=5)

if 'search_results' not in st.session_state:
    st.session_state.search_results = []

if 'selected_pdf' not in st.session_state:
    st.session_state.selected_pdf = None

if 'search_history' not in st.session_state:
    st.session_state.search_history = []


class PDFArchiveExplorer:
    """Classe principale per l'esplorazione degli archivi PDF."""
    
    def __init__(self):
        self.logger = st.session_state.logger
        
    def normalize_url(self, url: str) -> str:
        """Normalizza l'URL per la ricerca."""
        url = url.strip()
        
        # Rimuovi protocollo se presente
        if url.startswith(('http://', 'https://')):
            url = url.split('://', 1)[1]
        
        # Rimuovi www. se presente
        if url.startswith('www.'):
            url = url[4:]
        
        return url
    
    def build_search_patterns(self, base_url: str) -> List[str]:
        """Costruisce pattern di ricerca per massimizzare i risultati."""
        patterns = []
        
        # Pattern base
        patterns.append(f"http://{base_url}/*")
        patterns.append(f"https://{base_url}/*")
        patterns.append(f"http://www.{base_url}/*")
        patterns.append(f"https://www.{base_url}/*")
        
        # Se è un dominio, aggiungi sottodomini comuni
        if '/' not in base_url:
            subdomains = ['docs', 'files', 'download', 'media', 'static', 'assets']
            for sub in subdomains:
                patterns.append(f"http://{sub}.{base_url}/*")
                patterns.append(f"https://{sub}.{base_url}/*")
        
        return patterns
    
    def search_pdfs(self, url: str, start_date: datetime, end_date: datetime, 
                   max_results: int = 500) -> List[Dict[str, Any]]:
        """Cerca PDF negli archivi per l'URL specificato."""
        
        normalized_url = self.normalize_url(url)
        search_patterns = self.build_search_patterns(normalized_url)
        
        all_pdfs = []
        
        for pattern in search_patterns:
            try:
                # Applica rate limiting
                self.logger.apply_rate_limit()
                
                # Configura ricerca CDX
                cdx_api = WaybackMachineCDXServerAPI(
                    url=pattern,
                    start_timestamp=start_date.strftime("%Y%m%d"),
                    end_timestamp=end_date.strftime("%Y%m%d"),
                    filters=["mimetype:application/pdf"],
                    limit=str(max_results // len(search_patterns))
                )
                
                # Esegui ricerca
                snapshots = list(cdx_api.snapshots())
                
                for snapshot in snapshots:
                    pdf_info = {
                        'url': snapshot.original,
                        'archive_url': snapshot.archive_url,
                        'timestamp': snapshot.datetime_timestamp,
                        'size_bytes': int(snapshot.length) if snapshot.length.isdigit() else 0,
                        'filename': self.extract_filename(snapshot.original),
                        'domain': self.extract_domain(snapshot.original),
                        'year': snapshot.datetime_timestamp.year,
                        'month': snapshot.datetime_timestamp.month,
                        'status_code': snapshot.statuscode
                    }
                    all_pdfs.append(pdf_info)
                
                # Log successo
                self.logger.log_api_call(
                    api_type="cdx",
                    method="pdf_search",
                    url=pattern,
                    success=True,
                    response_time=1.0,
                    result_data={"pdfs_found": len(snapshots)},
                    apply_rate_limit=False
                )
                
            except Exception as e:
                # Log errore ma continua con altri pattern
                self.logger.log_api_call(
                    api_type="cdx",
                    method="pdf_search", 
                    url=pattern,
                    success=False,
                    response_time=1.0,
                    error=e,
                    apply_rate_limit=False
                )
                continue
        
        # Rimuovi duplicati basati su URL
        unique_pdfs = {}
        for pdf in all_pdfs:
            if pdf['url'] not in unique_pdfs:
                unique_pdfs[pdf['url']] = pdf
        
        return list(unique_pdfs.values())
    
    def extract_filename(self, url: str) -> str:
        """Estrae il nome del file dall'URL."""
        try:
            parsed = urllib.parse.urlparse(url)
            filename = os.path.basename(parsed.path)
            if filename and filename.endswith('.pdf'):
                return filename
            return "documento.pdf"
        except:
            return "documento.pdf"
    
    def extract_domain(self, url: str) -> str:
        """Estrae il dominio dall'URL."""
        try:
            parsed = urllib.parse.urlparse(url)
            return parsed.netloc.replace('www.', '')
        except:
            return "unknown"
    
    def analyze_pdf_distribution(self, pdfs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analizza la distribuzione temporale e per dimensione dei PDF."""
        if not pdfs:
            return {}
        
        df = pd.DataFrame(pdfs)
        
        analysis = {
            'total_pdfs': len(pdfs),
            'date_range': {
                'start': df['timestamp'].min(),
                'end': df['timestamp'].max()
            },
            'size_stats': {
                'total_mb': df['size_bytes'].sum() / (1024 * 1024),
                'avg_mb': df['size_bytes'].mean() / (1024 * 1024),
                'largest_mb': df['size_bytes'].max() / (1024 * 1024)
            },
            'yearly_distribution': df.groupby('year').size().to_dict(),
            'domain_distribution': df.groupby('domain').size().to_dict(),
            'top_files': df.nlargest(10, 'size_bytes')[['filename', 'size_bytes', 'timestamp']].to_dict('records')
        }
        
        return analysis


def main():
    """Funzione principale dell'applicazione."""
    
    # Header
    st.markdown('<h1 class="main-header">📄 PDF Archive Explorer</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Esplora e analizza documenti PDF negli archivi storici di Internet Archive</p>', unsafe_allow_html=True)
    
    explorer = PDFArchiveExplorer()
    
    # Sidebar per configurazioni
    with st.sidebar:
        st.title("🔧 Configurazioni")
        
        # Statistiche sessione
        st.subheader("📊 Sessione Corrente")
        metrics = st.session_state.logger.get_metrics_summary()
        if 'total_api_calls' in metrics:
            st.metric("Ricerche API", metrics['total_api_calls'])
            st.metric("Successi", metrics['successful_calls'])
            st.metric("Tempo Medio", f"{metrics['average_response_time_ms']}ms")
        
        st.markdown("---")
        
        # Cronologia ricerche
        st.subheader("📋 Cronologia")
        if st.session_state.search_history:
            for i, search in enumerate(st.session_state.search_history[-5:]):
                st.text(f"{search['url']} ({search['results']} PDF)")
        else:
            st.text("Nessuna ricerca ancora")
        
        # Reset
        if st.button("🔄 Reset Sessione"):
            st.session_state.search_results = []
            st.session_state.selected_pdf = None
            st.session_state.search_history = []
            st.rerun()
    
    # Sezione ricerca principale
    with st.container():
        st.markdown('<div class="search-section">', unsafe_allow_html=True)
        
        st.subheader("🔍 Ricerca PDF negli Archivi")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            search_url = st.text_input(
                "🌐 URL o Dominio da esplorare:",
                value="example.com",
                help="Inserisci un URL completo o solo il dominio (es: university.edu, company.com)"
            )
        
        with col2:
            max_results = st.number_input(
                "📊 Massimo risultati:",
                min_value=10,
                max_value=1000,
                value=200,
                step=50
            )
        
        # Selezione periodo
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input(
                "📅 Data inizio ricerca:",
                value=datetime.now().date() - timedelta(days=365*5),
                max_value=datetime.now().date()
            )
        
        with col2:
            end_date = st.date_input(
                "📅 Data fine ricerca:",
                value=datetime.now().date(),
                max_value=datetime.now().date()
            )
        
        # Pulsante ricerca
        if st.button("🚀 Avvia Ricerca PDF", type="primary", use_container_width=True):
            if search_url and start_date <= end_date:
                with st.spinner("🔍 Ricerca PDF negli archivi... Questo può richiedere alcuni minuti."):
                    
                    start_time = time.time()
                    results = explorer.search_pdfs(
                        search_url, 
                        datetime.combine(start_date, datetime.min.time()),
                        datetime.combine(end_date, datetime.max.time()),
                        max_results
                    )
                    search_time = time.time() - start_time
                    
                    st.session_state.search_results = results
                    
                    # Aggiungi alla cronologia
                    st.session_state.search_history.append({
                        'url': search_url,
                        'results': len(results),
                        'timestamp': datetime.now(),
                        'search_time': search_time
                    })
                    
                    st.rerun()
            else:
                st.error("❌ Verifica i parametri di ricerca")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Risultati ricerca
    if st.session_state.search_results:
        show_search_results(explorer)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #7f8c8d; padding: 1rem;'>
            <p>📄 <strong>PDF Archive Explorer</strong> - Specializzato nella ricerca di documenti PDF</p>
            <p>🌐 Basato su <a href='https://web.archive.org' target='_blank'>Internet Archive Wayback Machine</a></p>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_search_results(explorer: PDFArchiveExplorer):
    """Mostra i risultati della ricerca PDF."""
    
    results = st.session_state.search_results
    
    if not results:
        st.warning("⚠️ Nessun PDF trovato per i criteri di ricerca specificati.")
        return
    
    # Analisi risultati
    analysis = explorer.analyze_pdf_distribution(results)
    
    # Metriche principali
    st.markdown('<div class="results-section">', unsafe_allow_html=True)
    st.subheader(f"📊 Risultati Ricerca - {analysis['total_pdfs']} PDF Trovati")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f'<div class="metric-highlight">📄 {analysis["total_pdfs"]} PDF</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'<div class="metric-highlight">💾 {analysis["size_stats"]["total_mb"]:.1f} MB</div>', unsafe_allow_html=True)
    
    with col3:
        years_span = analysis['date_range']['end'].year - analysis['date_range']['start'].year
        st.markdown(f'<div class="metric-highlight">📅 {years_span} Anni</div>', unsafe_allow_html=True)
    
    with col4:
        domains_count = len(analysis['domain_distribution'])
        st.markdown(f'<div class="metric-highlight">🌐 {domains_count} Domini</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Visualizzazioni
    show_pdf_analytics(analysis)
    
    # Lista PDF dettagliata
    show_pdf_list(results)


def show_pdf_analytics(analysis: Dict[str, Any]):
    """Mostra analytics e visualizzazioni dei PDF."""
    
    st.markdown('<div class="timeline-section">', unsafe_allow_html=True)
    st.subheader("📈 Analisi Temporale e Distribuzione")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Distribuzione per anno
        if analysis['yearly_distribution']:
            years = list(analysis['yearly_distribution'].keys())
            counts = list(analysis['yearly_distribution'].values())
            
            fig = px.bar(
                x=years, 
                y=counts,
                title="📅 PDF per Anno",
                labels={'x': 'Anno', 'y': 'Numero PDF'},
                color=counts,
                color_continuous_scale='Reds'
            )
            fig.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Distribuzione per dominio
        if analysis['domain_distribution']:
            domains = list(analysis['domain_distribution'].keys())[:10]  # Top 10
            counts = [analysis['domain_distribution'][d] for d in domains]
            
            fig = px.pie(
                values=counts,
                names=domains,
                title="🌐 PDF per Dominio (Top 10)"
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    # Timeline dettagliata
    if len(analysis['yearly_distribution']) > 1:
        st.subheader("📊 Timeline Dettagliata")
        
        # Crea DataFrame per timeline
        timeline_data = []
        for year, count in analysis['yearly_distribution'].items():
            timeline_data.append({'Anno': year, 'PDF': count})
        
        df_timeline = pd.DataFrame(timeline_data)
        
        fig = px.line(
            df_timeline, 
            x='Anno', 
            y='PDF',
            title="📈 Evoluzione Temporale dei PDF Archiviati",
            markers=True
        )
        fig.update_traces(line_color='#e74c3c', line_width=3, marker_size=8)
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)


def show_pdf_list(results: List[Dict[str, Any]]):
    """Mostra la lista dettagliata dei PDF."""
    
    st.subheader("📋 Lista Completa PDF")
    
    # Filtri
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Filtro per anno
        years = sorted(set(pdf['year'] for pdf in results))
        selected_years = st.multiselect("📅 Filtra per Anno:", years, default=years)
    
    with col2:
        # Filtro per dominio
        domains = sorted(set(pdf['domain'] for pdf in results))
        selected_domains = st.multiselect("🌐 Filtra per Dominio:", domains, default=domains[:5])
    
    with col3:
        # Ordinamento
        sort_options = {
            "Data (Recente → Vecchio)": ("timestamp", False),
            "Data (Vecchio → Recente)": ("timestamp", True),
            "Dimensione (Grande → Piccolo)": ("size_bytes", False),
            "Dimensione (Piccolo → Grande)": ("size_bytes", True),
            "Nome File (A → Z)": ("filename", True)
        }
        sort_choice = st.selectbox("🔄 Ordina per:", list(sort_options.keys()))
        sort_key, sort_ascending = sort_options[sort_choice]
    
    # Applica filtri
    filtered_results = [
        pdf for pdf in results 
        if pdf['year'] in selected_years and pdf['domain'] in selected_domains
    ]
    
    # Ordina risultati
    filtered_results.sort(key=lambda x: x[sort_key], reverse=not sort_ascending)
    
    st.write(f"📊 Mostrando {len(filtered_results)} di {len(results)} PDF")
    
    # Mostra PDF in cards
    for i, pdf in enumerate(filtered_results[:50]):  # Limita a 50 per performance
        with st.container():
            st.markdown('<div class="pdf-card">', unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.markdown(f"**📄 {pdf['filename']}**")
                st.markdown(f"🌐 {pdf['domain']}")
                st.markdown(f"🔗 [URL Originale]({pdf['url']})")
            
            with col2:
                st.markdown(f"📅 **{pdf['timestamp'].strftime('%Y-%m-%d')}**")
                st.markdown(f"💾 **{pdf['size_bytes'] / 1024:.1f} KB**")
            
            with col3:
                if st.button(f"👁️ Visualizza", key=f"view_{i}"):
                    st.session_state.selected_pdf = pdf
                    st.rerun()
                
                if st.button(f"📥 Archivio", key=f"archive_{i}"):
                    st.markdown(f"[🔗 Apri nell'Archivio]({pdf['archive_url']})")
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Export risultati
    if st.button("📥 Esporta Risultati CSV"):
        df_export = pd.DataFrame(filtered_results)
        csv = df_export.to_csv(index=False)
        st.download_button(
            label="💾 Scarica CSV",
            data=csv,
            file_name=f"pdf_archive_search_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )


# Mostra dettagli PDF selezionato
if st.session_state.selected_pdf:
    show_pdf_details(st.session_state.selected_pdf)


def show_pdf_details(pdf: Dict[str, Any]):
    """Mostra i dettagli del PDF selezionato."""
    
    st.markdown("---")
    st.subheader(f"📄 Dettagli: {pdf['filename']}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📋 Informazioni Generali")
        st.markdown(f"**Nome File:** {pdf['filename']}")
        st.markdown(f"**Dominio:** {pdf['domain']}")
        st.markdown(f"**Dimensione:** {pdf['size_bytes'] / 1024:.1f} KB")
        st.markdown(f"**Data Archiviazione:** {pdf['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
        st.markdown(f"**Status Code:** {pdf['status_code']}")
    
    with col2:
        st.markdown("### 🔗 Collegamenti")
        st.markdown(f"[📄 URL Originale]({pdf['url']})")
        st.markdown(f"[🏛️ Visualizza nell'Archivio]({pdf['archive_url']})")
        
        # Analisi URL
        st.markdown("### 🔍 Analisi URL")
        url_parts = urllib.parse.urlparse(pdf['url'])
        st.markdown(f"**Protocollo:** {url_parts.scheme}")
        st.markdown(f"**Host:** {url_parts.netloc}")
        st.markdown(f"**Percorso:** {url_parts.path}")
    
    if st.button("❌ Chiudi Dettagli"):
        st.session_state.selected_pdf = None
        st.rerun()


if __name__ == "__main__":
    main()