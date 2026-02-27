#!/usr/bin/env python3
"""
Wayback Search Interface - Interfaccia Streamlit per il motore di ricerca

Interfaccia utente completa per indicizzare e cercare negli archivi Wayback.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time
from pathlib import Path

from search_engine import WaybackSearchEngine, batch_index_from_cdx
from waybackpy.cdx_api import WaybackMachineCDXServerAPI


def init_search_engine():
    """Inizializza il motore di ricerca nella sessione"""
    if 'search_engine' not in st.session_state:
        st.session_state.search_engine = WaybackSearchEngine()


def render_search_tab():
    """Renderizza tab di ricerca"""
    st.header("🔍 Ricerca Full-Text negli Archivi")
    
    # Statistiche rapide
    stats = st.session_state.search_engine.get_statistics()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📚 Archivi Indicizzati", f"{stats['total_archives']:,}")
    with col2:
        st.metric("💾 Dimensione DB", f"{stats['db_size_mb']:.2f} MB")
    with col3:
        top_domain = stats['top_domains'][0] if stats['top_domains'] else {'domain': 'N/A'}
        st.metric("🌐 Dominio Top", top_domain['domain'])
    with col4:
        top_search = stats['top_searches'][0] if stats['top_searches'] else {'query': 'N/A'}
        st.metric("🔥 Ricerca Top", top_search['query'][:20])
    
    st.divider()
    
    # Interfaccia di ricerca
    col_search, col_filters = st.columns([2, 1])
    
    with col_search:
        st.subheader("Cerca nei contenuti")
        
        # Query principale
        query = st.text_input(
            "🔎 Query di ricerca",
            placeholder="es: python tutorial, 'machine learning', AI AND robotics",
            help="Supporta operatori: AND, OR, NOT, 'frase esatta', prefix*"
        )
        
        # Modalità ricerca
        search_mode = st.radio(
            "Modalità",
            ["🎯 Semplice", "🔬 Avanzata"],
            horizontal=True
        )
        
        if search_mode == "🔬 Avanzata":
            search_fields = st.multiselect(
                "Cerca in:",
                ["title", "content", "meta_description", "meta_keywords", "headers", "links"],
                default=["title", "content"]
            )
        else:
            search_fields = None
    
    with col_filters:
        st.subheader("Filtri")
        
        # Filtro dominio
        domain_filter = st.text_input(
            "🌐 Dominio",
            placeholder="es: example.com"
        )
        
        # Filtro date
        use_date_filter = st.checkbox("📅 Filtra per data")
        date_from = None
        date_to = None
        
        if use_date_filter:
            col_date1, col_date2 = st.columns(2)
            with col_date1:
                date_from = st.date_input(
                    "Da",
                    value=datetime.now() - timedelta(days=365)
                )
            with col_date2:
                date_to = st.date_input(
                    "A",
                    value=datetime.now()
                )
        
        # Filtro tipo contenuto
        content_type = st.selectbox(
            "📄 Tipo contenuto",
            ["Tutti", "text/html", "application/pdf", "text/plain"]
        )
        
        # Numero risultati
        limit = st.slider("📊 Risultati max", 10, 200, 50, 10)
    
    # Bottone ricerca
    if st.button("🔍 Cerca", type="primary", use_container_width=True):
        if not query:
            st.warning("⚠️ Inserisci una query di ricerca")
            return
        
        with st.spinner("🔎 Ricerca in corso..."):
            # Prepara filtri
            filters = {}
            if domain_filter:
                filters['domain'] = domain_filter
            if use_date_filter and date_from:
                filters['date_from'] = date_from.strftime("%Y%m%d")
            if use_date_filter and date_to:
                filters['date_to'] = date_to.strftime("%Y%m%d")
            if content_type != "Tutti":
                filters['content_type'] = content_type
            
            # Esegui ricerca
            start_time = time.time()
            
            if search_mode == "🔬 Avanzata" and search_fields:
                results = st.session_state.search_engine.advanced_search(
                    query, search_fields, filters, limit
                )
            else:
                results = st.session_state.search_engine.search(
                    query, filters, limit
                )
            
            execution_time = time.time() - start_time
            
            # Salva risultati
            st.session_state.search_results = results
            st.session_state.search_query = query
            st.session_state.search_time = execution_time
    
    # Mostra risultati
    if 'search_results' in st.session_state:
        st.divider()
        
        results = st.session_state.search_results
        
        st.success(f"✅ Trovati {len(results)} risultati in {st.session_state.search_time:.2f}s")
        
        if results:
            # Opzioni visualizzazione
            view_mode = st.radio(
                "Visualizza come:",
                ["📋 Lista", "📊 Tabella", "📈 Timeline"],
                horizontal=True
            )
            
            if view_mode == "📋 Lista":
                render_results_list(results)
            elif view_mode == "📊 Tabella":
                render_results_table(results)
            else:
                render_results_timeline(results)


def render_results_list(results: List[Dict]):
    """Renderizza risultati come lista"""
    for i, result in enumerate(results, 1):
        with st.container():
            col1, col2 = st.columns([4, 1])
            
            with col1:
                # Titolo con link
                st.markdown(f"### {i}. [{result['title'] or 'Senza titolo'}]({result['archive_url']})")
                
                # URL e dominio
                st.caption(f"🌐 {result['url']} | 📅 {format_timestamp(result['timestamp'])}")
                
                # Snippet con evidenziazione
                if result.get('snippet'):
                    st.markdown(
                        f"<div style='background-color: #f0f2f6; padding: 10px; border-radius: 5px; margin: 10px 0;'>"
                        f"{result['snippet']}"
                        f"</div>",
                        unsafe_allow_html=True
                    )
            
            with col2:
                # Azioni
                if st.button("🔗 Apri", key=f"open_{result['id']}"):
                    st.markdown(f"[Apri archivio]({result['archive_url']})")
                
                if st.button("🔍 Simili", key=f"similar_{result['id']}"):
                    show_similar_archives(result['id'])
            
            st.divider()


def render_results_table(results: List[Dict]):
    """Renderizza risultati come tabella"""
    df = pd.DataFrame(results)
    
    # Formatta timestamp
    df['data'] = df['timestamp'].apply(format_timestamp)
    
    # Seleziona colonne
    display_df = df[['title', 'domain', 'data', 'archive_url']].copy()
    display_df.columns = ['Titolo', 'Dominio', 'Data', 'URL Archivio']
    
    # Mostra tabella
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "URL Archivio": st.column_config.LinkColumn("URL Archivio")
        }
    )
    
    # Export
    if st.button("📥 Esporta CSV"):
        csv = display_df.to_csv(index=False)
        st.download_button(
            "⬇️ Scarica CSV",
            csv,
            "search_results.csv",
            "text/csv"
        )


def render_results_timeline(results: List[Dict]):
    """Renderizza risultati come timeline"""
    df = pd.DataFrame(results)
    
    # Converti timestamp
    df['date'] = pd.to_datetime(df['timestamp'], format='%Y%m%d%H%M%S')
    df['year'] = df['date'].dt.year
    
    # Grafico timeline
    fig = px.scatter(
        df,
        x='date',
        y='domain',
        color='domain',
        hover_data=['title', 'url'],
        title="Timeline degli Archivi Trovati"
    )
    
    fig.update_layout(
        xaxis_title="Data",
        yaxis_title="Dominio",
        showlegend=False,
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Distribuzione per anno
    year_counts = df['year'].value_counts().sort_index()
    
    fig2 = px.bar(
        x=year_counts.index,
        y=year_counts.values,
        labels={'x': 'Anno', 'y': 'Numero Archivi'},
        title="Distribuzione per Anno"
    )
    
    st.plotly_chart(fig2, use_container_width=True)


def render_indexing_tab():
    """Renderizza tab di indicizzazione"""
    st.header("📥 Indicizzazione Archivi")
    
    tab1, tab2, tab3 = st.tabs(["🔗 Singolo URL", "📋 Batch da CDX", "📊 Stato Indicizzazione"])
    
    with tab1:
        render_single_indexing()
    
    with tab2:
        render_batch_indexing()
    
    with tab3:
        render_indexing_status()


def render_single_indexing():
    """Indicizzazione singolo archivio"""
    st.subheader("Indicizza un singolo archivio")
    
    col1, col2 = st.columns(2)
    
    with col1:
        archive_url = st.text_input(
            "🔗 URL Archivio Wayback",
            placeholder="https://web.archive.org/web/20230101120000/https://example.com"
        )
    
    with col2:
        original_url = st.text_input(
            "🌐 URL Originale",
            placeholder="https://example.com"
        )
    
    timestamp = st.text_input(
        "📅 Timestamp",
        placeholder="20230101120000",
        help="Formato: YYYYMMDDHHmmss"
    )
    
    force_reindex = st.checkbox("🔄 Forza reindicizzazione", value=False)
    
    if st.button("📥 Indicizza", type="primary"):
        if not all([archive_url, original_url, timestamp]):
            st.error("⚠️ Compila tutti i campi")
            return
        
        with st.spinner("📥 Indicizzazione in corso..."):
            result = st.session_state.search_engine.index_archive(
                archive_url, original_url, timestamp, force_reindex
            )
            
            if result['status'] == 'success':
                st.success(f"✅ Indicizzato con successo!")
                st.json(result)
            elif result['status'] == 'skipped':
                st.info(f"ℹ️ Archivio già indicizzato")
            else:
                st.error(f"❌ Errore: {result.get('error')}")


def render_batch_indexing():
    """Indicizzazione batch da CDX"""
    st.subheader("Indicizzazione batch da CDX API")
    
    st.info("💡 Questa funzione recupera archivi tramite CDX API e li indicizza automaticamente")
    
    col1, col2 = st.columns(2)
    
    with col1:
        url_pattern = st.text_input(
            "🌐 URL o Pattern",
            placeholder="example.com/*",
            help="Usa * per wildcard"
        )
        
        date_from = st.date_input(
            "📅 Data inizio",
            value=datetime.now() - timedelta(days=365)
        )
    
    with col2:
        max_archives = st.number_input(
            "📊 Max archivi da indicizzare",
            min_value=1,
            max_value=500,
            value=50,
            help="Attenzione: più archivi = più tempo"
        )
        
        date_to = st.date_input(
            "📅 Data fine",
            value=datetime.now()
        )
    
    delay = st.slider(
        "⏱️ Ritardo tra richieste (secondi)",
        min_value=1.0,
        max_value=10.0,
        value=2.0,
        step=0.5,
        help="Rispetta i rate limits"
    )
    
    if st.button("🚀 Avvia Indicizzazione Batch", type="primary"):
        if not url_pattern:
            st.error("⚠️ Inserisci un URL o pattern")
            return
        
        with st.spinner("📡 Recupero archivi da CDX..."):
            try:
                # Recupera da CDX
                cdx = WaybackMachineCDXServerAPI(
                    url=url_pattern,
                    start_timestamp=date_from.strftime("%Y%m%d"),
                    end_timestamp=date_to.strftime("%Y%m%d"),
                    filters=["statuscode:200"],
                    limit=max_archives
                )
                
                cdx_results = []
                for snapshot in cdx.snapshots():
                    cdx_results.append({
                        'original': snapshot.original,
                        'timestamp': snapshot.datetime_timestamp.strftime("%Y%m%d%H%M%S")
                    })
                
                st.info(f"📊 Trovati {len(cdx_results)} archivi da indicizzare")
                
                if cdx_results:
                    # Progress bar
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    # Indicizza
                    stats = {
                        'total': 0,
                        'success': 0,
                        'skipped': 0,
                        'errors': 0
                    }
                    
                    for i, result in enumerate(cdx_results):
                        progress = (i + 1) / len(cdx_results)
                        progress_bar.progress(progress)
                        status_text.text(f"Indicizzazione {i+1}/{len(cdx_results)}")
                        
                        if i > 0:
                            time.sleep(delay)
                        
                        archive_url = f"https://web.archive.org/web/{result['timestamp']}/{result['original']}"
                        
                        index_result = st.session_state.search_engine.index_archive(
                            archive_url=archive_url,
                            original_url=result['original'],
                            timestamp=result['timestamp']
                        )
                        
                        stats['total'] += 1
                        if index_result['status'] == 'success':
                            stats['success'] += 1
                        elif index_result['status'] == 'skipped':
                            stats['skipped'] += 1
                        else:
                            stats['errors'] += 1
                    
                    progress_bar.progress(1.0)
                    status_text.text("✅ Completato!")
                    
                    # Mostra statistiche
                    st.success("🎉 Indicizzazione completata!")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    col1.metric("📊 Totale", stats['total'])
                    col2.metric("✅ Successo", stats['success'])
                    col3.metric("⏭️ Saltati", stats['skipped'])
                    col4.metric("❌ Errori", stats['errors'])
                
            except Exception as e:
                st.error(f"❌ Errore: {str(e)}")


def render_indexing_status():
    """Mostra stato indicizzazione"""
    st.subheader("📊 Stato Indicizzazione")
    
    stats = st.session_state.search_engine.get_statistics()
    
    # Metriche principali
    col1, col2, col3 = st.columns(3)
    col1.metric("📚 Archivi Totali", f"{stats['total_archives']:,}")
    col2.metric("💾 Dimensione DB", f"{stats['db_size_mb']:.2f} MB")
    col3.metric("🌐 Domini Unici", len(stats['top_domains']))
    
    st.divider()
    
    # Top domini
    if stats['top_domains']:
        st.subheader("🏆 Top 10 Domini Indicizzati")
        
        df_domains = pd.DataFrame(stats['top_domains'])
        
        fig = px.bar(
            df_domains,
            x='count',
            y='domain',
            orientation='h',
            labels={'count': 'Numero Archivi', 'domain': 'Dominio'},
            title="Distribuzione per Dominio"
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Top ricerche
    if stats['top_searches']:
        st.subheader("🔥 Ricerche Più Frequenti")
        
        df_searches = pd.DataFrame(stats['top_searches'])
        df_searches['avg_time'] = df_searches['avg_time'].round(3)
        
        st.dataframe(
            df_searches,
            use_container_width=True,
            hide_index=True,
            column_config={
                'query': 'Query',
                'count': 'Volte',
                'avg_time': 'Tempo Medio (s)'
            }
        )


def show_similar_archives(archive_id: int):
    """Mostra archivi simili"""
    similar = st.session_state.search_engine.get_similar_archives(archive_id, limit=5)
    
    if similar:
        st.subheader("🔍 Archivi Simili")
        for arch in similar:
            st.markdown(f"- [{arch['title']}]({arch['archive_url']}) - {format_timestamp(arch['timestamp'])}")
    else:
        st.info("Nessun archivio simile trovato")


def format_timestamp(timestamp: str) -> str:
    """Formatta timestamp Wayback in data leggibile"""
    try:
        dt = datetime.strptime(timestamp, "%Y%m%d%H%M%S")
        return dt.strftime("%d/%m/%Y %H:%M")
    except:
        return timestamp


def main():
    """Funzione principale"""
    st.set_page_config(
        page_title="Wayback Search Engine",
        page_icon="🔍",
        layout="wide"
    )
    
    st.title("🔍 Wayback Machine Search Engine")
    st.caption("Motore di ricerca full-text per archivi Wayback Machine")
    
    # Inizializza
    init_search_engine()
    
    # Tabs principali
    tab1, tab2, tab3 = st.tabs(["🔍 Ricerca", "📥 Indicizzazione", "⚙️ Impostazioni"])
    
    with tab1:
        render_search_tab()
    
    with tab2:
        render_indexing_tab()
    
    with tab3:
        render_settings_tab()


def render_settings_tab():
    """Renderizza tab impostazioni"""
    st.header("⚙️ Impostazioni")
    
    st.subheader("🗑️ Gestione Database")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🧹 Pulisci Indice", type="secondary"):
            if st.checkbox("⚠️ Conferma eliminazione"):
                st.session_state.search_engine.clear_index()
                st.success("✅ Indice pulito")
                st.rerun()
    
    with col2:
        stats = st.session_state.search_engine.get_statistics()
        st.metric("📊 Archivi da eliminare", stats['total_archives'])
    
    st.divider()
    
    st.subheader("ℹ️ Informazioni")
    st.info("""
    **Funzionalità del Search Engine:**
    - 🔍 Ricerca full-text con FTS5
    - 📊 Indicizzazione automatica contenuti
    - 🎯 Filtri avanzati (dominio, data, tipo)
    - 📈 Statistiche e analytics
    - 🔗 Ricerca archivi simili
    - 📥 Batch indexing da CDX API
    """)


if __name__ == "__main__":
    main()
