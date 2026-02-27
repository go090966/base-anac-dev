#!/usr/bin/env python3
"""
Wayback Machine API Tester - Streamlit Web Interface

Un'applicazione web interattiva per testare le API di Wayback Machine
utilizzando Streamlit per un'interfaccia utente moderna e reattiva.

Autore: Wayback API Tester
Data: 2024
"""

import streamlit as st
import pandas as pd  # type: ignore
import plotly.express as px  # type: ignore
import plotly.graph_objects as go  # type: ignore
from datetime import datetime, timedelta
import time
import json
from typing import Dict, List, Any, Optional
import sys
import os

# Aggiungi il percorso per waybackpy
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from waybackpy.availability_api import WaybackMachineAvailabilityAPI
    from waybackpy.save_api import WaybackMachineSaveAPI
    from waybackpy.cdx_api import WaybackMachineCDXServerAPI
    from waybackpy.exceptions import WaybackError
except ImportError as e:
    st.error(f"Errore nell'importazione di waybackpy: {e}")
    st.stop()

from wayback_logger import WaybackAPILogger, get_rate_limited_logger

# Configurazione della pagina
st.set_page_config(
    page_title="Wayback Machine API Tester",
    page_icon="🕰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizzato per migliorare l'aspetto
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .api-section {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 5px solid #1f77b4;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# Inizializzazione del logger con rate limiting
if 'logger' not in st.session_state:
    st.session_state.logger = get_rate_limited_logger(requests_per_minute=15, delay_seconds=4)

# Inizializzazione dello stato della sessione
if 'api_results' not in st.session_state:
    st.session_state.api_results = []

if 'test_history' not in st.session_state:
    st.session_state.test_history = []

# Inizializzazione dello stato del wizard
if 'wizard_step' not in st.session_state:
    st.session_state.wizard_step = 1
if 'wizard_url' not in st.session_state:
    st.session_state.wizard_url = ""
if 'availability_result' not in st.session_state:
    st.session_state.availability_result = None
if 'wizard_mode' not in st.session_state:
    st.session_state.wizard_mode = False

def main():
    """Funzione principale dell'applicazione Streamlit."""
    
    # Header principale
    st.markdown('<h1 class="main-header">🕰️ Wayback Machine API Tester</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar per la navigazione
    with st.sidebar:
        st.title("🚀 Navigazione")
        
        # Opzione per attivare/disattivare il wizard
        wizard_mode = st.toggle("🧙‍♂️ Modalità Wizard", value=st.session_state.wizard_mode)
        st.session_state.wizard_mode = wizard_mode
        
        if not wizard_mode:
            page = st.selectbox(
                "Seleziona una sezione:",
                [
                    "🏠 Dashboard",
                    "🔍 Availability API",
                    "💾 Save API",
                    "📊 CDX API",
                    "📄 PDF Scanner",
                    "📈 Analytics",
                    "⚙️ Configurazioni"
                ]
            )
        else:
            st.markdown("### 🧙‍♂️ Wizard Attivo")
            show_wizard_progress()
        
        st.markdown("---")
        st.markdown("### 📋 Stato Sessione")
        
        # Metriche rapide nella sidebar
        metrics = st.session_state.logger.get_metrics_summary()
        if 'total_api_calls' in metrics:
            st.metric("Chiamate API", metrics['total_api_calls'])
            st.metric("Tasso Successo", f"{metrics['success_rate']}%")
            st.metric("Tempo Medio", f"{metrics['average_response_time_ms']}ms")
    
    # Routing delle pagine
    if wizard_mode:
        show_wizard()
    elif page == "🏠 Dashboard":
        show_dashboard()
    elif page == "🔍 Availability API":
        show_availability_api()
    elif page == "💾 Save API":
        show_save_api()
    elif page == "📊 CDX API":
        show_cdx_api()
    elif page == "📄 PDF Scanner":
        show_pdf_scanner_page()
    elif page == "📈 Analytics":
        show_analytics()
    elif page == "⚙️ Configurazioni":
        show_settings()

def show_dashboard():
    """Mostra la dashboard principale con panoramica delle metriche."""
    
    st.header("📊 Dashboard Principale")
    
    # Metriche principali
    col1, col2, col3, col4 = st.columns(4)
    
    metrics = st.session_state.logger.get_metrics_summary()
    
    with col1:
        st.metric(
            "Chiamate API Totali",
            metrics.get('total_api_calls', 0),
            delta=None
        )
    
    with col2:
        st.metric(
            "Chiamate Riuscite",
            metrics.get('successful_calls', 0),
            delta=None
        )
    
    with col3:
        st.metric(
            "Tasso di Successo",
            f"{metrics.get('success_rate', 0)}%",
            delta=None
        )
    
    with col4:
        st.metric(
            "Tempo Medio Risposta",
            f"{metrics.get('average_response_time_ms', 0)}ms",
            delta=None
        )
    
    st.markdown("---")
    
    # Grafici delle metriche
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Chiamate per API")
        calls_by_api = metrics.get('calls_by_api', {})
        if calls_by_api:
            df_api = pd.DataFrame(list(calls_by_api.items()), columns=['API', 'Chiamate'])
            fig = px.pie(df_api, values='Chiamate', names='API', title="Distribuzione Chiamate API")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Nessuna chiamata API registrata ancora.")
    
    with col2:
        st.subheader("🚨 Errori per Tipo")
        errors_by_type = metrics.get('errors_by_type', {})
        if errors_by_type:
            df_errors = pd.DataFrame(list(errors_by_type.items()), columns=['Tipo Errore', 'Occorrenze'])
            fig = px.bar(df_errors, x='Tipo Errore', y='Occorrenze', title="Errori per Tipo")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.success("Nessun errore registrato! 🎉")
    
    # Cronologia recente
    st.subheader("📋 Cronologia Recente")
    if st.session_state.test_history:
        df_history = pd.DataFrame(st.session_state.test_history[-10:])  # Ultimi 10
        st.dataframe(df_history, use_container_width=True)
    else:
        st.info("Nessun test eseguito ancora. Inizia testando una delle API!")

def show_availability_api():
    """Interfaccia per testare l'Availability API."""
    
    st.header("🔍 Availability API Tester")
    st.markdown("Trova archivi disponibili per un URL specifico nella Wayback Machine.")
    
    with st.container():
        st.markdown('<div class="api-section">', unsafe_allow_html=True)
        
        # Input form
        col1, col2 = st.columns([2, 1])
        
        with col1:
            url = st.text_input(
                "🌐 URL da cercare:",
                value="https://example.com",
                help="Inserisci l'URL completo (incluso http:// o https://)"
            )
        
        with col2:
            test_type = st.selectbox(
                "Tipo di test:",
                ["Più Recente", "Più Vecchio", "Vicino a Data"]
            )
        
        # Opzioni aggiuntive per "Vicino a Data"
        if test_type == "Vicino a Data":
            target_date = st.date_input(
                "📅 Data target:",
                value=datetime.now().date() - timedelta(days=365)
            )
        
        # Pulsante per eseguire il test
        if st.button("🚀 Esegui Test Availability", type="primary"):
            if url:
                with st.spinner("Eseguendo test Availability API..."):
                    run_availability_test(url, test_type, target_date if test_type == "Vicino a Data" else None)
            else:
                st.error("Per favore inserisci un URL valido.")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Mostra risultati se disponibili
    show_recent_results("availability")

def run_availability_test(url: str, test_type: str, target_date: Optional[datetime] = None):
    """Esegue il test dell'Availability API."""
    
    try:
        # Applica rate limiting prima della chiamata API
        st.session_state.logger.apply_rate_limit()
        
        start_time = time.time()
        
        # Inizializza l'API
        availability_api = WaybackMachineAvailabilityAPI(url)
        
        result = None
        method_used = ""
        
        # Esegui il test basato sul tipo
        if test_type == "Più Recente":
            result = availability_api.newest()
            method_used = "newest()"
        elif test_type == "Più Vecchio":
            result = availability_api.oldest()
            method_used = "oldest()"
        elif test_type == "Vicino a Data" and target_date:
            result = availability_api.near(year=target_date.year, month=target_date.month, day=target_date.day)
            method_used = f"near({target_date})"
        
        execution_time = time.time() - start_time
        
        # Log dell'operazione
        st.session_state.logger.log_api_call(
            api_type="availability",
            method=method_used,
            url=url,
            success=True,
            response_time=execution_time
        )
        
        # Mostra risultati
        if result and hasattr(result, 'archive_url'):
            st.success(f"✅ Archivio trovato! ({execution_time:.2f}s)")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.info(f"**URL Archivio:** {result.archive_url}")
                st.info(f"**Timestamp:** {result.timestamp}")
            
            with col2:
                st.info(f"**URL Originale:** {result.url}")
                st.info(f"**Metodo:** {method_used}")
            
            # Aggiungi alla cronologia
            st.session_state.test_history.append({
                'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'API': 'Availability',
                'Metodo': method_used,
                'URL': url,
                'Stato': 'Successo',
                'Tempo (s)': round(execution_time, 2)
            })
            
            # Pulsante per aprire l'archivio
            if st.button("🔗 Apri Archivio", key="open_archive"):
                st.markdown(f"[Clicca qui per aprire l'archivio]({result.archive_url})")
        
        else:
            st.warning("⚠️ Nessun archivio trovato per questo URL.")
    
    except Exception as e:
        execution_time = time.time() - start_time
        error_str = str(e)
        
        # Controlla se è un caso di "nessun archivio trovato" invece di un errore reale
        if ('archived_snapshots": {}' in error_str or 
            'No snapshots found' in error_str or
            'archived_snapshots' in error_str and '{}' in error_str):
            
            # Log come successo ma senza risultati
            st.session_state.logger.log_api_call(
                api_type="availability",
                method=method_used,
                url=url,
                success=True,
                response_time=execution_time
            )
            
            st.warning("⚠️ Nessun archivio trovato per questo URL nella Wayback Machine.")
            st.info("💡 **Suggerimento:** Prova a salvare questa pagina usando l'API Save per creare un nuovo archivio.")
            
            # Aggiungi alla cronologia come "Nessun risultato"
            st.session_state.test_history.append({
                'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'API': 'Availability',
                'Metodo': method_used,
                'URL': url,
                'Stato': 'Nessun archivio',
                'Tempo (s)': round(execution_time, 2)
            })
        else:
            # Log dell'errore reale
            st.session_state.logger.log_api_call(
                api_type="availability",
                method=method_used,
                url=url,
                success=False,
                response_time=execution_time,
                error=e
            )
            
            st.error(f"❌ Errore durante il test: {error_str}")
            
            # Aggiungi alla cronologia
            st.session_state.test_history.append({
                'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'API': 'Availability',
                'Metodo': method_used,
                'URL': url,
                'Stato': 'Errore',
                'Tempo (s)': round(execution_time, 2)
            })

def show_save_api():
    """Interfaccia per testare la Save API."""
    
    st.header("💾 Save API Tester")
    st.markdown("Salva una pagina web nella Wayback Machine.")
    
    with st.container():
        st.markdown('<div class="api-section">', unsafe_allow_html=True)
        
        # Input form
        url = st.text_input(
            "🌐 URL da salvare:",
            value="https://example.com",
            help="Inserisci l'URL completo da salvare nella Wayback Machine"
        )
        
        # Opzioni avanzate
        with st.expander("⚙️ Opzioni Avanzate"):
            capture_all = st.checkbox(
                "Cattura tutti gli elementi",
                value=True,
                help="Include CSS, JavaScript e altri asset"
            )
            
            capture_outlinks = st.checkbox(
                "Cattura link esterni",
                value=False,
                help="Salva anche le pagine linkate"
            )
        
        # Pulsante per eseguire il salvataggio
        if st.button("💾 Salva nella Wayback Machine", type="primary"):
            if url:
                with st.spinner("Salvando nella Wayback Machine..."):
                    run_save_test(url, capture_all, capture_outlinks)
            else:
                st.error("Per favore inserisci un URL valido.")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Mostra risultati se disponibili
    show_recent_results("save")

def run_save_test(url: str, capture_all: bool = True, capture_outlinks: bool = False):
    """Esegue il test della Save API."""
    
    try:
        # Applica rate limiting prima della chiamata API
        st.session_state.logger.apply_rate_limit()
        
        start_time = time.time()
        
        # Inizializza l'API
        save_api = WaybackMachineSaveAPI(url)
        
        # Esegui il salvataggio
        result = save_api.save()
        
        execution_time = time.time() - start_time
        
        # Log dell'operazione
        st.session_state.logger.log_api_call(
            api_type="save",
            method="save()",
            url=url,
            success=True,
            response_time=execution_time
        )
        
        # Mostra risultati
        if result and hasattr(result, 'archive_url'):
            st.success(f"✅ Pagina salvata con successo! ({execution_time:.2f}s)")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if hasattr(result, 'archive_url'):
                    st.info(f"**URL Archivio:** {result.archive_url}")
                if hasattr(result, 'timestamp'):
                    st.info(f"**Timestamp:** {result.timestamp}")
            
            with col2:
                if hasattr(result, 'url'):
                    st.info(f"**URL Originale:** {result.url}")
                st.info(f"**Stato:** Salvato")
            
            # Aggiungi alla cronologia
            st.session_state.test_history.append({
                'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'API': 'Save',
                'Metodo': 'save()',
                'URL': url,
                'Stato': 'Successo',
                'Tempo (s)': round(execution_time, 2)
            })
            
            # Pulsante per aprire l'archivio
            if st.button("🔗 Visualizza Archivio Salvato", key="view_saved"):
                if hasattr(result, 'archive_url'):
                    st.markdown(f"[Clicca qui per visualizzare l'archivio salvato]({result.archive_url})")
                else:
                    st.error("URL dell'archivio non disponibile")
        
        else:
            st.warning("⚠️ Il salvataggio non è riuscito.")
    
    except Exception as e:
        execution_time = time.time() - start_time
        
        # Log dell'errore
        st.session_state.logger.log_api_call(
            api_type="save",
            method="save()",
            url=url,
            success=False,
            response_time=execution_time,
            error=e
        )
        
        st.error(f"❌ Errore durante il salvataggio: {str(e)}")
        
        # Aggiungi alla cronologia
        st.session_state.test_history.append({
            'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'API': 'Save',
            'Metodo': 'save()',
            'URL': url,
            'Stato': 'Errore',
            'Tempo (s)': round(execution_time, 2)
        })

def show_cdx_api():
    """Interfaccia per testare la CDX API."""
    
    st.header("📊 CDX API Tester")
    st.markdown("Cerca e analizza snapshot storici utilizzando la CDX Server API.")
    
    with st.container():
        st.markdown('<div class="api-section">', unsafe_allow_html=True)
        
        # Input form
        col1, col2 = st.columns([2, 1])
        
        with col1:
            url = st.text_input(
                "🌐 URL da cercare:",
                value="https://example.com",
                help="Inserisci l'URL per cercare snapshot storici"
            )
        
        with col2:
            limit = st.number_input(
                "📊 Limite risultati:",
                min_value=1,
                max_value=1000,
                value=100,
                help="Numero massimo di snapshot da recuperare"
            )
        
        # Filtri temporali
        col1, col2 = st.columns(2)
        
        with col1:
            from_date = st.date_input(
                "📅 Data inizio:",
                value=datetime.now().date() - timedelta(days=365*2)
            )
        
        with col2:
            to_date = st.date_input(
                "📅 Data fine:",
                value=datetime.now().date()
            )
        
        # Opzioni avanzate
        with st.expander("⚙️ Filtri Avanzati"):
            col1, col2 = st.columns(2)
            
            with col1:
                match_type = st.selectbox(
                    "Tipo di corrispondenza:",
                    ["exact", "prefix", "host", "domain"]
                )
                
                collapse = st.selectbox(
                    "Raggruppa per:",
                    ["None", "timestamp", "original", "mimetype", "statuscode"]
                )
            
            with col2:
                filter_status = st.multiselect(
                    "Codici di stato:",
                    ["200", "301", "302", "404", "500"],
                    default=["200"]
                )
                
                filter_mimetype = st.selectbox(
                    "Tipo MIME:",
                    ["Tutti", "text/html", "application/pdf", "image/jpeg", "image/png"]
                )
        
        # Pulsante per eseguire la ricerca
        if st.button("🔍 Cerca Snapshot", type="primary"):
            if url:
                with st.spinner("Cercando snapshot nella CDX API..."):
                    run_cdx_test(url, from_date, to_date, limit, match_type, collapse, filter_status, filter_mimetype)
            else:
                st.error("Per favore inserisci un URL valido.")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Mostra risultati se disponibili
    show_recent_results("cdx")

def run_cdx_test(url: str, from_date, to_date, limit: int, match_type: str, 
                collapse: str, filter_status: List[str], filter_mimetype: str):
    """Esegue il test della CDX API."""
    
    try:
        # Applica rate limiting prima della chiamata API
        st.session_state.logger.apply_rate_limit()
        
        start_time = time.time()
        
        # Prepara i filtri
        filters = []
        if filter_status:
            for status in filter_status:
                filters.append(f"statuscode:{status}")
        if filter_mimetype and filter_mimetype != "Tutti":
            filters.append(f"mimetype:{filter_mimetype}")
        
        # Prepara collapses
        collapses = [collapse] if collapse != "None" else None
        
        # Inizializza l'API con i parametri corretti
        cdx_api = WaybackMachineCDXServerAPI(
            url=url,
            start_timestamp=from_date.strftime("%Y%m%d"),
            end_timestamp=to_date.strftime("%Y%m%d"),
            limit=str(limit),
            match_type=match_type,
            filters=filters if filters else None,
            collapses=collapses
        )
        
        # Esegui la ricerca
        snapshots = list(cdx_api.snapshots())
        
        execution_time = time.time() - start_time
        
        # Log dell'operazione
        st.session_state.logger.log_api_call(
            api_type="cdx",
            method="snapshots()",
            url=url,
            success=True,
            response_time=execution_time,
            result_data={"snapshots_found": len(snapshots)}
        )
        
        # Mostra risultati
        if snapshots:
            st.success(f"✅ Trovati {len(snapshots)} snapshot! ({execution_time:.2f}s)")
            
            # Statistiche rapide
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Snapshot Totali", len(snapshots))
            
            with col2:
                years = set(s.timestamp[:4] for s in snapshots)
                st.metric("Anni Coperti", len(years))
            
            with col3:
                status_codes = set(s.statuscode for s in snapshots)
                st.metric("Codici Stato", len(status_codes))
            
            with col4:
                mime_types = set(s.mimetype for s in snapshots)
                st.metric("Tipi MIME", len(mime_types))
            
            # Visualizzazioni
            show_cdx_visualizations(snapshots)
            
            # Tabella dettagliata
            st.subheader("📋 Dettagli Snapshot")
            
            # Converti in DataFrame per la visualizzazione
            df_data = []
            for snapshot in snapshots[:50]:  # Mostra solo i primi 50
                df_data.append({
                    'Timestamp': snapshot.timestamp,
                    'URL': snapshot.original,
                    'Stato': snapshot.statuscode,
                    'MIME Type': snapshot.mimetype,
                    'Archivio': snapshot.archive_url
                })
            
            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)
            
            # Aggiungi alla cronologia
            st.session_state.test_history.append({
                'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'API': 'CDX',
                'Metodo': 'snapshots()',
                'URL': url,
                'Stato': 'Successo',
                'Tempo (s)': round(execution_time, 2),
                'Risultati': len(snapshots)
            })
        
        else:
            st.warning("⚠️ Nessun snapshot trovato per i criteri specificati.")
    
    except Exception as e:
        execution_time = time.time() - start_time
        
        # Log dell'errore
        st.session_state.logger.log_api_call(
            api_type="cdx",
            method="snapshots()",
            url=url,
            success=False,
            response_time=execution_time,
            error=e
        )
        
        st.error(f"❌ Errore durante la ricerca: {str(e)}")
        
        # Aggiungi alla cronologia
        st.session_state.test_history.append({
            'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'API': 'CDX',
            'Metodo': 'snapshots()',
            'URL': url,
            'Stato': 'Errore',
            'Tempo (s)': round(execution_time, 2)
        })

def show_cdx_visualizations(snapshots):
    """Mostra visualizzazioni per i dati CDX."""
    
    # Timeline degli snapshot
    st.subheader("📈 Timeline Snapshot")
    
    # Prepara dati per il grafico timeline
    timeline_data = {}
    for snapshot in snapshots:
        year_month = snapshot.timestamp[:6]  # YYYYMM
        timeline_data[year_month] = timeline_data.get(year_month, 0) + 1
    
    if timeline_data:
        df_timeline = pd.DataFrame([
            {'Periodo': k, 'Snapshot': v} for k, v in sorted(timeline_data.items())
        ])
        
        fig = px.line(df_timeline, x='Periodo', y='Snapshot', 
                     title="Distribuzione Snapshot nel Tempo")
        st.plotly_chart(fig, use_container_width=True)
    
    # Grafici di distribuzione
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Codici di Stato")
        status_counts = {}
        for snapshot in snapshots:
            status_counts[snapshot.statuscode] = status_counts.get(snapshot.statuscode, 0) + 1
        
        if status_counts:
            df_status = pd.DataFrame([
                {'Codice': k, 'Occorrenze': v} for k, v in status_counts.items()
            ])
            fig = px.pie(df_status, values='Occorrenze', names='Codice')
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📄 Tipi MIME")
        mime_counts = {}
        for snapshot in snapshots:
            mime_counts[snapshot.mimetype] = mime_counts.get(snapshot.mimetype, 0) + 1
        
        if mime_counts:
            # Mostra solo i top 10
            top_mimes = sorted(mime_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            df_mime = pd.DataFrame(top_mimes, columns=['Tipo MIME', 'Occorrenze'])
            fig = px.bar(df_mime, x='Tipo MIME', y='Occorrenze')
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)

def show_analytics():
    """Mostra analytics avanzate e report."""
    
    st.header("📈 Analytics e Report")
    
    # Metriche dettagliate
    metrics = st.session_state.logger.get_metrics_summary()
    
    if metrics.get('total_api_calls', 0) > 0:
        
        # Sezione performance
        st.subheader("⚡ Performance")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Durata Sessione",
                metrics.get('session_duration', 'N/A')
            )
        
        with col2:
            st.metric(
                "Chiamate/Minuto",
                f"{metrics.get('total_api_calls', 0) / max(1, int(metrics.get('session_duration', '0:01').split(':')[1])):.1f}"
            )
        
        with col3:
            st.metric(
                "Efficienza",
                f"{metrics.get('success_rate', 0)}%"
            )
        
        # Grafici avanzati
        st.subheader("📊 Analisi Dettagliata")
        
        # Grafico delle performance nel tempo
        if st.session_state.test_history:
            df_history = pd.DataFrame(st.session_state.test_history)
            
            # Converti timestamp
            df_history['Timestamp'] = pd.to_datetime(df_history['Timestamp'])
            
            # Converti tempo in float per plotly
            df_history['Tempo (s)'] = pd.to_numeric(df_history['Tempo (s)'], errors='coerce')
            
            # Grafico timeline
            fig = px.scatter(df_history, x='Timestamp', y='Tempo (s)', 
                           color='API', size='Tempo (s)',
                           title="Performance delle API nel Tempo")
            st.plotly_chart(fig, use_container_width=True)
            
            # Distribuzione per API
            api_counts = df_history['API'].value_counts()
            fig = px.bar(x=api_counts.index, y=api_counts.values,
                        title="Utilizzo delle API")
            st.plotly_chart(fig, use_container_width=True)
        
        # Report esportabile
        st.subheader("📄 Report Esportabile")
        
        if st.button("📥 Genera Report JSON"):
            report_data = {
                'generated_at': datetime.now().isoformat(),
                'metrics': metrics,
                'test_history': st.session_state.test_history
            }
            
            st.download_button(
                label="💾 Scarica Report",
                data=json.dumps(report_data, indent=2),
                file_name=f"wayback_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    else:
        st.info("📊 Nessun dato disponibile. Esegui alcuni test per vedere le analytics!")

def show_settings():
    """Mostra le impostazioni dell'applicazione."""
    
    st.header("⚙️ Configurazioni")
    
    # Configurazioni del logger
    st.subheader("📊 Configurazioni Logging")
    
    col1, col2 = st.columns(2)
    
    with col1:
        log_level = st.selectbox(
            "Livello di Log:",
            ["DEBUG", "INFO", "WARNING", "ERROR"],
            index=1
        )
        
        enable_rate_limiting = st.checkbox(
            "Abilita Rate Limiting",
            value=True,
            help="Applica automaticamente ritardi tra le richieste API"
        )
    
    with col2:
        requests_per_minute = st.number_input(
            "Richieste per Minuto:",
            min_value=1,
            max_value=60,
            value=15,
            help="Numero massimo di richieste API per minuto"
        )
        
        delay_seconds = st.number_input(
            "Ritardo tra Richieste (s):",
            min_value=0.1,
            max_value=10.0,
            value=4.0,
            step=0.1,
            help="Ritardo fisso tra le richieste API"
        )
    
    # Pulsante per applicare le configurazioni
    if st.button("💾 Applica Configurazioni"):
        # Ricrea il logger con le nuove impostazioni
        st.session_state.logger = get_rate_limited_logger(
            log_level=log_level,
            requests_per_minute=requests_per_minute,
            delay_seconds=delay_seconds
        )
        st.success("✅ Configurazioni applicate!")
    
    st.markdown("---")
    
    # Gestione dei log
    st.subheader("🗂️ Gestione Log")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📋 Mostra Metriche"):
            metrics = st.session_state.logger.get_metrics_summary()
            st.json(metrics)
    
    with col2:
        if st.button("🧹 Pulisci Log Vecchi"):
            try:
                from wayback_logger import clear_old_logs
                clear_old_logs(days_to_keep=7)
                st.success("✅ Log vecchi rimossi!")
            except Exception as e:
                st.error(f"❌ Errore nella pulizia: {e}")
    
    with col3:
        if st.button("🔄 Reset Sessione"):
            st.session_state.api_results = []
            st.session_state.test_history = []
            st.success("✅ Sessione resettata!")
    
    # Informazioni di sistema
    st.subheader("ℹ️ Informazioni Sistema")
    
    import sys
    import platform
    
    system_info = {
        "Python Version": sys.version,
        "Platform": platform.platform(),
        "Waybackpy Path": "waybackpy-master/",
        "Log Directory": "logs/",
        "Session Start": st.session_state.logger.metrics.get('session_start', 'N/A')
    }
    
    for key, value in system_info.items():
        st.text(f"{key}: {value}")

def show_pdf_scanner_page():
    """Pagina per scansionare PDF negli archivi."""
    
    st.header("📄 PDF Scanner")
    st.markdown("Cerca e analizza file PDF negli archivi della Wayback Machine.")
    
    with st.container():
        st.markdown('<div class="api-section">', unsafe_allow_html=True)
        
        # Input per la ricerca PDF
        col1, col2 = st.columns([2, 1])
        
        with col1:
            search_url = st.text_input(
                "🌐 URL o dominio da scansionare:",
                value="https://example.com",
                help="Inserisci l'URL del sito da scansionare per PDF"
            )
        
        with col2:
            max_results = st.number_input(
                "📊 Massimo risultati:",
                min_value=10,
                max_value=1000,
                value=100,
                help="Numero massimo di PDF da trovare"
            )
        
        # Filtri temporali
        col1, col2 = st.columns(2)
        
        with col1:
            from_date = st.date_input(
                "📅 Data inizio:",
                value=datetime.now().date() - timedelta(days=365*2)
            )
        
        with col2:
            to_date = st.date_input(
                "📅 Data fine:",
                value=datetime.now().date()
            )
        
        # Pulsante per avviare la scansione
        if st.button("🔍 Scansiona PDF", type="primary"):
            if search_url:
                with st.spinner("Scansionando archivi per file PDF..."):
                    scan_pdfs(search_url, from_date, to_date, max_results)
            else:
                st.error("Per favore inserisci un URL valido.")
        
        st.markdown('</div>', unsafe_allow_html=True)

def scan_pdfs(url: str, from_date, to_date, max_results: int):
    """Scansiona gli archivi per trovare file PDF."""
    
    try:
        # Applica rate limiting
        st.session_state.logger.apply_rate_limit()
        
        start_time = time.time()
        
        # Inizializza CDX API con filtri per PDF
        cdx_api = WaybackMachineCDXServerAPI(
            url=url,
            start_timestamp=from_date.strftime("%Y%m%d"),
            end_timestamp=to_date.strftime("%Y%m%d"),
            limit=str(max_results),
            filters=["mimetype:application/pdf"]
        )
        
        # Cerca snapshot PDF
        pdf_snapshots = list(cdx_api.snapshots())
        
        execution_time = time.time() - start_time
        
        # Log dell'operazione
        st.session_state.logger.log_api_call(
            api_type="cdx",
            method="pdf_scan",
            url=url,
            success=True,
            response_time=execution_time,
            result_data={"pdf_count": len(pdf_snapshots)}
        )
        
        if pdf_snapshots:
            st.success(f"✅ Trovati {len(pdf_snapshots)} file PDF! ({execution_time:.2f}s)")
            
            # Statistiche rapide
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("PDF Trovati", len(pdf_snapshots))
            
            with col2:
                years = set(s.timestamp[:4] for s in pdf_snapshots)
                st.metric("Anni Coperti", len(years))
            
            with col3:
                sizes = [int(s.length) for s in pdf_snapshots if s.length.isdigit()]
                avg_size = sum(sizes) / len(sizes) if sizes else 0
                st.metric("Dimensione Media", f"{avg_size/1024:.1f} KB")
            
            with col4:
                total_size = sum(sizes) if sizes else 0
                st.metric("Dimensione Totale", f"{total_size/1024/1024:.1f} MB")
            
            # Tabella dei PDF
            st.subheader("📋 File PDF Trovati")
            
            pdf_data = []
            for pdf in pdf_snapshots:
                pdf_data.append({
                    'Data': pdf.datetime_timestamp.strftime('%Y-%m-%d'),
                    'Nome File': pdf.original.split('/')[-1],
                    'URL Originale': pdf.original,
                    'Dimensione (KB)': f"{int(pdf.length)/1024:.1f}" if pdf.length.isdigit() else "N/A",
                    'URL Archivio': pdf.archive_url
                })
            
            df_pdfs = pd.DataFrame(pdf_data)
            st.dataframe(df_pdfs, use_container_width=True)
            
            # Pulsante per esportare i risultati
            if st.button("📥 Esporta Lista PDF"):
                csv_data = df_pdfs.to_csv(index=False)
                st.download_button(
                    label="💾 Scarica CSV",
                    data=csv_data,
                    file_name=f"pdf_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        else:
            st.warning("⚠️ Nessun file PDF trovato per i criteri specificati.")
            st.info("💡 Prova ad ampliare il periodo temporale o cambiare il dominio.")
    
    except Exception as e:
        execution_time = time.time() - start_time
        
        # Log dell'errore
        st.session_state.logger.log_api_call(
            api_type="cdx",
            method="pdf_scan",
            url=url,
            success=False,
            response_time=execution_time,
            error=e
        )
        
        st.error(f"❌ Errore durante la scansione: {str(e)}")

def show_recent_results(api_type: str):
    """Mostra i risultati recenti per un tipo di API."""
    
    if st.session_state.test_history:
        # Filtra per tipo di API
        recent_results = [
            result for result in st.session_state.test_history[-10:]
            if result.get('API', '').lower() == api_type
        ]
        
        if recent_results:
            st.subheader("📋 Risultati Recenti")
            df_recent = pd.DataFrame(recent_results)
            st.dataframe(df_recent, use_container_width=True)

def show_wizard():
    """Mostra il wizard guidato per testare le API."""
    
    st.header("🧙‍♂️ Wizard Guidato")
    st.markdown("Ti guiderò passo passo nel testare le API di Wayback Machine!")
    
    # Step 1: Inserimento URL
    if st.session_state.wizard_step == 1:
        st.subheader("📝 Step 1: Inserisci l'URL")
        
        url = st.text_input(
            "🌐 Quale URL vuoi esplorare?",
            value=st.session_state.wizard_url,
            placeholder="https://example.com"
        )
        
        if st.button("➡️ Continua", disabled=not url):
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            st.session_state.wizard_url = url
            st.session_state.wizard_step = 2
            st.rerun()
    
    # Step 2: Test Availability
    elif st.session_state.wizard_step == 2:
        st.subheader("🔍 Step 2: Verifica Disponibilità")
        st.markdown(f"Controlliamo se **{st.session_state.wizard_url}** è archiviato nella Wayback Machine.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🔍 Testa Availability API"):
                with st.spinner("Verificando disponibilità..."):
                    test_wizard_availability()
        
        with col2:
            if st.button("⏭️ Salta questo step"):
                st.session_state.wizard_step = 3
                st.rerun()
        
        if st.session_state.availability_result:
            st.success("✅ Archivi trovati! Procediamo al prossimo step.")
            if st.button("➡️ Continua al CDX"):
                st.session_state.wizard_step = 3
                st.rerun()
    
    # Step 3: Esplora con CDX
    elif st.session_state.wizard_step == 3:
        st.subheader("📊 Step 3: Esplora gli Snapshot")
        st.markdown(f"Ora esploriamo tutti gli snapshot di **{st.session_state.wizard_url}**.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📊 Esplora con CDX API"):
                with st.spinner("Recuperando snapshot..."):
                    test_wizard_cdx()
        
        with col2:
            if st.button("⏭️ Vai al salvataggio"):
                st.session_state.wizard_step = 4
                st.rerun()
    
    # Step 4: Salvataggio (opzionale)
    elif st.session_state.wizard_step == 4:
        st.subheader("💾 Step 4: Salva nella Wayback Machine")
        st.markdown(f"Vuoi salvare **{st.session_state.wizard_url}** nella Wayback Machine?")
        
        st.warning("⚠️ Questo creerà un nuovo archivio. Usa responsabilmente!")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("💾 Salva URL"):
                with st.spinner("Salvando..."):
                    test_wizard_save()
        
        with col2:
            if st.button("🔄 Ricomincia"):
                reset_wizard()
                st.rerun()
        
        with col3:
            if st.button("✅ Termina"):
                st.success("🎉 Wizard completato!")
                st.balloons()
                reset_wizard()

def show_wizard_progress():
    """Mostra il progresso del wizard nella sidebar."""
    
    steps = [
        "📝 Inserisci URL",
        "🔍 Test Availability", 
        "📊 Esplora CDX",
        "💾 Salva (opzionale)"
    ]
    
    st.markdown("### 📊 Progresso")
    
    for i, step in enumerate(steps, 1):
        if i < st.session_state.wizard_step:
            st.markdown(f"✅ {step}")
        elif i == st.session_state.wizard_step:
            st.markdown(f"🔄 **{step}**")
        else:
            st.markdown(f"⏳ {step}")
    
    progress = (st.session_state.wizard_step - 1) / len(steps)
    st.progress(progress)

def test_wizard_availability():
    """Testa l'availability API nel wizard."""
    
    try:
        api = WaybackMachineAvailabilityAPI(st.session_state.wizard_url)
        
        # Testa newest
        newest = api.newest()
        
        st.session_state.availability_result = {
            'newest_url': newest.archive_url,
            'newest_date': newest.timestamp().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        st.success("✅ Archivio più recente trovato!")
        st.info(f"📅 Data: {st.session_state.availability_result['newest_date']}")
        st.info(f"🔗 URL: {st.session_state.availability_result['newest_url']}")
        
    except Exception as e:
        st.error(f"❌ Nessun archivio trovato: {e}")
        st.session_state.availability_result = None

def test_wizard_cdx():
    """Testa la CDX API nel wizard."""
    
    try:
        cdx = WaybackMachineCDXServerAPI(
            url=st.session_state.wizard_url,
            limit="20"
        )
        
        snapshots = list(cdx.snapshots())
        
        if snapshots:
            st.success(f"✅ Trovati {len(snapshots)} snapshot!")
            
            # Mostra alcuni snapshot
            for i, snapshot in enumerate(snapshots[:5], 1):
                st.text(f"{i}. {snapshot.datetime_timestamp.strftime('%Y-%m-%d')} - Status: {snapshot.statuscode}")
        else:
            st.warning("⚠️ Nessuno snapshot trovato")
    
    except Exception as e:
        st.error(f"❌ Errore CDX: {e}")

def test_wizard_save():
    """Testa la Save API nel wizard."""
    
    try:
        save_api = WaybackMachineSaveAPI(st.session_state.wizard_url)
        result = save_api.save()
        
        st.success("✅ URL salvato con successo!")
        st.info(f"🔗 Archivio: {result.archive_url}")
        
    except Exception as e:
        st.error(f"❌ Errore nel salvataggio: {e}")

def reset_wizard():
    """Reset del wizard."""
    
    st.session_state.wizard_step = 1
    st.session_state.wizard_url = ""
    st.session_state.availability_result = None

def show_settings():
    """Mostra le impostazioni dell'applicazione."""
    
    st.header("⚙️ Configurazioni")
    
    # Impostazioni di logging
    st.subheader("📝 Logging")
    
    col1, col2 = st.columns(2)
    
    with col1:
        log_level = st.selectbox(
            "Livello di Log:",
            ["DEBUG", "INFO", "WARNING", "ERROR"],
            index=1
        )
    
    with col2:
        auto_save = st.checkbox(
            "Salvataggio automatico log",
            value=True
        )
    
    # Impostazioni UI
    st.subheader("🎨 Interfaccia")
    
    col1, col2 = st.columns(2)
    
    with col1:
        theme = st.selectbox(
            "Tema:",
            ["Chiaro", "Scuro", "Auto"]
        )
    
    with col2:
        refresh_rate = st.slider(
            "Frequenza aggiornamento (s):",
            min_value=1,
            max_value=60,
            value=5
        )
    
    # Azioni di manutenzione
    st.subheader("🧹 Manutenzione")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🗑️ Cancella Cronologia"):
            st.session_state.test_history = []
            st.success("Cronologia cancellata!")
    
    with col2:
        if st.button("🔄 Reset Metriche"):
            st.session_state.logger = get_rate_limited_logger(requests_per_minute=15, delay_seconds=4)
            st.success("Metriche resettate!")
    
    with col3:
        if st.button("💾 Esporta Configurazione"):
            config = {
                'log_level': log_level,
                'auto_save': auto_save,
                'theme': theme,
                'refresh_rate': refresh_rate
            }
            
            st.download_button(
                label="📥 Scarica Config",
                data=json.dumps(config, indent=2),
                file_name="wayback_config.json",
                mime="application/json"
            )
    
    # Informazioni sistema
    st.subheader("ℹ️ Informazioni Sistema")
    
    info_data = {
        "Versione Streamlit": st.__version__,
        "Versione Python": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        "Sistema Operativo": os.name,
        "Sessione Attiva": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    for key, value in info_data.items():
        st.text(f"{key}: {value}")

def show_recent_results(api_type: str):
    """Mostra i risultati recenti per un tipo di API specifico."""
    
    if st.session_state.test_history:
        recent_tests = [test for test in st.session_state.test_history 
                       if test['API'].lower() == api_type.lower()]
        
        if recent_tests:
            st.subheader(f"📋 Risultati Recenti - {api_type.title()} API")
            
            # Mostra solo gli ultimi 5
            df_recent = pd.DataFrame(recent_tests[-5:])
            st.dataframe(df_recent, use_container_width=True)

def show_wizard_progress():
    """Mostra il progresso del wizard nella sidebar."""
    steps = [
        "1️⃣ Selezione URL",
        "2️⃣ Test Availability", 
        "3️⃣ Test CDX API",
        "4️⃣ Estrazione Archivi"
    ]
    
    current_step = st.session_state.wizard_step
    
    for i, step in enumerate(steps, 1):
        if i == current_step:
            st.markdown(f"**➡️ {step}**")
        elif i < current_step:
            st.markdown(f"✅ {step}")
        else:
            st.markdown(f"⏳ {step}")

def show_wizard():
    """Mostra il flusso wizard principale."""
    
    if st.session_state.wizard_step == 1:
        show_wizard_step1_url_selection()
    elif st.session_state.wizard_step == 2:
        show_wizard_step2_availability()
    elif st.session_state.wizard_step == 3:
        show_wizard_step3_cdx()
    elif st.session_state.wizard_step == 4:
        show_wizard_step4_archive_extraction()
    else:
        show_wizard_complete()

def show_wizard_step1_url_selection():
    """Step 1: Selezione dell'URL."""
    
    st.header("🧙‍♂️ Wizard - Step 1: Selezione URL")
    st.markdown("Iniziamo selezionando l'URL che vuoi testare con le API di Wayback Machine.")
    
    with st.container():
        st.markdown('<div class="api-section">', unsafe_allow_html=True)
        
        # Input URL
        url = st.text_input(
            "🌐 Inserisci l'URL da testare:",
            value=st.session_state.wizard_url or "https://example.com",
            help="Inserisci l'URL completo (incluso http:// o https://)"
        )
        
        # URL di esempio rapidi
        st.markdown("**🚀 URL di esempio rapidi:**")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📰 CNN.com"):
                url = "https://www.cnn.com"
        with col2:
            if st.button("🐍 Python.org"):
                url = "https://www.python.org"
        with col3:
            if st.button("🌍 Wikipedia"):
                url = "https://www.wikipedia.org"
        
        # Validazione URL
        if url:
            if url.startswith(('http://', 'https://')):
                st.success(f"✅ URL valido: {url}")
                st.session_state.wizard_url = url
                
                # Pulsante per procedere
                if st.button("➡️ Procedi al Test Availability", type="primary"):
                    st.session_state.wizard_step = 2
                    st.rerun()
            else:
                st.error("❌ L'URL deve iniziare con http:// o https://")
        
        st.markdown('</div>', unsafe_allow_html=True)

def show_wizard_step2_availability():
    """Step 2: Test Availability API."""
    
    st.header("🧙‍♂️ Wizard - Step 2: Test Availability API")
    st.markdown(f"Testiamo la disponibilità di archivi per: **{st.session_state.wizard_url}**")
    
    with st.container():
        st.markdown('<div class="api-section">', unsafe_allow_html=True)
        
        # Opzioni di test
        test_type = st.selectbox(
            "Tipo di test Availability:",
            ["Più Recente", "Più Vecchio", "Vicino a Data"]
        )
        
        target_date = None
        if test_type == "Vicino a Data":
            target_date = st.date_input(
                "📅 Data target:",
                value=datetime.now().date() - timedelta(days=365)
            )
        
        # Pulsanti di navigazione
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            if st.button("⬅️ Indietro"):
                st.session_state.wizard_step = 1
                st.rerun()
        
        with col2:
            if st.button("🚀 Esegui Test Availability", type="primary"):
                with st.spinner("Eseguendo test Availability API..."):
                    result = run_wizard_availability_test(st.session_state.wizard_url, test_type, target_date)
                    if result:
                        st.session_state.availability_result = result
                        st.success("✅ Test Availability completato!")
                        time.sleep(1)
        
        with col3:
            # Permetti di procedere sempre, anche senza risultati
            col3_1, col3_2 = st.columns(2)
            with col3_1:
                if st.session_state.availability_result:
                    if st.button("➡️ Procedi a CDX"):
                        st.session_state.wizard_step = 3
                        st.rerun()
            with col3_2:
                if st.button("⏭️ Salta", help="Procedi al CDX senza test Availability"):
                    # Crea un risultato fittizio per permettere di continuare
                    st.session_state.availability_result = {
                        'original_url': st.session_state.wizard_url,
                        'archive_url': None,
                        'timestamp': 'N/A',
                        'status_code': 'Saltato',
                        'response_time': 0,
                        'skipped': True
                    }
                    st.session_state.wizard_step = 3
                    st.rerun()
        
        # Mostra risultati se disponibili
        if st.session_state.availability_result:
            st.markdown("### 📊 Risultati Test Availability")
            result = st.session_state.availability_result
            
            # Determina il tipo di risultato e mostra il messaggio appropriato
            if result.get('skipped'):
                st.info("⏭️ **Test Availability saltato** - Procedendo direttamente al CDX")
            elif result.get('no_archive_found'):
                st.warning("⚠️ **Nessun archivio trovato** - L'URL potrebbe non essere mai stato archiviato")
            elif result.get('error'):
                st.error("❌ **Errore durante il test** - Ma puoi comunque procedere al CDX")
            elif result.get('archive_url'):
                st.success("✅ **Archivio trovato con successo!**")
            else:
                st.info("ℹ️ **Test completato** - Nessun risultato specifico")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("URL Originale", result.get('original_url', 'N/A'))
                st.metric("Timestamp", result.get('timestamp', 'N/A'))
            
            with col2:
                st.metric("Status Code", result.get('status_code', 'N/A'))
                st.metric("Tempo Risposta", f"{result.get('response_time', 0):.2f}s")
            
            if result.get('archive_url'):
                st.markdown(f"**🔗 URL Archivio:** [{result['archive_url']}]({result['archive_url']})")
            
            # Messaggio di incoraggiamento per continuare
            if not result.get('archive_url') and not result.get('skipped'):
                st.info("💡 **Suggerimento:** Anche senza archivi nell'Availability API, il CDX potrebbe avere risultati diversi!")
        
        st.markdown('</div>', unsafe_allow_html=True)

def show_wizard_step3_cdx():
    """Step 3: Test CDX API."""
    
    st.header("🧙‍♂️ Wizard - Step 3: Test CDX API")
    st.markdown(f"Ora esploriamo tutti gli archivi disponibili per: **{st.session_state.wizard_url}**")
    
    with st.container():
        st.markdown('<div class="api-section">', unsafe_allow_html=True)
        
        # Opzioni CDX
        col1, col2 = st.columns(2)
        
        with col1:
            limit = st.number_input("📊 Limite risultati:", min_value=1, max_value=1000, value=10)
            collapse = st.selectbox("🔄 Raggruppa per:", ["timestamp", "original", "urlkey", "digest"])
        
        with col2:
            from_date = st.date_input("📅 Da data:", value=datetime.now().date() - timedelta(days=365))
            to_date = st.date_input("📅 A data:", value=datetime.now().date())
        
        # Pulsanti di navigazione
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            if st.button("⬅️ Indietro"):
                st.session_state.wizard_step = 2
                st.rerun()
        
        with col2:
            if st.button("🚀 Esegui Test CDX", type="primary"):
                with st.spinner("Eseguendo test CDX API..."):
                    run_wizard_cdx_test(st.session_state.wizard_url, limit, collapse, from_date, to_date)
        
        with col3:
            if st.button("➡️ Estrai Archivi"):
                st.session_state.wizard_step = 4
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)

def show_wizard_step4_archive_extraction():
    """Step 4: Selezione e Visualizzazione Archivi."""
    
    st.header("🧙‍♂️ Wizard - Step 4: Selezione Archivi")
    st.markdown(f"Seleziona un archivio dai risultati CDX per visualizzare le informazioni dettagliate dell'URL: **{st.session_state.wizard_url}**")
    
    with st.container():
        st.markdown('<div class="api-section">', unsafe_allow_html=True)
        
        # Verifica se ci sono risultati CDX disponibili
        if not hasattr(st.session_state, 'cdx_results') or not st.session_state.cdx_results.get('snapshots'):
            st.warning("⚠️ Nessun risultato CDX disponibile. Torna al Step 3 per eseguire il test CDX.")
            
            col1, col2 = st.columns([1, 1])
            with col1:
                if st.button("⬅️ Torna al CDX"):
                    st.session_state.wizard_step = 3
                    st.rerun()
            with col2:
                if st.button("🏁 Completa Wizard"):
                    st.session_state.wizard_step = 5
                    st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)
            return
        
        # Mostra riepilogo risultati CDX
        cdx_results = st.session_state.cdx_results
        snapshots = cdx_results['snapshots']
        
        st.markdown("### 📊 Riepilogo Risultati CDX")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Snapshot Trovati", len(snapshots))
        with col2:
            st.metric("URL Originale", cdx_results['url'])
        with col3:
            st.metric("Tempo Esecuzione", f"{cdx_results['execution_time']:.2f}s")
        
        # Selezione archivio
        st.markdown("### 🎯 Seleziona un Archivio")
        
        if snapshots:
            # Crea opzioni per la selezione
            archive_options = []
            for i, snapshot in enumerate(snapshots):
                # Formatta la data per una migliore leggibilità
                try:
                    formatted_date = datetime.strptime(snapshot.timestamp, '%Y%m%d%H%M%S').strftime('%d/%m/%Y %H:%M:%S')
                except:
                    formatted_date = snapshot.timestamp
                
                option_text = f"#{i+1} - {formatted_date} - Status: {snapshot.statuscode} - {snapshot.mimetype}"
                archive_options.append(option_text)
            
            selected_index = st.selectbox(
                "Seleziona un archivio dalla lista:",
                range(len(archive_options)),
                format_func=lambda x: archive_options[x],
                help="Scegli l'archivio di cui vuoi visualizzare le informazioni dettagliate"
            )
            
            if selected_index is not None:
                selected_snapshot = snapshots[selected_index]
                
                # Visualizza informazioni dettagliate dell'archivio selezionato
                st.markdown("### 📋 Informazioni Dettagliate Archivio")
                
                # Memorizza la selezione in session_state
                st.session_state.selected_archive = {
                    'snapshot': selected_snapshot,
                    'index': selected_index,
                    'url': cdx_results['url']
                }
                
                # Mostra le informazioni in un layout organizzato
                show_archive_details(selected_snapshot, cdx_results['url'])
        
        # Pulsanti di navigazione
        st.markdown("### 🚀 Navigazione")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if st.button("⬅️ Indietro", key="wizard_step4_back"):
                st.session_state.wizard_step = 3
                st.rerun()
        
        with col2:
            if st.button("🔄 Aggiorna Selezione", key="wizard_step4_refresh"):
                if 'selected_archive' in st.session_state:
                    del st.session_state.selected_archive
                st.rerun()
        
        with col3:
            if st.button("🏁 Completa Wizard", key="wizard_step4_complete"):
                st.session_state.wizard_step = 5
                st.rerun()
        
        # Sezione PDF Processing (se disponibile)
        if hasattr(st.session_state, 'selected_archive') and st.session_state.selected_archive:
            st.markdown("---")
            st.markdown("### 📄 Elaborazione PDF")
            
            # Opzione per specificare una directory per la scansione PDF
            pdf_directory = st.text_input(
                "Directory per scansione PDF (opzionale):",
                placeholder="/percorso/alla/directory/con/pdf",
                help="Specifica una directory per cercare e elaborare file PDF correlati all'archivio selezionato"
            )
            
            if pdf_directory and st.button("🔍 Scansiona PDF", key="scan_pdfs_wizard"):
                if os.path.exists(pdf_directory):
                    show_pdf_scanner_interface(pdf_directory)
                else:
                    st.error("❌ Directory non trovata. Verifica il percorso inserito.")
            
            # Mostra risultati PDF precedenti se disponibili
            if hasattr(st.session_state, 'pdf_extraction_results') and st.session_state.pdf_extraction_results:
                st.markdown("#### 📊 Risultati PDF Precedenti")
                show_pdf_extraction_results(st.session_state.pdf_extraction_results)
        
        st.markdown('</div>', unsafe_allow_html=True)

def show_archive_details(snapshot, url):
    """Mostra le informazioni dettagliate di un archivio selezionato."""
    
    # Informazioni principali
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🕰️ Informazioni Temporali")
        try:
            formatted_date = datetime.strptime(snapshot.timestamp, '%Y%m%d%H%M%S').strftime('%d/%m/%Y %H:%M:%S')
            st.info(f"**Data Snapshot:** {formatted_date}")
        except:
            st.info(f"**Timestamp:** {snapshot.timestamp}")
        
        st.info(f"**URL Originale:** {snapshot.original}")
        
    with col2:
        st.markdown("#### 📊 Informazioni Tecniche")
        st.info(f"**Status Code:** {snapshot.statuscode}")
        st.info(f"**MIME Type:** {snapshot.mimetype}")
        if hasattr(snapshot, 'length') and snapshot.length:
            st.info(f"**Dimensione:** {snapshot.length} bytes")
    
    # URL dell'archivio
    st.markdown("#### 🔗 URL Archivio")
    archive_url = f"https://web.archive.org/web/{snapshot.timestamp}/{snapshot.original}"
    st.code(archive_url, language="text")
    
    # Pulsante per aprire l'archivio
    col1, col2 = st.columns(2)
    with col1:
        st.link_button(
            "🌐 Apri Archivio nel Browser",
            archive_url,
            help="Apre l'archivio direttamente su web.archive.org"
        )
    
    with col2:
        # Copia URL negli appunti (usando JavaScript)
        if st.button("📋 Copia URL", key="copy_archive_url"):
            st.write("URL copiato negli appunti!")
            st.code(archive_url)
    
    # Informazioni aggiuntive se disponibili
    st.markdown("#### ℹ️ Dettagli Aggiuntivi")
    
    # Mostra tutti gli attributi disponibili del snapshot
    details_data = []
    for attr in dir(snapshot):
        if not attr.startswith('_') and hasattr(snapshot, attr):
            value = getattr(snapshot, attr)
            if not callable(value) and value is not None:
                details_data.append({"Attributo": attr, "Valore": str(value)})
    
    if details_data:
        details_df = pd.DataFrame(details_data)
        st.dataframe(details_df, use_container_width=True, hide_index=True)
    
    # Sezione per il download (se implementato in futuro)
    st.markdown("#### 💾 Opzioni di Download")
    st.info("💡 **Nota:** La funzionalità di download diretto sarà implementata in una versione futura. Per ora, utilizza il link sopra per accedere all'archivio.")

def extract_archive(archive_path: str, destination_path: str, overwrite: bool = False, 
                   create_subfolder: bool = True, preserve_structure: bool = True, 
                   show_progress: bool = True) -> bool:
    """Estrae un archivio nella cartella di destinazione specificata."""
    
    try:
        import zipfile
        import tarfile
        import shutil
        from pathlib import Path
        
        # Determina il tipo di archivio dall'estensione
        archive_path_obj = Path(archive_path)
        file_extension = archive_path_obj.suffix.lower()
        
        # Crea la cartella di destinazione se non esiste
        dest_path = Path(destination_path)
        if create_subfolder:
            # Crea una sottocartella con il nome dell'archivio (senza estensione)
            subfolder_name = archive_path_obj.stem
            dest_path = dest_path / subfolder_name
        
        dest_path.mkdir(parents=True, exist_ok=True)
        
        # Controlla se la cartella di destinazione è vuota o se sovrascrivere
        if not overwrite and any(dest_path.iterdir()):
            st.warning("⚠️ La cartella di destinazione non è vuota. Abilita 'Sovrascrivi file esistenti' per continuare.")
            return False
        
        extracted_count = 0
        total_files = 0
        
        # Gestione archivi ZIP
        if file_extension in ['.zip']:
            with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                total_files = len(zip_ref.infolist())
                
                if show_progress:
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                
                for i, member in enumerate(zip_ref.infolist()):
                    if show_progress:
                        progress = (i + 1) / total_files
                        progress_bar.progress(progress)
                        status_text.text(f"Estraendo: {member.filename} ({i + 1}/{total_files})")
                    
                    try:
                        zip_ref.extract(member, dest_path)
                        extracted_count += 1
                    except Exception as e:
                        st.warning(f"⚠️ Errore nell'estrazione di {member.filename}: {str(e)}")
                
                if show_progress:
                    progress_bar.empty()
                    status_text.empty()
        
        # Gestione archivi TAR (inclusi .tar.gz, .tar.bz2, .tar.xz)
        elif file_extension in ['.tar', '.gz', '.bz2', '.xz'] or archive_path_obj.name.endswith(('.tar.gz', '.tar.bz2', '.tar.xz')):
            # Determina la modalità di apertura
            if archive_path_obj.name.endswith('.tar.gz') or file_extension == '.gz':
                mode = 'r:gz'
            elif archive_path_obj.name.endswith('.tar.bz2') or file_extension == '.bz2':
                mode = 'r:bz2'
            elif archive_path_obj.name.endswith('.tar.xz') or file_extension == '.xz':
                mode = 'r:xz'
            else:
                mode = 'r'
            
            with tarfile.open(str(archive_path_obj), mode) as tar_ref:
                members = tar_ref.getmembers()
                total_files = len(members)
                
                if show_progress:
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                
                for i, member in enumerate(members):
                    if show_progress:
                        progress = (i + 1) / total_files
                        progress_bar.progress(progress)
                        status_text.text(f"Estraendo: {member.name} ({i + 1}/{total_files})")
                    
                    try:
                        tar_ref.extract(member, dest_path)
                        extracted_count += 1
                    except Exception as e:
                        st.warning(f"⚠️ Errore nell'estrazione di {member.name}: {str(e)}")
                
                if show_progress:
                    progress_bar.empty()
                    status_text.empty()
        
        # Gestione archivi RAR e 7Z (richiede librerie esterne)
        elif file_extension in ['.rar', '.7z']:
            st.error(f"❌ Formato {file_extension} non supportato direttamente. Installa 'patoolib' o 'py7zr' per il supporto completo.")
            return False
        
        else:
            st.error(f"❌ Formato di archivio non supportato: {file_extension}")
            return False
        
        # Mostra riepilogo
        st.info(f"📊 Estrazione completata: {extracted_count}/{total_files} file estratti in {dest_path}")
        
        # Mostra contenuto estratto
        if show_progress and extracted_count > 0:
            with st.expander("📁 Contenuto estratto", expanded=False):
                try:
                    files_list = []
                    for root, dirs, files in os.walk(dest_path):
                        for file in files:
                            rel_path = os.path.relpath(os.path.join(root, file), dest_path)
                            files_list.append(rel_path)
                    
                    if files_list:
                        st.text("\n".join(files_list[:20]))  # Mostra solo i primi 20 file
                        if len(files_list) > 20:
                            st.text(f"... e altri {len(files_list) - 20} file")
                except Exception as e:
                    st.text(f"Errore nel listare i file: {str(e)}")
        
        return extracted_count > 0
        
    except Exception as e:
        st.error(f"❌ Errore durante l'estrazione: {str(e)}")
        return False

# ===== FUNZIONI PDF =====

def scan_directory_for_pdfs(directory_path: str) -> List[Dict[str, Any]]:
    """Scansiona una directory per trovare tutti i file PDF."""
    import os
    from pathlib import Path
    
    pdf_files: List[Dict[str, Any]] = []
    
    try:
        directory = Path(directory_path)
        if not directory.exists():
            return pdf_files
        
        # Scansiona ricorsivamente la directory
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.lower().endswith('.pdf'):
                    file_path = Path(root) / file
                    try:
                        stat = file_path.stat()
                        pdf_info = {
                            'name': file,
                            'path': str(file_path),
                            'relative_path': str(file_path.relative_to(directory)),
                            'size': stat.st_size,
                            'modified': datetime.fromtimestamp(stat.st_mtime),
                            'created': datetime.fromtimestamp(stat.st_ctime)
                        }
                        pdf_files.append(pdf_info)
                    except Exception as e:
                        st.warning(f"⚠️ Errore nell'accesso al file {file}: {str(e)}")
        
        return sorted(pdf_files, key=lambda x: x['name'])
        
    except Exception as e:
        st.error(f"❌ Errore nella scansione della directory: {str(e)}")
        return []

def extract_pdf_info(pdf_path: str) -> Dict[str, Any]:
    """Estrae informazioni dettagliate da un file PDF."""
    import os
    from pathlib import Path
    
    pdf_info = {
        'path': pdf_path,
        'name': Path(pdf_path).name,
        'size': 0,
        'pages': 0,
        'text_content': '',
        'metadata': {},
        'error': None,
        'extraction_method': 'none'
    }
    
    try:
        # Informazioni base del file
        if os.path.exists(pdf_path):
            pdf_info['size'] = os.path.getsize(pdf_path)
        else:
            pdf_info['error'] = 'File non trovato'
            return pdf_info
        
        # Prova prima con PyPDF2
        try:
            import PyPDF2
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                pdf_info['pages'] = len(pdf_reader.pages)
                pdf_info['extraction_method'] = 'PyPDF2'
                
                # Estrai metadati
                if pdf_reader.metadata:
                    pdf_info['metadata'] = {
                        'title': pdf_reader.metadata.get('/Title', ''),
                        'author': pdf_reader.metadata.get('/Author', ''),
                        'subject': pdf_reader.metadata.get('/Subject', ''),
                        'creator': pdf_reader.metadata.get('/Creator', ''),
                        'producer': pdf_reader.metadata.get('/Producer', ''),
                        'creation_date': pdf_reader.metadata.get('/CreationDate', ''),
                        'modification_date': pdf_reader.metadata.get('/ModDate', '')
                    }
                
                # Estrai testo (prime 5 pagine per performance)
                text_parts = []
                max_pages = min(5, len(pdf_reader.pages))
                for i in range(max_pages):
                    try:
                        page_text = pdf_reader.pages[i].extract_text()
                        if page_text.strip():
                            text_parts.append(page_text)
                    except Exception:
                        continue
                
                pdf_info['text_content'] = '\n'.join(text_parts)[:2000]  # Limita a 2000 caratteri
                
        except ImportError:
            # Se PyPDF2 non è disponibile, prova con pdfplumber
            try:
                import pdfplumber
                with pdfplumber.open(pdf_path) as pdf:
                    pdf_info['pages'] = len(pdf.pages)
                    pdf_info['extraction_method'] = 'pdfplumber'
                    
                    # Estrai testo (prime 3 pagine per performance)
                    text_parts = []
                    max_pages = min(3, len(pdf.pages))
                    for i in range(max_pages):
                        try:
                            page_text = pdf.pages[i].extract_text()
                            if page_text and page_text.strip():
                                text_parts.append(page_text)
                        except Exception:
                            continue
                    
                    pdf_info['text_content'] = '\n'.join(text_parts)[:2000]  # Limita a 2000 caratteri
                    
            except ImportError:
                pdf_info['error'] = 'Nessuna libreria PDF disponibile (PyPDF2 o pdfplumber)'
                pdf_info['extraction_method'] = 'none'
        
    except Exception as e:
        pdf_info['error'] = str(e)
    
    return pdf_info

def show_pdf_scanner_page():
    """Mostra la pagina principale del PDF Scanner con input per la directory."""
    st.header("📄 PDF Scanner")
    st.markdown("Scansiona directory per trovare ed elaborare file PDF.")
    
    # Input per la directory
    st.markdown("### 📁 Selezione Directory")
    
    # Opzioni per la directory
    col1, col2 = st.columns([3, 1])
    
    with col1:
        directory_path = st.text_input(
            "Percorso directory da scansionare:",
            placeholder="/percorso/alla/directory/con/pdf",
            help="Inserisci il percorso completo della directory contenente i file PDF"
        )
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)  # Spazio per allineare
        use_current_dir = st.button("📂 Usa Directory Corrente")
    
    # Se l'utente clicca "Usa Directory Corrente"
    if use_current_dir:
        directory_path = os.getcwd()
        st.success(f"✅ Directory impostata: {directory_path}")
    
    # Esempi di directory comuni
    st.markdown("**💡 Esempi di percorsi comuni:**")
    example_paths = [
        "~/Downloads",
        "~/Documents",
        "/Users/[username]/Desktop",
        "./pdf_files"
    ]
    
    cols = st.columns(len(example_paths))
    for i, path in enumerate(example_paths):
        with cols[i]:
            if st.button(f"📁 {path}", key=f"example_path_{i}"):
                # Espandi il percorso se necessario
                expanded_path = os.path.expanduser(path)
                if os.path.exists(expanded_path):
                    directory_path = expanded_path
                    st.success(f"✅ Directory impostata: {directory_path}")
                    st.rerun()
                else:
                    st.warning(f"⚠️ Directory {expanded_path} non trovata")
    
    st.markdown("---")
    
    # Se è stata specificata una directory, mostra l'interfaccia di scansione
    if directory_path:
        if os.path.exists(directory_path):
            show_pdf_scanner_interface(directory_path)
        else:
            st.error(f"❌ Directory non trovata: {directory_path}")
            st.info("💡 Verifica che il percorso sia corretto e che la directory esista.")
    else:
        # Mostra informazioni di aiuto
        st.markdown("### ❓ Come utilizzare il PDF Scanner")
        
        st.markdown("""
        **Il PDF Scanner ti permette di:**
        
        1. 🔍 **Scansionare** una directory per trovare tutti i file PDF
        2. 📊 **Visualizzare** statistiche sui PDF trovati
        3. 📋 **Estrarre** informazioni dettagliate dai PDF selezionati:
           - Metadati (titolo, autore, soggetto, ecc.)
           - Contenuto testuale (prime pagine)
           - Informazioni tecniche (numero pagine, dimensione)
        4. 💾 **Esportare** i risultati in formato JSON o CSV
        
        **Per iniziare:**
        - Inserisci il percorso di una directory contenente file PDF
        - Oppure usa uno dei pulsanti per selezionare directory comuni
        - Oppure clicca "Usa Directory Corrente" per scansionare la directory di lavoro
        """)
        
        # Mostra requisiti e limitazioni
        with st.expander("🔧 Requisiti e Limitazioni"):
            st.markdown("""
            **Librerie utilizzate:**
            - `PyPDF2`: Per l'estrazione di base di metadati e testo
            - `pdfplumber`: Come fallback per PDF complessi
            - `python-magic`: Per la verifica del tipo di file
            
            **Limitazioni:**
            - L'estrazione del testo è limitata alle prime 5 pagine (PyPDF2) o 3 pagine (pdfplumber)
            - Il contenuto testuale è troncato a 2000 caratteri per performance
            - I PDF protetti da password potrebbero non essere elaborabili
            - I PDF con solo immagini potrebbero non restituire testo
            
            **Formati supportati:**
            - File con estensione `.pdf`
            - Scansione ricorsiva di sottodirectory
            """)

def show_pdf_scanner_interface(directory_path: str):
    """Mostra l'interfaccia per la scansione e l'elaborazione dei PDF."""
    st.markdown("### 📄 Scanner PDF")
    
    if not directory_path or not os.path.exists(directory_path):
        st.warning("⚠️ Directory non valida o non esistente")
        return
    
    # Scansiona i PDF
    with st.spinner("🔍 Scansionando la directory per file PDF..."):
        pdf_files = scan_directory_for_pdfs(directory_path)
    
    if not pdf_files:
        st.info("ℹ️ Nessun file PDF trovato nella directory specificata")
        return
    
    # Mostra statistiche
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("PDF Trovati", len(pdf_files))
    with col2:
        total_size = sum(pdf['size'] for pdf in pdf_files)
        st.metric("Dimensione Totale", f"{total_size / (1024*1024):.1f} MB")
    with col3:
        avg_size = total_size / len(pdf_files) if pdf_files else 0
        st.metric("Dimensione Media", f"{avg_size / (1024*1024):.1f} MB")
    
    # Lista dei PDF trovati
    st.markdown("#### 📋 File PDF Trovati")
    
    # Crea DataFrame per visualizzazione
    df_data = []
    for pdf in pdf_files:
        df_data.append({
            'Nome': pdf['name'],
            'Percorso Relativo': pdf['relative_path'],
            'Dimensione (MB)': f"{pdf['size'] / (1024*1024):.2f}",
            'Modificato': pdf['modified'].strftime('%d/%m/%Y %H:%M')
        })
    
    df = pd.DataFrame(df_data)
    st.dataframe(df, use_container_width=True)
    
    # Selezione per elaborazione dettagliata
    st.markdown("#### 🔍 Elaborazione Dettagliata")
    
    selected_indices = st.multiselect(
        "Seleziona i PDF da elaborare:",
        range(len(pdf_files)),
        format_func=lambda x: pdf_files[x]['name'],
        help="Seleziona uno o più PDF per estrarre informazioni dettagliate"
    )
    
    if selected_indices and st.button("📊 Elabora PDF Selezionati"):
        # Memorizza i risultati in session_state
        if 'pdf_extraction_results' not in st.session_state:
            st.session_state.pdf_extraction_results = []
        
        progress_bar = st.progress(0)
        results = []
        
        for i, idx in enumerate(selected_indices):
            pdf_file = pdf_files[idx]
            progress_bar.progress((i + 1) / len(selected_indices))
            
            with st.spinner(f"Elaborando {pdf_file['name']}..."):
                pdf_info = extract_pdf_info(pdf_file['path'])
                results.append(pdf_info)
        
        progress_bar.empty()
        st.session_state.pdf_extraction_results = results
        
        # Mostra risultati
        show_pdf_extraction_results(results)

def show_pdf_extraction_results(results: List[Dict[str, Any]]):
    """Mostra i risultati dell'estrazione PDF."""
    st.markdown("### 📊 Risultati Estrazione PDF")
    
    for i, result in enumerate(results):
        with st.expander(f"📄 {result['name']}", expanded=i == 0):
            
            # Informazioni base
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Pagine", result.get('pages', 'N/A'))
            with col2:
                st.metric("Dimensione", f"{result.get('size', 0) / (1024*1024):.2f} MB")
            with col3:
                st.metric("Metodo", result.get('extraction_method', 'N/A'))
            
            # Errori
            if result.get('error'):
                st.error(f"❌ Errore: {result['error']}")
                continue
            
            # Metadati
            if result.get('metadata'):
                st.markdown("**📋 Metadati:**")
                metadata = result['metadata']
                for key, value in metadata.items():
                    if value:
                        st.text(f"{key.title()}: {value}")
            
            # Contenuto testuale
            if result.get('text_content'):
                st.markdown("**📝 Anteprima Contenuto:**")
                st.text_area(
                    "Testo estratto (prime righe):",
                    result['text_content'][:1000] + ("..." if len(result['text_content']) > 1000 else ""),
                    height=150,
                    key=f"pdf_content_{i}"
                )
            else:
                st.info("ℹ️ Nessun testo estratto o PDF protetto")
    
    # Opzioni di esportazione
    if results:
        st.markdown("### 💾 Esportazione Risultati")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📄 Esporta come JSON"):
                json_data = json.dumps(results, indent=2, default=str)
                st.download_button(
                    label="⬇️ Scarica JSON",
                    data=json_data,
                    file_name=f"pdf_extraction_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
        
        with col2:
            if st.button("📊 Esporta come CSV"):
                # Crea DataFrame per CSV
                csv_data = []
                for result in results:
                    csv_row = {
                        'Nome': result['name'],
                        'Percorso': result['path'],
                        'Pagine': result.get('pages', 0),
                        'Dimensione_MB': result.get('size', 0) / (1024*1024),
                        'Metodo_Estrazione': result.get('extraction_method', ''),
                        'Errore': result.get('error', ''),
                        'Titolo': result.get('metadata', {}).get('title', ''),
                        'Autore': result.get('metadata', {}).get('author', ''),
                        'Soggetto': result.get('metadata', {}).get('subject', ''),
                        'Lunghezza_Testo': len(result.get('text_content', ''))
                    }
                    csv_data.append(csv_row)
                
                df_csv = pd.DataFrame(csv_data)
                csv_string = df_csv.to_csv(index=False)
                
                st.download_button(
                    label="⬇️ Scarica CSV",
                    data=csv_string,
                    file_name=f"pdf_extraction_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )

def show_wizard_complete():
    """Mostra la schermata di completamento del wizard."""
    
    st.header("🎉 Wizard Completato!")
    st.markdown("Hai completato con successo il flusso completo del wizard Wayback Machine.")
    
    # Riepilogo
    st.markdown("### 📋 Riepilogo Operazioni")
    st.markdown(f"**URL testato:** {st.session_state.wizard_url}")
    
    if st.session_state.availability_result:
        st.markdown("✅ **Test Availability:** Completato")
    
    st.markdown("✅ **Test CDX API:** Completato")
    st.markdown("✅ **Estrazione Archivi:** Disponibile")
    
    # Pulsanti finali
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Ricomincia Wizard"):
            st.session_state.wizard_step = 1
            st.session_state.wizard_url = ""
            st.session_state.availability_result = None
            st.rerun()
    
    with col2:
        if st.button("📊 Vai a Analytics"):
            st.session_state.wizard_mode = False
            st.rerun()
    
    with col3:
        if st.button("🏠 Vai a Dashboard"):
            st.session_state.wizard_mode = False
            st.rerun()

def run_wizard_availability_test(url: str, test_type: str, target_date: Optional[datetime] = None) -> Optional[Dict[str, Any]]:
    """Esegue il test Availability per il wizard."""
    
    try:
        # Applica rate limiting prima della chiamata API
        st.session_state.logger.apply_rate_limit()
        
        start_time = time.time()
        
        availability_api = WaybackMachineAvailabilityAPI(url)
        
        result = None
        method_used = ""
        
        if test_type == "Più Recente":
            result = availability_api.newest()
            method_used = "newest()"
        elif test_type == "Più Vecchio":
            result = availability_api.oldest()
            method_used = "oldest()"
        elif test_type == "Vicino a Data" and target_date:
            result = availability_api.near(year=target_date.year, month=target_date.month, day=target_date.day)
            method_used = f"near({target_date})"
        
        execution_time = time.time() - start_time
        
        # Log dell'operazione
        st.session_state.logger.log_api_call(
            api_type="availability",
            method=method_used,
            url=url,
            success=True,
            response_time=execution_time
        )
        
        if result and hasattr(result, 'archive_url'):
            return {
                'original_url': url,
                'archive_url': result.archive_url,
                'timestamp': result.timestamp().strftime('%Y-%m-%d %H:%M:%S'),
                'status_code': getattr(result, 'status_code', 'N/A'),
                'response_time': execution_time
            }
        
    except Exception as e:
        execution_time = time.time() - start_time
        # Gestione specifica per ArchiveNotInAvailabilityAPIResponse
        if "archived_snapshots" in str(e) and "{}" in str(e):
            st.warning("⚠️ Nessun archivio trovato per questo URL nella Wayback Machine.")
            st.info("💡 **Suggerimento:** Questo URL potrebbe non essere mai stato archiviato. Prova a salvarlo usando l'API Save.")
            # Log come successo ma senza risultati
            st.session_state.logger.log_api_call(
                api_type="availability",
                method=method_used,
                url=url,
                success=True,
                response_time=execution_time
            )
            # Restituisce un risultato "vuoto" per permettere di continuare
            return {
                'original_url': url,
                'archive_url': None,
                'timestamp': 'N/A',
                'status_code': 'N/A',
                'response_time': execution_time,
                'no_archive_found': True
            }
        else:
            st.error(f"❌ Errore durante il test Availability: {str(e)}")
            st.session_state.logger.log_api_call(
                api_type="availability",
                method=method_used,
                url=url,
                success=False,
                error=e
            )
            # Anche in caso di errore, permetti di continuare
            return {
                'original_url': url,
                'archive_url': None,
                'timestamp': 'N/A',
                'status_code': 'Errore',
                'response_time': execution_time,
                'error': True
            }
    
    # Se arriviamo qui senza risultati, restituiamo comunque un oggetto
    return {
        'original_url': url,
        'archive_url': None,
        'timestamp': 'N/A',
        'status_code': 'N/A',
        'response_time': 0,
        'no_result': True
    }

def run_wizard_cdx_test(url: str, limit: int, collapse: str, from_date: datetime, to_date: datetime):
    """Esegue il test CDX per il wizard."""
    
    try:
        # Applica rate limiting prima della chiamata API
        st.session_state.logger.apply_rate_limit()
        
        start_time = time.time()
        
        cdx_api = WaybackMachineCDXServerAPI(url)
        
        # Configura i parametri (waybackpy gestisce internamente questi parametri)
        # Note: limit viene passato al metodo snapshots()
        
        # Esegui la query
        snapshots = list(cdx_api.snapshots())[:limit]
        execution_time = time.time() - start_time
        
        # Memorizza i risultati in session_state per la selezione archivi
        st.session_state.cdx_results = {
            'snapshots': snapshots,
            'url': url,
            'execution_time': execution_time,
            'total_found': len(snapshots)
        }
        
        # Log dell'operazione
        st.session_state.logger.log_api_call(
            api_type="cdx",
            method="snapshots()",
            url=url,
            success=True,
            response_time=execution_time
        )
        
        # Mostra risultati
        st.success(f"✅ Trovati {len(snapshots)} snapshot! ({execution_time:.2f}s)")
        
        if snapshots:
            # Crea DataFrame per visualizzazione
            data = []
            for i, snapshot in enumerate(snapshots[:limit]):
                data.append({
                    'ID': i,
                    'Timestamp': snapshot.timestamp,
                    'URL Originale': snapshot.original,
                    'Status Code': snapshot.statuscode,
                    'MIME Type': snapshot.mimetype,
                    'Digest': snapshot.digest[:16] + '...' if len(snapshot.digest) > 16 else snapshot.digest
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
            
            # Grafico timeline
            if len(snapshots) > 1:
                st.subheader("📈 Timeline degli Snapshot")
                
                # Prepara dati per il grafico
                timestamps = [datetime.strptime(s.timestamp, '%Y%m%d%H%M%S') for s in snapshots]
                status_codes = [s.statuscode for s in snapshots]
                
                fig = px.scatter(
                    x=timestamps,
                    y=status_codes,
                    title="Timeline degli Snapshot",
                    labels={'x': 'Data', 'y': 'Status Code'}
                )
                
                st.plotly_chart(fig, use_container_width=True)
        
    except Exception as e:
        st.error(f"❌ Errore durante il test CDX: {str(e)}")
        st.session_state.logger.log_api_call(
            api_type="cdx",
            method="snapshots()",
            url=url,
            success=False,
            error=e
        )
        # Memorizza anche gli errori
        st.session_state.cdx_results = {
            'snapshots': [],
            'url': url,
            'execution_time': 0,
            'total_found': 0,
            'error': str(e)
        }

# Footer dell'applicazione
def show_footer():
    """Mostra il footer dell'applicazione."""
    
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666; padding: 20px;'>
            <p>🕰️ <strong>Wayback Machine API Tester</strong> - Sviluppato per esplorare gli archivi web</p>
            <p>📚 Basato sulla libreria <a href='https://github.com/akamhy/waybackpy' target='_blank'>waybackpy</a></p>
            <p>🌐 <a href='https://web.archive.org' target='_blank'>Internet Archive Wayback Machine</a></p>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
    show_footer()