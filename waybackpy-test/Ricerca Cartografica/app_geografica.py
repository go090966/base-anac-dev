#!/usr/bin/env python3
"""
Applicazione Ricerca Cartografica - Landing Page Geografica
Ricerca semplificata di documenti PDF dalle amministrazioni pubbliche italiane
tramite Internet Archive con interfaccia geografica interattiva.
"""

import streamlit as st
import requests
import json
from datetime import datetime, timedelta
import folium
from streamlit_folium import st_folium
import pandas as pd

# Configurazione pagina
st.set_page_config(
    page_title="Ricerca Cartografica - Amministrazioni Pubbliche",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizzato
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .admin-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #007bff;
        margin: 0.5rem 0;
    }
    .stats-box {
        background: #e3f2fd;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Dati delle amministrazioni pubbliche italiane
AMMINISTRAZIONI_PUBBLICHE = {
    "Governo e Ministeri": {
        "Presidenza del Consiglio": {
            "url": "https://www.governo.it/*",
            "coords": [41.9028, 12.4964],  # Roma
            "descrizione": "Palazzo Chigi - Sede del Governo italiano",
            "tipo": "governo"
        },
        "Ministero dell'Interno": {
            "url": "https://www.interno.gov.it/*", 
            "coords": [41.9028, 12.4964],
            "descrizione": "Viminale - Sicurezza e ordine pubblico",
            "tipo": "ministero"
        },
        "Ministero della Giustizia": {
            "url": "https://www.giustizia.it/*",
            "coords": [41.9028, 12.4964],
            "descrizione": "Via Arenula - Amministrazione della giustizia",
            "tipo": "ministero"
        },
        "Ministero dell'Economia": {
            "url": "https://www.mef.gov.it/*",
            "coords": [41.9028, 12.4964],
            "descrizione": "Via XX Settembre - Finanze pubbliche",
            "tipo": "ministero"
        }
    },
    "Regioni del Nord": {
        "Regione Lombardia": {
            "url": "https://www.regione.lombardia.it/*",
            "coords": [45.4642, 9.1900],  # Milano
            "descrizione": "Palazzo Lombardia - Capoluogo Milano",
            "tipo": "regione"
        },
        "Regione Piemonte": {
            "url": "https://www.regione.piemonte.it/*",
            "coords": [45.0703, 7.6869],  # Torino
            "descrizione": "Palazzo Lascaris - Capoluogo Torino", 
            "tipo": "regione"
        },
        "Regione Veneto": {
            "url": "https://www.regione.veneto.it/*",
            "coords": [45.4408, 12.3155],  # Venezia
            "descrizione": "Palazzo Balbi - Capoluogo Venezia",
            "tipo": "regione"
        }
    },
    "Regioni del Centro": {
        "Regione Lazio": {
            "url": "https://www.regione.lazio.it/*",
            "coords": [41.9028, 12.4964],  # Roma
            "descrizione": "Palazzo Valentini - Capoluogo Roma",
            "tipo": "regione"
        },
        "Regione Toscana": {
            "url": "https://www.regione.toscana.it/*",
            "coords": [43.7696, 11.2558],  # Firenze
            "descrizione": "Palazzo Strozzi Sacrati - Capoluogo Firenze",
            "tipo": "regione"
        },
        "Regione Marche": {
            "url": "https://www.regione.marche.it/*",
            "coords": [43.6158, 13.5189],  # Ancona
            "descrizione": "Palazzo Raffaello - Capoluogo Ancona",
            "tipo": "regione"
        }
    },
    "Regioni del Sud": {
        "Regione Campania": {
            "url": "https://www.regione.campania.it/*",
            "coords": [40.8518, 14.2681],  # Napoli
            "descrizione": "Centro Direzionale - Capoluogo Napoli",
            "tipo": "regione"
        },
        "Regione Sicilia": {
            "url": "https://www.regione.sicilia.it/*",
            "coords": [38.1157, 13.3615],  # Palermo
            "descrizione": "Palazzo d'Orleans - Capoluogo Palermo",
            "tipo": "regione"
        },
        "Regione Puglia": {
            "url": "https://www.regione.puglia.it/*",
            "coords": [41.1171, 16.8719],  # Bari
            "descrizione": "Palazzo della Regione - Capoluogo Bari",
            "tipo": "regione"
        }
    }
}

def crea_mappa_italia():
    """Crea la mappa interattiva dell'Italia con le amministrazioni"""
    # Centro Italia
    m = folium.Map(
        location=[41.8719, 12.5674], 
        zoom_start=6,
        tiles='OpenStreetMap'
    )
    
    # Colori per tipo di amministrazione
    colori = {
        'governo': 'red',
        'ministero': 'blue', 
        'regione': 'green'
    }
    
    # Aggiungi marker per ogni amministrazione
    for categoria, amministrazioni in AMMINISTRAZIONI_PUBBLICHE.items():
        for nome, info in amministrazioni.items():
            folium.Marker(
                location=info['coords'],
                popup=folium.Popup(
                    f"""
                    <b>{nome}</b><br>
                    {info['descrizione']}<br>
                    <i>Categoria: {categoria}</i><br>
                    <small>{info['url']}</small>
                    """,
                    max_width=300
                ),
                tooltip=nome,
                icon=folium.Icon(
                    color=colori.get(info['tipo'], 'gray'),
                    icon='building',
                    prefix='fa'
                )
            ).add_to(m)
    
    return m

def ricerca_semplificata(url_amministrazione, nome_amministrazione):
    """Ricerca semplificata di PDF per l'amministrazione selezionata"""
    st.subheader(f"🔍 Ricerca documenti: {nome_amministrazione}")
    
    # Parametri semplificati
    col1, col2 = st.columns(2)
    
    with col1:
        # Periodo predefinito (ultimo anno)
        periodo = st.selectbox(
            "Periodo di ricerca:",
            ["Ultimo anno", "Ultimi 2 anni", "Ultimi 5 anni", "Personalizzato"],
            index=0
        )
        
        if periodo == "Personalizzato":
            data_inizio = st.date_input("Data inizio:", datetime.now() - timedelta(days=365))
            data_fine = st.date_input("Data fine:", datetime.now())
        else:
            giorni = {"Ultimo anno": 365, "Ultimi 2 anni": 730, "Ultimi 5 anni": 1825}[periodo]
            data_fine = datetime.now()
            data_inizio = data_fine - timedelta(days=giorni)
    
    with col2:
        # Tipo di documento
        tipo_doc = st.selectbox(
            "Tipo documento:",
            ["PDF", "Tutti i documenti"],
            index=0
        )
        
        limite = st.slider("Numero massimo risultati:", 5, 50, 20)
    
    if st.button("🚀 Avvia Ricerca", type="primary"):
        with st.spinner("🔄 Ricerca in corso..."):
            # Costruisci query CDX
            from_str = data_inizio.strftime("%Y%m%d")
            to_str = data_fine.strftime("%Y%m%d")
            
            # URL CDX API
            cdx_url = f"https://web.archive.org/cdx/search/cdx?url={url_amministrazione}&from={from_str}&to={to_str}&output=json&limit={limite}"
            
            if tipo_doc == "PDF":
                cdx_url += "&filter=mimetype:application/pdf"
            
            try:
                response = requests.get(cdx_url, timeout=30)
                
                if response.status_code == 200:
                    try:
                        data = json.loads(response.text)
                        
                        if isinstance(data, list) and len(data) > 1:
                            # Processa risultati
                            risultati = []
                            for record in data[1:]:  # Salta header
                                if len(record) >= 6:
                                    risultati.append({
                                        'timestamp': record[1],
                                        'url': record[2],
                                        'mimetype': record[3],
                                        'status': record[4],
                                        'size': record[6] if len(record) > 6 else 'N/A'
                                    })
                            
                            if risultati:
                                st.success(f"✅ Trovati {len(risultati)} documenti!")
                                
                                # Mostra risultati
                                for i, doc in enumerate(risultati):
                                    with st.expander(f"📄 Documento {i+1} - {doc['timestamp']}"):
                                        st.write(f"**URL:** {doc['url']}")
                                        st.write(f"**Tipo:** {doc['mimetype']}")
                                        st.write(f"**Dimensione:** {doc['size']}")
                                        
                                        # Link Wayback Machine
                                        wayback_url = f"https://web.archive.org/web/{doc['timestamp']}/{doc['url']}"
                                        st.markdown(f"🔗 [Visualizza documento]({wayback_url})")
                            else:
                                st.warning("⚠️ Nessun documento trovato per i criteri selezionati")
                        else:
                            st.warning("⚠️ Nessun dato ricevuto dall'archivio")
                    
                    except json.JSONDecodeError:
                        st.error("❌ Errore nel parsing dei dati ricevuti")
                else:
                    st.error(f"❌ Errore nella richiesta: {response.status_code}")
            
            except requests.RequestException as e:
                st.error(f"❌ Errore di connessione: {str(e)}")

# INTERFACCIA PRINCIPALE
def main():
    # Header principale
    st.markdown("""
    <div class="main-header">
        <h1>🗺️ Ricerca Cartografica</h1>
        <h3>Amministrazioni Pubbliche Italiane</h3>
        <p>Esplora e ricerca documenti dalle principali amministrazioni pubbliche italiane tramite Internet Archive</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar con informazioni
    with st.sidebar:
        st.header("ℹ️ Informazioni")
        
        st.markdown("""
        **Come funziona:**
        1. 🗺️ Seleziona un'amministrazione dalla mappa
        2. 🔍 Configura i parametri di ricerca
        3. 📄 Visualizza i documenti trovati
        4. 🔗 Accedi ai documenti archiviati
        """)
        
        st.markdown("---")
        
        # Statistiche
        total_admin = sum(len(admin) for admin in AMMINISTRAZIONI_PUBBLICHE.values())
        st.markdown(f"""
        <div class="stats-box">
            <h4>📊 Statistiche</h4>
            <p><strong>{total_admin}</strong> Amministrazioni</p>
            <p><strong>{len(AMMINISTRAZIONI_PUBBLICHE)}</strong> Categorie</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Legenda
        st.subheader("🎨 Legenda Mappa")
        st.markdown("""
        🔴 **Rosso**: Governo centrale  
        🔵 **Blu**: Ministeri  
        🟢 **Verde**: Regioni  
        """)
    
    # Layout principale
    tab1, tab2 = st.tabs(["🗺️ Mappa Interattiva", "📋 Lista Amministrazioni"])
    
    with tab1:
        st.subheader("🗺️ Mappa delle Amministrazioni Pubbliche")
        st.markdown("Clicca sui marker per visualizzare le informazioni e avviare la ricerca")
        
        # Crea e mostra mappa
        mappa = crea_mappa_italia()
        map_data = st_folium(mappa, width=700, height=500)
        
        # Selezione amministrazione dalla mappa
        if map_data['last_object_clicked_popup']:
            st.info("💡 Seleziona un'amministrazione dalla lista sottostante per iniziare la ricerca")
    
    with tab2:
        st.subheader("📋 Amministrazioni Disponibili")
        
        # Mostra amministrazioni per categoria
        for categoria, amministrazioni in AMMINISTRAZIONI_PUBBLICHE.items():
            st.markdown(f"### {categoria}")
            
            for nome, info in amministrazioni.items():
                with st.expander(f"🏛️ {nome}"):
                    col_a, col_b = st.columns([2, 1])
                    
                    with col_a:
                        st.write(f"**Descrizione:** {info['descrizione']}")
                        st.write(f"**URL:** {info['url']}")
                        st.write(f"**Tipo:** {info['tipo'].title()}")
                    
                    with col_b:
                        if st.button(f"🔍 Cerca in {nome}", key=f"search_{nome}"):
                            st.session_state.selected_admin = nome
                            st.session_state.selected_url = info['url']
    
    # Sezione ricerca (se amministrazione selezionata)
    if 'selected_admin' in st.session_state and 'selected_url' in st.session_state:
        st.markdown("---")
        ricerca_semplificata(st.session_state.selected_url, st.session_state.selected_admin)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        🇮🇹 <strong>Ricerca Cartografica</strong> - Esplora l'archivio digitale delle amministrazioni pubbliche italiane<br>
        <small>Powered by Internet Archive Wayback Machine</small>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()