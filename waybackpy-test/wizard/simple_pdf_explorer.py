#!/usr/bin/env python3
"""
📄 Simple PDF Explorer - Frontend Streamlit Semplificato

Un'interfaccia web semplice e intuitiva per la ricerca di documenti PDF
negli archivi storici di Internet Archive.

Caratteristiche:
- Design pulito e minimalista
- Workflow lineare e intuitivo
- Risultati chiari e actionable
- Export facile dei dati

Autore: Simple PDF Explorer Team
Versione: 1.0 - Simplified Frontend
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import time
import urllib.parse
import os
import sys

# Setup waybackpy
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from waybackpy_lib import WaybackMachineCDXServerAPI, WaybackError
    from wayback_logger import get_rate_limited_logger
except ImportError as e:
    st.error(f"❌ Errore nell'importazione delle librerie: {e}")
    st.stop()

# Configurazione pagina
st.set_page_config(
    page_title="Simple PDF Explorer",
    page_icon="📄",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Mostra URL personalizzato nell'interfaccia
st.sidebar.markdown("### 🌐 Accesso Applicazione")
st.sidebar.markdown("**URL:** http://localhost:8505")
st.sidebar.markdown("**Porta:** 8505")
st.sidebar.markdown("---")

# CSS semplice e pulito
st.markdown("""
<style>
    .main-title {
        font-size: 2.5rem;
        color: #2c3e50;
        text-align: center;
        margin-bottom: 0.5rem;
        font-weight: 600;
    }
    .subtitle {
        font-size: 1.1rem;
        color: #7f8c8d;
        text-align: center;
        margin-bottom: 2rem;
    }
    .search-container {
        background-color: #f8f9fa;
        padding: 2rem;
        border-radius: 10px;
        margin: 1.5rem 0;
        border: 1px solid #e9ecef;
    }
    .result-card {
        background-color: white;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
        border: 1px solid #dee2e6;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .metric-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
        margin: 0.5rem;
    }
    .pdf-item {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 6px;
        margin: 0.5rem 0;
        border-left: 4px solid #007bff;
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 6px;
        border: 1px solid #c3e6cb;
        margin: 1rem 0;
    }
    .error-message {
        background-color: #f8d7da;
        color: #721c24;
        padding: 1rem;
        border-radius: 6px;
        border: 1px solid #f5c6cb;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Inizializzazione stato
if 'search_results' not in st.session_state:
    st.session_state.search_results = []
if 'search_performed' not in st.session_state:
    st.session_state.search_performed = False
if 'logger' not in st.session_state:
    st.session_state.logger = get_rate_limited_logger(requests_per_minute=10, delay_seconds=6)


def normalize_url(url):
    """Normalizza l'URL per la ricerca."""
    url = url.strip().lower()
    
    # Rimuovi protocollo
    if url.startswith(('http://', 'https://')):
        url = url.split('://', 1)[1]
    
    # Rimuovi www
    if url.startswith('www.'):
        url = url[4:]
    
    # Rimuovi trailing slash
    url = url.rstrip('/')
    
    return url


def search_pdfs(domain, start_date, end_date, max_results=100):
    """Cerca PDF per il dominio specificato."""
    
    normalized_domain = normalize_url(domain)
    
    # Pattern di ricerca semplici ma efficaci
    search_patterns = [
        f"https://{normalized_domain}/*",
        f"http://{normalized_domain}/*",
        f"https://www.{normalized_domain}/*",
        f"http://www.{normalized_domain}/*"
    ]
    
    all_pdfs = []
    
    for pattern in search_patterns:
        try:
            # Rate limiting
            st.session_state.logger.apply_rate_limit()
            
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
                # Estrai nome file
                filename = os.path.basename(urllib.parse.urlparse(snapshot.original).path)
                if not filename or not filename.endswith('.pdf'):
                    filename = "documento.pdf"
                
                # Calcola dimensione in KB
                size_kb = int(snapshot.length) / 1024 if snapshot.length.isdigit() else 0
                
                pdf_info = {
                    'filename': filename,
                    'url': snapshot.original,
                    'archive_url': snapshot.archive_url,
                    'date': snapshot.datetime_timestamp.strftime('%Y-%m-%d'),
                    'size_kb': round(size_kb, 1),
                    'year': snapshot.datetime_timestamp.year
                }
                all_pdfs.append(pdf_info)
                
        except Exception as e:
            # Continua con altri pattern anche se uno fallisce
            continue
    
    # Rimuovi duplicati basati su URL
    unique_pdfs = {}
    for pdf in all_pdfs:
        if pdf['url'] not in unique_pdfs:
            unique_pdfs[pdf['url']] = pdf
    
    return list(unique_pdfs.values())


def main():
    """Interfaccia principale."""
    
    # Header
    st.markdown('<h1 class="main-title">📄 Simple PDF Explorer</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Trova documenti PDF negli archivi storici di Internet Archive</p>', unsafe_allow_html=True)
    
    # Container di ricerca
    with st.container():
        st.markdown('<div class="search-container">', unsafe_allow_html=True)
        
        st.subheader("🔍 Configura la tua ricerca")
        
        # Input principali
        col1, col2 = st.columns([2, 1])
        
        with col1:
            domain = st.text_input(
                "🌐 Dominio o URL da esplorare:",
                value="",
                placeholder="esempio: university.edu, company.com",
                help="Inserisci il dominio del sito da esplorare (senza http://)"
            )
        
        with col2:
            max_results = st.selectbox(
                "📊 Numero risultati:",
                [50, 100, 200, 500],
                index=1,
                help="Più risultati = ricerca più lunga"
            )
        
        # Selezione periodo
        st.write("📅 **Periodo di ricerca:**")
        col1, col2 = st.columns(2)
        
        with col1:
            start_date = st.date_input(
                "Data inizio:",
                value=datetime.now().date() - timedelta(days=365*3),
                max_value=datetime.now().date()
            )
        
        with col2:
            end_date = st.date_input(
                "Data fine:",
                value=datetime.now().date(),
                max_value=datetime.now().date()
            )
        
        # Pulsante ricerca
        st.write("")  # Spazio
        search_clicked = st.button(
            "🚀 Avvia Ricerca PDF",
            type="primary",
            use_container_width=True
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Esegui ricerca
    if search_clicked:
        if not domain:
            st.markdown('<div class="error-message">❌ Inserisci un dominio da esplorare</div>', unsafe_allow_html=True)
        elif start_date > end_date:
            st.markdown('<div class="error-message">❌ La data di inizio deve essere precedente alla data di fine</div>', unsafe_allow_html=True)
        else:
            # Esegui ricerca
            with st.spinner(f"🔍 Ricerca PDF su {domain}... Questo può richiedere alcuni minuti."):
                
                start_time = time.time()
                results = search_pdfs(domain, start_date, end_date, max_results)
                search_time = time.time() - start_time
                
                st.session_state.search_results = results
                st.session_state.search_performed = True
                
                # Messaggio di completamento
                if results:
                    st.markdown(
                        f'<div class="success-message">✅ Ricerca completata! Trovati {len(results)} PDF in {search_time:.1f} secondi</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.markdown(
                        '<div class="error-message">⚠️ Nessun PDF trovato per questo dominio nel periodo specificato</div>',
                        unsafe_allow_html=True
                    )
    
    # Mostra risultati se disponibili
    if st.session_state.search_performed and st.session_state.search_results:
        show_results()


def show_results():
    """Mostra i risultati della ricerca."""
    
    results = st.session_state.search_results
    
    if not results:
        return
    
    st.markdown("---")
    st.subheader(f"📊 Risultati - {len(results)} PDF trovati")
    
    # Metriche rapide
    col1, col2, col3, col4 = st.columns(4)
    
    total_size = sum(pdf['size_kb'] for pdf in results)
    years = set(pdf['year'] for pdf in results)
    avg_size = total_size / len(results) if results else 0
    
    with col1:
        st.markdown(f'<div class="metric-box"><strong>{len(results)}</strong><br>PDF Trovati</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'<div class="metric-box"><strong>{total_size:.1f} KB</strong><br>Dimensione Totale</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'<div class="metric-box"><strong>{len(years)}</strong><br>Anni Coperti</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown(f'<div class="metric-box"><strong>{avg_size:.1f} KB</strong><br>Dimensione Media</div>', unsafe_allow_html=True)
    
    # Grafico timeline se ci sono abbastanza dati
    if len(years) > 1:
        st.subheader("📈 Distribuzione Temporale")
        
        # Crea DataFrame per il grafico
        year_counts = {}
        for pdf in results:
            year = pdf['year']
            year_counts[year] = year_counts.get(year, 0) + 1
        
        df_timeline = pd.DataFrame([
            {'Anno': year, 'PDF': count} 
            for year, count in sorted(year_counts.items())
        ])
        
        fig = px.bar(
            df_timeline, 
            x='Anno', 
            y='PDF',
            title="Numero di PDF per Anno",
            color='PDF',
            color_continuous_scale='Blues'
        )
        fig.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Lista PDF
    st.subheader("📋 Lista Documenti PDF")
    
    # Filtri semplici
    col1, col2 = st.columns(2)
    
    with col1:
        # Filtro per anno
        available_years = sorted(set(pdf['year'] for pdf in results))
        if len(available_years) > 1:
            selected_years = st.multiselect(
                "Filtra per anno:",
                available_years,
                default=available_years
            )
        else:
            selected_years = available_years
    
    with col2:
        # Ordinamento
        sort_options = {
            "Data (Recente → Vecchio)": lambda x: x['date'],
            "Data (Vecchio → Recente)": lambda x: x['date'],
            "Dimensione (Grande → Piccolo)": lambda x: x['size_kb'],
            "Nome File (A → Z)": lambda x: x['filename'].lower()
        }
        sort_choice = st.selectbox("Ordina per:", list(sort_options.keys()))
    
    # Applica filtri
    filtered_results = [pdf for pdf in results if pdf['year'] in selected_years]
    
    # Applica ordinamento
    reverse_sort = "Recente → Vecchio" in sort_choice or "Grande → Piccolo" in sort_choice
    filtered_results.sort(key=sort_options[sort_choice], reverse=reverse_sort)
    
    # Mostra PDF (massimo 50 per performance)
    display_results = filtered_results[:50]
    
    if len(filtered_results) > 50:
        st.info(f"📋 Mostrando i primi 50 di {len(filtered_results)} PDF filtrati")
    
    for i, pdf in enumerate(display_results):
        st.markdown(f'<div class="pdf-item">', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.markdown(f"**📄 {pdf['filename']}**")
            st.markdown(f"🔗 [Visualizza originale]({pdf['url']})")
        
        with col2:
            st.markdown(f"📅 **{pdf['date']}**")
            st.markdown(f"💾 **{pdf['size_kb']} KB**")
        
        with col3:
            st.markdown(f"[🏛️ Archivio]({pdf['archive_url']})")
            if st.button("📋 Copia URL", key=f"copy_{i}"):
                st.code(pdf['url'])
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Export risultati
    st.markdown("---")
    st.subheader("💾 Esporta Risultati")
    
    if st.button("📥 Scarica CSV", type="secondary"):
        # Prepara DataFrame per export
        df_export = pd.DataFrame(filtered_results)
        csv_data = df_export.to_csv(index=False)
        
        st.download_button(
            label="💾 Download CSV",
            data=csv_data,
            file_name=f"pdf_search_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    # Pulsante per nuova ricerca
    if st.button("🔄 Nuova Ricerca", type="secondary"):
        st.session_state.search_results = []
        st.session_state.search_performed = False
        st.rerun()


# Footer semplice
def show_footer():
    """Footer dell'applicazione."""
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #6c757d; padding: 1rem;'>
            <p>📄 <strong>Simple PDF Explorer</strong> - Ricerca semplificata di documenti PDF</p>
            <p>🌐 Basato su <a href='https://web.archive.org' target='_blank'>Internet Archive Wayback Machine</a></p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
    show_footer()