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

from wayback_logger import WaybackAPILogger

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

# Inizializzazione del logger
if 'logger' not in st.session_state:
    st.session_state.logger = WaybackAPILogger()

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
        error_message = str(e)
        
        # Gestione specifica per errori di connessione
        if "Connection refused" in error_message or "Max retries exceeded" in error_message:
            st.warning("⚠️ **Problema di connessione con web.archive.org**")
            st.info("""
            **Possibili cause:**
            - Il servizio Wayback Machine è temporaneamente non disponibile
            - Problemi di rete o firewall
            - Sovraccarico del server
            
            **Suggerimenti:**
            - Riprova tra qualche minuto
            - Verifica la tua connessione internet
            - Prova con un URL diverso per testare se il problema persiste
            """)
        elif "timeout" in error_message.lower():
            st.warning("⏱️ **Timeout della richiesta**")
            st.info("La richiesta ha impiegato troppo tempo. Il salvataggio potrebbe richiedere più tempo del solito.")
        elif "TooManyRequestsError" in error_message or "rate limit" in error_message.lower():
            st.warning("🚦 **Rate limit raggiunto**")
            st.info("Hai effettuato troppe richieste in poco tempo. Attendi qualche minuto prima di riprovare.")
        else:
            st.error(f"❌ Errore durante il salvataggio: {error_message}")
        
        # Log dell'errore
        st.session_state.logger.log_api_call(
            api_type="save",
            method="save()",
            url=url,
            success=False,
            response_time=execution_time,
            error=e
        )
        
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
        error_message = str(e)
        
        # Gestione specifica per errori di connessione
        if "Connection refused" in error_message or "Max retries exceeded" in error_message:
            st.warning("⚠️ **Problema di connessione con web.archive.org**")
            st.info("""
            **Possibili cause:**
            - Il servizio Wayback Machine è temporaneamente non disponibile
            - Problemi di rete o firewall
            - Sovraccarico del server
            
            **Suggerimenti:**
            - Riprova tra qualche minuto
            - Verifica la tua connessione internet
            - Prova con un URL diverso per testare se il problema persiste
            """)
        elif "timeout" in error_message.lower():
            st.warning("⏱️ **Timeout della richiesta**")
            st.info("La richiesta ha impiegato troppo tempo. Prova a ridurre il numero di risultati o l'intervallo di date.")
        else:
            st.error(f"❌ Errore durante la ricerca: {error_message}")
        
        # Log dell'errore
        st.session_state.logger.log_api_call(
            api_type="cdx",
            method="snapshots()",
            url=url,
            success=False,
            response_time=execution_time,
            error=e
        )
        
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
            st.session_state.logger = WaybackAPILogger()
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
        "2️⃣ Test CDX API"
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
        show_wizard_step2_cdx()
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
            # Pulisci l'URL rimuovendo spazi, backticks e altri caratteri indesiderati
            clean_url = url.strip().replace('`', '').replace(' ', '')
            
            if clean_url.startswith(('http://', 'https://')):
                st.success(f"✅ URL valido: {clean_url}")
                st.session_state.wizard_url = clean_url
                
                # Pulsante per procedere
                if st.button("➡️ Procedi al Test CDX", type="primary"):
                    st.session_state.wizard_step = 2
                    st.rerun()
            else:
                st.error("❌ L'URL deve iniziare con http:// o https://")
        
        st.markdown('</div>', unsafe_allow_html=True)



def show_wizard_step2_cdx():
    """Step 2: Test CDX API."""
    
    st.header("🧙‍♂️ Wizard - Step 2: Test CDX API")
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
                st.session_state.wizard_step = 1
                st.rerun()
        
        with col2:
            if st.button("🚀 Esegui Test CDX", type="primary"):
                with st.spinner("Eseguendo test CDX API..."):
                    run_wizard_cdx_test(st.session_state.wizard_url, limit, collapse, from_date, to_date)
        
        with col3:
            if st.button("🏁 Completa Wizard"):
                st.session_state.wizard_step = 3
                st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)

def show_wizard_complete():
    """Mostra la schermata di completamento del wizard."""
    
    st.header("🎉 Wizard Completato!")
    st.markdown("Hai completato con successo il flusso di test delle API di Wayback Machine.")
    
    # Riepilogo
    st.markdown("### 📋 Riepilogo Test")
    st.markdown(f"**URL testato:** {st.session_state.wizard_url}")
    
    st.markdown("✅ **Test CDX API:** Completato")
    
    # Pulsanti finali
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Ricomincia Wizard"):
            st.session_state.wizard_step = 1
            st.session_state.wizard_url = ""

            st.rerun()
    
    with col2:
        if st.button("📊 Vai a Analytics"):
            st.session_state.wizard_mode = False
            st.rerun()
    
    with col3:
        if st.button("🏠 Vai a Dashboard"):
            st.session_state.wizard_mode = False
            st.rerun()



def run_wizard_cdx_test(url: str, limit: int, collapse: str, from_date: datetime, to_date: datetime):
    """Esegue il test CDX per il wizard."""
    
    try:
        # Pulisci l'URL rimuovendo spazi, backticks e altri caratteri indesiderati
        clean_url = url.strip().replace('`', '').replace(' ', '')
        
        start_time = time.time()
        
        # Inizializza l'API con i parametri corretti
        cdx_api = WaybackMachineCDXServerAPI(
            url=clean_url,
            start_timestamp=from_date.strftime('%Y%m%d'),
            end_timestamp=to_date.strftime('%Y%m%d'),
            limit=str(limit),
            collapses=[collapse] if collapse != "None" else None
        )
        
        # Esegui la query
        snapshots = list(cdx_api.snapshots())
        execution_time = time.time() - start_time
        
        # Log dell'operazione
        st.session_state.logger.log_api_call(
            api_type="cdx",
            method="snapshots()",
            url=clean_url,
            success=True,
            response_time=execution_time
        )
        
        # Mostra risultati
        st.success(f"✅ Trovati {len(snapshots)} snapshot! ({execution_time:.2f}s)")
        
        if snapshots:
            # Crea DataFrame per visualizzazione
            data = []
            for snapshot in snapshots[:limit]:
                data.append({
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
        error_message = str(e)
        
        # Gestione specifica per errori di connessione
        if "Connection refused" in error_message or "Max retries exceeded" in error_message:
            st.warning("⚠️ **Problema di connessione con web.archive.org**")
            st.info("""
            **Possibili cause:**
            - Il servizio Wayback Machine è temporaneamente non disponibile
            - Problemi di rete o firewall
            - Sovraccarico del server
            
            **Suggerimenti:**
            - Riprova tra qualche minuto
            - Verifica la tua connessione internet
            - Prova con un URL diverso per testare se il problema persiste
            """)
        elif "timeout" in error_message.lower():
            st.warning("⏱️ **Timeout della richiesta**")
            st.info("La richiesta ha impiegato troppo tempo. Prova a ridurre il numero di risultati o l'intervallo di date.")
        else:
            st.error(f"❌ Errore durante il test CDX: {error_message}")
        
        st.session_state.logger.log_api_call(
            api_type="cdx",
            method="snapshots()",
            url=clean_url if 'clean_url' in locals() else url,
            success=False,
            error=e
        )

if __name__ == "__main__":
    main()