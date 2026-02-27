# 🌐 Configurazione Porta 8505

## 📍 Nuova Configurazione

L'applicazione **Simple PDF Explorer** è stata configurata per utilizzare la **porta 8505** invece della porta standard 8501 per evitare conflitti con altre applicazioni Streamlit.

## 🚀 Come Avviare

### **Metodo 1: Script Automatico**
```bash
cd wizard
./run.sh          # Linux/macOS
run.bat           # Windows
```

### **Metodo 2: Launcher Python**
```bash
cd wizard
python wizard_launcher.py
```

### **Metodo 3: Avvio Diretto (Nuovo)**
```bash
cd wizard
python start_pdf_explorer.py
```

### **Metodo 4: Streamlit Diretto**
```bash
cd wizard
streamlit run simple_pdf_explorer.py --server.port 8505
```

## 🌐 URL dell'Applicazione

### **URL Principale:**
```
http://localhost:8505
```

### **URL di Rete:**
```
http://[tuo-ip]:8505
```

## 🔧 Configurazioni Aggiornate

### **File Modificati:**
- `wizard_launcher.py` - Porta cambiata a 8505
- `.streamlit/config.toml` - Configurazione porta 8505
- `simple_pdf_explorer.py` - Info porta nella sidebar
- `start_pdf_explorer.py` - Nuovo script di avvio diretto

### **Configurazione Streamlit:**
```toml
[server]
port = 8505
address = "localhost"

[browser]
serverPort = 8505
```

## 📱 Accesso da Altri Dispositivi

Per accedere da altri dispositivi nella stessa rete:

1. **Trova il tuo IP:**
   ```bash
   # Linux/macOS
   ifconfig | grep "inet "
   
   # Windows  
   ipconfig
   ```

2. **Usa l'URL:**
   ```
   http://[tuo-ip]:8505
   ```

## 🛠️ Risoluzione Problemi

### **Se la Porta 8505 è Occupata:**
```bash
# Usa una porta alternativa
streamlit run simple_pdf_explorer.py --server.port 8506
```

### **Verifica Porte in Uso:**
```bash
# Linux/macOS
lsof -i :8505

# Windows
netstat -an | findstr :8505
```

### **Firewall:**
Assicurati che la porta 8505 non sia bloccata dal firewall.

## ✅ Vantaggi della Nuova Configurazione

- ✅ **Nessun conflitto** con altre app Streamlit
- ✅ **Porta dedicata** per PDF Explorer
- ✅ **Configurazione persistente** nei file di config
- ✅ **Script di avvio** multipli per flessibilità
- ✅ **Info porta** visibile nella sidebar dell'app

## 🎯 Cosa Vedrai

Quando avvii l'applicazione, nel terminale vedrai:

```bash
🚀 Avviando Simple PDF Explorer...
🌐 L'applicazione sarà disponibile su: http://localhost:8505
⏹️  Premi Ctrl+C per fermare
------------------------------------------------------------

  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8505
  Network URL: http://192.168.1.100:8505
```

E nella sidebar dell'applicazione vedrai:

```
🌐 Accesso Applicazione
URL: http://localhost:8505
Porta: 8505
```

---

**🌐 L'applicazione è ora configurata per funzionare su http://localhost:8505 senza conflitti! 🌐**