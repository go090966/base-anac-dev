#!/usr/bin/env python3
"""
Parameter Validator - Validazione parametri per le API Wayback Machine
"""

import re
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class ParameterValidator:
    """Validatore per i parametri delle API Wayback Machine."""
    
    def __init__(self):
        self.url_pattern = re.compile(
            r'^https?://'  # http:// o https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
        # Definizione parametri per ogni operazione
        self.operation_parameters = {
            'availability': {
                'required': ['url'],
                'optional': {
                    'method': {
                        'type': 'string',
                        'values': ['oldest', 'newest', 'near'],
                        'default': 'newest',
                        'description': 'Tipo di ricerca archivio'
                    },
                    'date': {
                        'type': 'string',
                        'format': 'YYYY-MM-DD',
                        'description': 'Data target per metodo "near"'
                    },
                    'year': {
                        'type': 'integer',
                        'min': 1996,
                        'max': datetime.now().year,
                        'description': 'Anno per metodo "near"'
                    },
                    'month': {
                        'type': 'integer',
                        'min': 1,
                        'max': 12,
                        'description': 'Mese per metodo "near"'
                    },
                    'day': {
                        'type': 'integer',
                        'min': 1,
                        'max': 31,
                        'description': 'Giorno per metodo "near"'
                    }
                }
            },
            'save': {
                'required': ['url'],
                'optional': {
                    'capture_all': {
                        'type': 'boolean',
                        'default': True,
                        'description': 'Cattura tutti gli elementi (CSS, JS, immagini)'
                    },
                    'capture_outlinks': {
                        'type': 'boolean',
                        'default': False,
                        'description': 'Cattura anche i link esterni'
                    },
                    'max_tries': {
                        'type': 'integer',
                        'min': 1,
                        'max': 10,
                        'default': 3,
                        'description': 'Numero massimo di tentativi'
                    }
                }
            },
            'cdx': {
                'required': ['url'],
                'optional': {
                    'start_date': {
                        'type': 'string',
                        'format': 'YYYY-MM-DD',
                        'description': 'Data inizio ricerca'
                    },
                    'end_date': {
                        'type': 'string',
                        'format': 'YYYY-MM-DD',
                        'description': 'Data fine ricerca'
                    },
                    'limit': {
                        'type': 'integer',
                        'min': 1,
                        'max': 10000,
                        'default': 100,
                        'description': 'Numero massimo di risultati'
                    },
                    'match_type': {
                        'type': 'string',
                        'values': ['exact', 'prefix', 'host', 'domain'],
                        'default': 'exact',
                        'description': 'Tipo di corrispondenza URL'
                    },
                    'filters': {
                        'type': 'array',
                        'items': 'string',
                        'description': 'Filtri CDX (es: statuscode:200, mimetype:text/html)'
                    },
                    'collapse': {
                        'type': 'string',
                        'values': ['timestamp', 'original', 'mimetype', 'statuscode', 'digest'],
                        'description': 'Campo per raggruppamento risultati'
                    }
                }
            },
            'pdf_scan': {
                'required': ['url'],
                'optional': {
                    'scan_mode': {
                        'type': 'string',
                        'values': ['domain', 'path'],
                        'default': 'domain',
                        'description': 'Modo di scansione: "domain" cerca PDF in tutto il dominio, "path" solo sotto il percorso specificato'
                    },
                    'start_date': {
                        'type': 'string',
                        'format': 'YYYY-MM-DD',
                        'description': 'Data inizio ricerca PDF'
                    },
                    'end_date': {
                        'type': 'string',
                        'format': 'YYYY-MM-DD',
                        'description': 'Data fine ricerca PDF'
                    },
                    'limit': {
                        'type': 'integer',
                        'min': 1,
                        'max': 1000,
                        'default': 100,
                        'description': 'Numero massimo di PDF da trovare'
                    }
                }
            }
        }
    
    def validate_request(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Valida una richiesta completa.
        
        Returns:
            Dict con 'valid' (bool) e 'error' (str se non valido)
        """
        try:
            # Verifica presenza campi obbligatori
            if 'operation' not in data:
                return {'valid': False, 'error': 'Campo "operation" obbligatorio'}
            
            if 'url' not in data:
                return {'valid': False, 'error': 'Campo "url" obbligatorio'}
            
            operation = data['operation']
            url = data['url']
            parameters = data.get('parameters', {})
            
            # Valida operazione
            if operation not in self.operation_parameters:
                return {
                    'valid': False, 
                    'error': f'Operazione non supportata: {operation}. '
                            f'Operazioni disponibili: {list(self.operation_parameters.keys())}'
                }
            
            # Valida URL
            url_validation = self.validate_url(url)
            if not url_validation['valid']:
                return url_validation
            
            # Valida parametri specifici dell'operazione
            param_validation = self.validate_operation_parameters(operation, parameters)
            if not param_validation['valid']:
                return param_validation
            
            return {'valid': True}
            
        except Exception as e:
            logger.error(f"Errore nella validazione: {str(e)}")
            return {'valid': False, 'error': f'Errore di validazione: {str(e)}'}
    
    def validate_url(self, url: str) -> Dict[str, Any]:
        """Valida un URL."""
        if not url or not isinstance(url, str):
            return {'valid': False, 'error': 'URL deve essere una stringa non vuota'}
        
        if not self.url_pattern.match(url):
            return {'valid': False, 'error': 'URL non valido. Deve iniziare con http:// o https://'}
        
        return {'valid': True}
    
    def validate_operation_parameters(self, operation: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Valida i parametri per una specifica operazione."""
        if operation not in self.operation_parameters:
            return {'valid': False, 'error': f'Operazione non supportata: {operation}'}
        
        op_config = self.operation_parameters[operation]
        
        # Valida parametri opzionali
        for param_name, param_value in parameters.items():
            if param_name not in op_config['optional']:
                return {
                    'valid': False, 
                    'error': f'Parametro non supportato per {operation}: {param_name}'
                }
            
            param_config = op_config['optional'][param_name]
            validation_result = self.validate_parameter(param_name, param_value, param_config)
            
            if not validation_result['valid']:
                return validation_result
        
        # Validazioni specifiche per operazione
        if operation == 'availability':
            return self.validate_availability_parameters(parameters)
        elif operation == 'cdx' or operation == 'pdf_scan':
            return self.validate_date_range_parameters(parameters)
        
        return {'valid': True}
    
    def validate_parameter(self, name: str, value: Any, config: Dict[str, Any]) -> Dict[str, Any]:
        """Valida un singolo parametro."""
        param_type = config.get('type')
        
        # Validazione tipo
        if param_type == 'string' and not isinstance(value, str):
            return {'valid': False, 'error': f'Parametro {name} deve essere una stringa'}
        elif param_type == 'integer' and not isinstance(value, int):
            return {'valid': False, 'error': f'Parametro {name} deve essere un intero'}
        elif param_type == 'boolean' and not isinstance(value, bool):
            return {'valid': False, 'error': f'Parametro {name} deve essere un booleano'}
        elif param_type == 'array' and not isinstance(value, list):
            return {'valid': False, 'error': f'Parametro {name} deve essere un array'}
        
        # Validazione valori consentiti
        if 'values' in config and value not in config['values']:
            return {
                'valid': False, 
                'error': f'Parametro {name} deve essere uno di: {config["values"]}'
            }
        
        # Validazione range numerici
        if param_type == 'integer':
            if 'min' in config and value < config['min']:
                return {'valid': False, 'error': f'Parametro {name} deve essere >= {config["min"]}'}
            if 'max' in config and value > config['max']:
                return {'valid': False, 'error': f'Parametro {name} deve essere <= {config["max"]}'}
        
        # Validazione formato data
        if config.get('format') == 'YYYY-MM-DD':
            try:
                datetime.strptime(value, '%Y-%m-%d')
            except ValueError:
                return {'valid': False, 'error': f'Parametro {name} deve essere nel formato YYYY-MM-DD'}
        
        return {'valid': True}
    
    def validate_availability_parameters(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Validazioni specifiche per l'API Availability."""
        method = parameters.get('method', 'newest')
        
        if method == 'near':
            has_date = 'date' in parameters
            has_year = 'year' in parameters
            
            if not has_date and not has_year:
                return {
                    'valid': False, 
                    'error': 'Per il metodo "near" è necessario specificare "date" o "year"'
                }
            
            if has_date and has_year:
                return {
                    'valid': False, 
                    'error': 'Specificare solo "date" o "year", non entrambi'
                }
        
        return {'valid': True}
    
    def validate_date_range_parameters(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Valida i parametri di range temporale."""
        start_date = parameters.get('start_date')
        end_date = parameters.get('end_date')
        
        if start_date and end_date:
            try:
                start_dt = datetime.strptime(start_date, '%Y-%m-%d')
                end_dt = datetime.strptime(end_date, '%Y-%m-%d')
                
                if start_dt > end_dt:
                    return {
                        'valid': False, 
                        'error': 'start_date deve essere precedente a end_date'
                    }
                
                # Verifica che il range non sia troppo ampio (max 10 anni)
                if (end_dt - start_dt).days > 3650:
                    return {
                        'valid': False, 
                        'error': 'Range temporale troppo ampio (massimo 10 anni)'
                    }
                    
            except ValueError:
                return {
                    'valid': False, 
                    'error': 'Date devono essere nel formato YYYY-MM-DD'
                }
        
        return {'valid': True}
    
    def get_operation_parameters(self, operation: str) -> Optional[Dict[str, Any]]:
        """Restituisce i parametri disponibili per un'operazione."""
        return self.operation_parameters.get(operation)
    
    def get_supported_operations(self) -> List[str]:
        """Restituisce la lista delle operazioni supportate."""
        return list(self.operation_parameters.keys())
    
    def get_parameter_schema(self, operation: str) -> Dict[str, Any]:
        """Restituisce lo schema completo dei parametri per un'operazione."""
        if operation not in self.operation_parameters:
            return {}
        
        config = self.operation_parameters[operation]
        
        return {
            'operation': operation,
            'required_parameters': config['required'],
            'optional_parameters': config['optional'],
            'examples': self.get_parameter_examples(operation)
        }
    
    def get_parameter_examples(self, operation: str) -> Dict[str, Any]:
        """Restituisce esempi di parametri per un'operazione."""
        examples = {
            'availability': {
                'newest': {
                    'operation': 'availability',
                    'url': 'https://example.com',
                    'parameters': {'method': 'newest'}
                },
                'oldest': {
                    'operation': 'availability',
                    'url': 'https://example.com',
                    'parameters': {'method': 'oldest'}
                },
                'near_date': {
                    'operation': 'availability',
                    'url': 'https://example.com',
                    'parameters': {'method': 'near', 'date': '2020-01-01'}
                },
                'near_year': {
                    'operation': 'availability',
                    'url': 'https://example.com',
                    'parameters': {'method': 'near', 'year': 2020, 'month': 6}
                }
            },
            'save': {
                'basic': {
                    'operation': 'save',
                    'url': 'https://example.com',
                    'parameters': {}
                },
                'advanced': {
                    'operation': 'save',
                    'url': 'https://example.com',
                    'parameters': {
                        'capture_all': True,
                        'capture_outlinks': False,
                        'max_tries': 3
                    }
                }
            },
            'cdx': {
                'basic': {
                    'operation': 'cdx',
                    'url': 'https://example.com',
                    'parameters': {'limit': 10}
                },
                'filtered': {
                    'operation': 'cdx',
                    'url': 'https://example.com',
                    'parameters': {
                        'start_date': '2020-01-01',
                        'end_date': '2023-12-31',
                        'limit': 100,
                        'filters': ['statuscode:200'],
                        'collapse': 'timestamp'
                    }
                }
            },
            'pdf_scan': {
                'basic': {
                    'operation': 'pdf_scan',
                    'url': 'https://example.com',
                    'parameters': {'limit': 50}
                },
                'date_range': {
                    'operation': 'pdf_scan',
                    'url': 'https://example.com',
                    'parameters': {
                        'start_date': '2020-01-01',
                        'end_date': '2023-12-31',
                        'limit': 100
                    }
                }
            }
        }
        
        return examples.get(operation, {})