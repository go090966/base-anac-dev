#!/usr/bin/env python3
"""
Wayback Machine API - Applicazione Flask Fullstack
Frontend web con backend API parametrico unificato
"""

from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import sys
from datetime import datetime, timedelta
import json
import time
from typing import Dict, List, Any, Optional
import logging

# Aggiungi il percorso per waybackpy
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from waybackpy.availability_api import WaybackMachineAvailabilityAPI
    from waybackpy.save_api import WaybackMachineSaveAPI
    from waybackpy.cdx_api import WaybackMachineCDXServerAPI
    from waybackpy.exceptions import WaybackError
except ImportError as e:
    print(f"Errore nell'importazione di waybackpy: {e}")
    print("Installare con: pip install waybackpy")
    sys.exit(1)

from backend.api_handler import WaybackAPIHandler
from backend.parameter_validator import ParameterValidator
from backend.response_formatter import ResponseFormatter

app = Flask(__name__)
app.config['SECRET_KEY'] = 'wayback-machine-api-key-2024'

# Configurazione logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Inizializza i componenti backend
api_handler = WaybackAPIHandler()
validator = ParameterValidator()
formatter = ResponseFormatter()

@app.route('/')
def index():
    """Pagina principale dell'applicazione."""
    return render_template('index.html')

@app.route('/api')
def api_docs():
    """Documentazione API."""
    return render_template('api_docs.html')

@app.route('/examples')
def examples():
    """Pagina con esempi di utilizzo."""
    return render_template('examples.html')

# ==================== API ENDPOINTS ====================

@app.route('/api/wayback', methods=['POST'])
def wayback_api():
    """
    Endpoint API parametrico unificato per tutte le operazioni Wayback Machine.
    
    Parametri JSON:
    {
        "operation": "availability|save|cdx|pdf_scan",
        "url": "https://example.com",
        "parameters": {
            // Parametri specifici per ogni operazione
        }
    }
    """
    try:
        # Validazione input
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'error': 'Nessun dato JSON fornito',
                'code': 'INVALID_INPUT'
            }), 400
        
        # Validazione parametri
        validation_result = validator.validate_request(data)
        if not validation_result['valid']:
            return jsonify({
                'success': False,
                'error': validation_result['error'],
                'code': 'VALIDATION_ERROR'
            }), 400
        
        # Estrazione parametri
        operation = data.get('operation')
        url = data.get('url')
        parameters = data.get('parameters', {})
        
        logger.info(f"Richiesta API: {operation} per {url}")
        
        # Routing dell'operazione
        if operation == 'availability':
            result = api_handler.handle_availability(url, parameters)
        elif operation == 'save':
            result = api_handler.handle_save(url, parameters)
        elif operation == 'cdx':
            result = api_handler.handle_cdx(url, parameters)
        elif operation == 'pdf_scan':
            result = api_handler.handle_pdf_scan(url, parameters)
        else:
            return jsonify({
                'success': False,
                'error': f'Operazione non supportata: {operation}',
                'code': 'UNSUPPORTED_OPERATION'
            }), 400
        
        # Formattazione risposta
        formatted_response = formatter.format_response(operation, result)
        
        return jsonify(formatted_response)
    
    except Exception as e:
        logger.error(f"Errore nell'API: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'code': 'INTERNAL_ERROR'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint per verificare lo stato dell'API."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0',
        'supported_operations': ['availability', 'save', 'cdx', 'pdf_scan'],
        'rate_limit': api_handler.rate_limiter.get_stats()
    })

@app.route('/api/parameters/<operation>', methods=['GET'])
def get_operation_parameters(operation):
    """Restituisce i parametri disponibili per un'operazione specifica."""
    parameters = validator.get_operation_parameters(operation)
    if parameters:
        return jsonify({
            'operation': operation,
            'parameters': parameters
        })
    else:
        return jsonify({
            'error': f'Operazione non supportata: {operation}'
        }), 404

# ==================== STATIC FILES ====================

@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve file statici."""
    return send_from_directory('static', filename)

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    """Handler per errori 404."""
    return render_template('error.html', 
                         error_code=404, 
                         error_message="Pagina non trovata"), 404

@app.errorhandler(500)
def internal_error(error):
    """Handler per errori 500."""
    return render_template('error.html', 
                         error_code=500, 
                         error_message="Errore interno del server"), 500

if __name__ == '__main__':
    # Crea le cartelle necessarie
    os.makedirs('logs', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    
    # Configurazioni per l'ambiente
    debug_mode = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5050))
    
    logger.info("🚀 Avvio Wayback Machine API Server")
    logger.info(f"📍 URL: http://{host}:{port}")
    app.run(debug=debug_mode, host=host, port=port)