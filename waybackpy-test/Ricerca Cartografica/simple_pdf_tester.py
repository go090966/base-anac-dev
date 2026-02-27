#!/usr/bin/env python3
"""
Applicazione semplificata per testare richieste CDX API e download PDF
Autore: Assistant
Data: 2025-01-04
"""

import streamlit as st
import requests
import json
from datetime import datetime, timedelta
import tempfile
import os
from pathlib import Path
import time

# Configurazione pagina
st.set_page_config(
    page_title="PDF Tester - Wayback Machine",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Test Semplice CDX API e Download PDF")
st.markdown("---")

# Sezione input
st.header("🔧 Configurazione Test")

col1, col2 = st.columns(2)

with col1:
    # Input URL
    url = st.text_input(
        "URL da testare:",
        value="https://www.sec.gov/*",
        help="Inserisci l'URL del sito da cercare. Usa /* alla fine per cercare in tutte le sottopagine (es: https://example.com/*)"
    )
    
    st.info("💡 **Suggerimento**: Per trovare PDF, usa il wildcard `/*` alla fine dell'URL per cercare in tutte le sottopagine del sito. I PDF sono raramente nella homepage principale.")
    
    # Pulsanti URL rapidi
    st.write("**URL di esempio (con wildcard per PDF):**")
    if st.button("🏛️ governo.it/*"):
        st.session_state.test_url = "https://www.governo.it/*"
        st.rerun()
    if st.button("🎓 mit.edu/*"):
        st.session_state.test_url = "https://www.mit.edu/*"
        st.rerun()
    if st.button("📊 sec.gov/* (molti PDF)"):
        st.session_state.test_url = "https://www.sec.gov/*"
        st.rerun()
    if st.button("🏛️ whitehouse.gov/*"):
        st.session_state.test_url = "https://www.whitehouse.gov/*"
        st.rerun()
    
    if 'test_url' in st.session_state:
        url = st.session_state.test_url

with col2:
    # Filtri temporali
    st.subheader("📅 Filtri Temporali")
    
    # Date di default (ultimo anno)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    
    from_date = st.date_input(
        "Data inizio:",
        value=start_date.date(),
        max_value=end_date.date()
    )
    
    to_date = st.date_input(
        "Data fine:",
        value=end_date.date(),
        max_value=end_date.date()
    )
    
    # Limite risultati
    limit = st.slider("Limite risultati:", min_value=5, max_value=100, value=20)

# Sezione test
st.markdown("---")
st.header("🚀 Esecuzione Test")

if st.button("🔍 Cerca PDF nella Wayback Machine", type="primary"):
    if not url:
        st.error("⚠️ Inserisci un URL valido")
    else:
        # Costruzione URL CDX API
        from_str = from_date.strftime("%Y%m%d")
        to_str = to_date.strftime("%Y%m%d")
        
        # Prima richiesta: cerca PDF
        cdx_url_pdf = f"https://web.archive.org/cdx/search/cdx?url={url}&from={from_str}&to={to_str}&output=json&limit={limit}&filter=mimetype:application/pdf"
        
        st.subheader("📋 URL Richiesta CDX (PDF)")
        st.code(cdx_url_pdf, language="text")
        
        # Progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            status_text.text("🔄 Invio richiesta CDX per PDF...")
            progress_bar.progress(25)
            
            response_pdf = requests.get(cdx_url_pdf, timeout=30)
            progress_bar.progress(50)
            
            if response_pdf.status_code == 200:
                status_text.text("✅ Risposta ricevuta, elaborazione dati...")
                progress_bar.progress(75)
                
                # Debug: mostra risposta grezza
                st.subheader("🔍 Debug - Risposta CDX Grezza")
                with st.expander("Visualizza risposta completa"):
                    st.text(f"Status Code: {response_pdf.status_code}")
                    st.text(f"Content-Type: {response_pdf.headers.get('content-type', 'N/A')}")
                    st.text(f"Lunghezza risposta: {len(response_pdf.text)} caratteri")
                    st.code(response_pdf.text[:1000] + ("..." if len(response_pdf.text) > 1000 else ""), language="text")
                
                # Parsing risultati CDX (formato JSON array)
                try:
                    cdx_data = json.loads(response_pdf.text)
                    pdf_results = []
                    
                    st.subheader("🔍 Debug - Parsing CDX JSON")
                    with st.expander("Visualizza parsing dettagliato"):
                        st.text(f"Tipo dati ricevuti: {type(cdx_data)}")
                        st.text(f"Numero elementi: {len(cdx_data) if isinstance(cdx_data, list) else 'N/A'}")
                        if isinstance(cdx_data, list) and len(cdx_data) > 0:
                            st.text(f"Primo elemento (header): {cdx_data[0]}")
                            if len(cdx_data) > 1:
                                st.text(f"Secondo elemento (primo record): {cdx_data[1]}")
                    
                    if isinstance(cdx_data, list) and len(cdx_data) > 1:
                        # Il primo elemento è l'header, saltiamolo
                        headers = cdx_data[0]
                        st.text(f"Headers CDX: {headers}")
                        
                        for i, record in enumerate(cdx_data[1:]):
                            if len(record) >= 7:
                                # CDX format: [urlkey, timestamp, original, mimetype, statuscode, digest, length]
                                pdf_results.append({
                                    'urlkey': record[0],
                                    'timestamp': record[1],
                                    'original_url': record[2],
                                    'mimetype': record[3],
                                    'status_code': record[4],
                                    'digest': record[5],
                                    'length': record[6] if len(record) > 6 else 'N/A'
                                })
                                
                                # Debug per i primi 3 record
                                if i < 3:
                                    with st.expander(f"Debug record {i+1}"):
                                        st.json({
                                            'urlkey': record[0],
                                            'timestamp': record[1],
                                            'original_url': record[2],
                                            'mimetype': record[3],
                                            'status_code': record[4],
                                            'digest': record[5],
                                            'length': record[6] if len(record) > 6 else 'N/A'
                                        })
                    else:
                        st.warning("⚠️ Nessun dato CDX valido ricevuto")
                        
                except json.JSONDecodeError as e:
                    st.error(f"❌ Errore parsing JSON: {str(e)}")
                    pdf_results = []
                
                progress_bar.progress(100)
                status_text.text(f"✅ Completato! Trovati {len(pdf_results)} PDF")
                
                if pdf_results:
                    st.success(f"🎉 Trovati {len(pdf_results)} file PDF!")
                    
                    # Mostra risultati in tabella
                    st.subheader("📊 Risultati PDF Trovati")
                    
                    for i, pdf in enumerate(pdf_results[:10]):  # Mostra primi 10
                        with st.expander(f"📄 PDF {i+1} - {pdf['timestamp']}"):
                            col_a, col_b = st.columns(2)
                            
                            with col_a:
                                st.write(f"**Timestamp:** {pdf['timestamp']}")
                                st.write(f"**URL Originale:** {pdf['original_url']}")
                                st.write(f"**Tipo MIME:** {pdf['mimetype']}")
                            
                            with col_b:
                                st.write(f"**Status Code:** {pdf['status_code']}")
                                st.write(f"**Digest:** {pdf['digest'][:20]}...")
                                st.write(f"**Dimensione:** {pdf['length']}")
                            
                            # URL Wayback Machine per visualizzazione
                            wayback_url = f"https://web.archive.org/web/{pdf['timestamp']}/{pdf['original_url']}"
                            st.markdown(f"🔗 [Visualizza su Wayback Machine]({wayback_url})")
                            
                            # URL diretto al file WARC per download
                            warc_url = f"https://web.archive.org/web/{pdf['timestamp']}id_/{pdf['original_url']}"
                            st.code(f"WARC URL: {warc_url}", language="text")
                            
                            # Pulsante download
                            if st.button(f"⬇️ Scarica PDF {i+1}", key=f"download_{i}"):
                                try:
                                    st.info("🔄 Download in corso dal WARC...")
                                    # Prova prima con URL WARC diretto
                                    pdf_response = requests.get(warc_url, timeout=30, headers={
                                        'User-Agent': 'Mozilla/5.0 (compatible; PDF-Tester/1.0)'
                                    })
                                    
                                    # Se fallisce, prova con URL normale
                                    if pdf_response.status_code != 200:
                                        st.info("🔄 Tentativo con URL standard...")
                                        pdf_response = requests.get(wayback_url, timeout=30, headers={
                                            'User-Agent': 'Mozilla/5.0 (compatible; PDF-Tester/1.0)'
                                        })
                                    
                                    if pdf_response.status_code == 200:
                                        # Salva file temporaneo
                                        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                                            tmp_file.write(pdf_response.content)
                                            tmp_path = tmp_file.name
                                        
                                        # Offri download
                                        with open(tmp_path, 'rb') as file:
                                            st.download_button(
                                                label=f"💾 Salva PDF {i+1}",
                                                data=file.read(),
                                                file_name=f"wayback_pdf_{pdf['timestamp']}.pdf",
                                                mime="application/pdf"
                                            )
                                        
                                        # Pulisci file temporaneo
                                        os.unlink(tmp_path)
                                        st.success("✅ PDF pronto per il download!")
                                    else:
                                        st.error(f"❌ Errore download: {pdf_response.status_code}")
                                except Exception as e:
                                    st.error(f"❌ Errore durante il download: {str(e)}")
                
                else:
                    st.warning("⚠️ Nessun PDF trovato. Provo con ricerca generale...")
                    
                    # Fallback: cerca tutti i file
                    cdx_url_all = f"https://web.archive.org/cdx/search/cdx?url={url}&from={from_str}&to={to_str}&output=json&limit={limit}"
                    
                    st.subheader("📋 URL Richiesta CDX (Tutti i file)")
                    st.code(cdx_url_all, language="text")
                    
                    try:
                        response_all = requests.get(cdx_url_all, timeout=30)
                        
                        if response_all.status_code == 200:
                            try:
                                cdx_all_data = json.loads(response_all.text)
                                all_results = []
                                
                                if isinstance(cdx_all_data, list) and len(cdx_all_data) > 1:
                                    # Salta l'header (primo elemento)
                                    for record in cdx_all_data[1:]:
                                        if len(record) >= 7:
                                            all_results.append({
                                                'urlkey': record[0],
                                                'timestamp': record[1],
                                                'original_url': record[2],
                                                'mimetype': record[3],
                                                'status_code': record[4]
                                            })
                            except json.JSONDecodeError:
                                st.error("❌ Errore parsing JSON nella ricerca generale")
                                all_results = []
                            
                            if all_results:
                                st.info(f"📋 Trovati {len(all_results)} snapshot totali")
                                
                                # Raggruppa per tipo MIME
                                mime_types = {}
                                for result in all_results:
                                    mime = result['mimetype']
                                    if mime not in mime_types:
                                        mime_types[mime] = 0
                                    mime_types[mime] += 1
                                
                                st.subheader("📊 Tipi di File Trovati")
                                for mime, count in sorted(mime_types.items(), key=lambda x: x[1], reverse=True):
                                    st.write(f"• **{mime}**: {count} file")
                            else:
                                st.error("❌ Nessun snapshot trovato per questo URL")
                        else:
                            st.error(f"❌ Errore richiesta fallback: {response_all.status_code}")
                    
                    except Exception as e:
                        st.error(f"❌ Errore durante la richiesta fallback: {str(e)}")
            
            else:
                st.error(f"❌ Errore richiesta CDX: {response_pdf.status_code}")
                st.write(f"Risposta: {response_pdf.text[:500]}...")
        
        except requests.exceptions.RequestException as e:
            st.error(f"❌ Errore di connessione: {str(e)}")
            st.info("💡 Suggerimenti:")
            st.write("• Verifica la connessione internet")
            st.write("• Riprova tra qualche minuto")
            st.write("• La Wayback Machine potrebbe essere temporaneamente non disponibile")
        
        except Exception as e:
            st.error(f"❌ Errore generico: {str(e)}")

# Sezione informazioni
st.markdown("---")
st.header("ℹ️ Informazioni")

with st.expander("📖 Come funziona"):
    st.markdown("""
    **Questa applicazione:**
    1. 🔍 Invia richieste dirette alla CDX API della Wayback Machine
    2. 📄 Cerca specificamente file PDF archiviati
    3. 📊 Se non trova PDF, mostra tutti i tipi di file disponibili
    4. ⬇️ Permette il download diretto dei PDF trovati
    
    **URL CDX API Format:**
    ```
    https://web.archive.org/cdx/search/cdx?
    url=[URL]&
    from=[YYYYMMDD]&
    to=[YYYYMMDD]&
    output=json&
    limit=[N]&
    filter=mimetype:application/pdf
    ```
    """)

with st.expander("🛠️ Risoluzione Problemi"):
    st.markdown("""
    **Se non ottieni risultati:**
    • ✅ Verifica che l'URL sia corretto e accessibile
    • 🔍 **USA WILDCARD**: Aggiungi `/*` alla fine dell'URL (es: `https://example.com/*`)
    • 📅 Prova con un range di date più ampio (es: ultimi 2-3 anni)
    • 🎯 I PDF sono raramente nella homepage, cerca nelle sottopagine
    • 🔄 Alcuni siti potrebbero non avere PDF archiviati
    • 🌐 La Wayback Machine potrebbe essere temporaneamente non disponibile
    
    **Esempi di URL che funzionano:**
    • `https://www.sec.gov/*` - Molti documenti PDF governativi
    • `https://www.whitehouse.gov/*` - Comunicati e documenti ufficiali
    • `https://university.edu/*` - Documenti accademici e ricerca
    
    **Errori comuni:**
    • `Connection refused`: Problema di rete temporaneo
    • `Timeout`: Richiesta troppo lenta, riprova
    • `404`: URL non trovato negli archivi
    """)

# Footer
st.markdown("---")
st.markdown("🕰️ **Wayback Machine PDF Tester** - Versione Semplificata")