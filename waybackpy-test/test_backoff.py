#!/usr/bin/env python3
"""
Test script per verificare il sistema di backoff esponenziale.
"""

import time
from wayback_logger import get_rate_limited_logger

def test_backoff_strategy():
    """Testa la strategia di backoff esponenziale."""
    print("🧪 Test del sistema di backoff esponenziale")
    print("=" * 50)
    
    # Crea logger con backoff configurato
    logger = get_rate_limited_logger(
        requests_per_minute=15,
        delay_seconds=1.0,  # Ridotto per test più veloce
        max_retries=3,
        base_delay=0.5,     # Ritardo base ridotto per test
        max_delay=10.0,     # Massimo ritardo ridotto per test
        backoff_factor=2.0
    )
    
    print(f"\n📊 Configurazione:")
    print(f"   - Max retries: 3")
    print(f"   - Base delay: 0.5s")
    print(f"   - Max delay: 10.0s")
    print(f"   - Backoff factor: 2.0x")
    
    # Test calcolo ritardi
    if logger.error_handler:
        print(f"\n🔢 Calcolo ritardi per errori generici:")
        for attempt in range(4):
            # Simula un errore generico
            class GenericError(Exception):
                pass
            
            delay = logger.error_handler._calculate_backoff_delay(attempt, GenericError("Test error"))
            print(f"   Tentativo {attempt + 1}: {delay:.1f}s")
        
        print(f"\n🚫 Calcolo ritardi per errori 429 (Rate Limiting):")
        for attempt in range(4):
            # Simula un errore 429 con stringa che contiene '429'
            class RateLimitError(Exception):
                def __str__(self):
                    return "HTTP 429 Too Many Requests"
            
            error = RateLimitError()
            error_str = str(error)
            print(f"   Debug - Error string: '{error_str}', contains '429': {'429' in error_str}")
            
            delay = logger.error_handler._calculate_backoff_delay(attempt, error)
            print(f"   Tentativo {attempt + 1}: {delay:.1f}s")
    
    print(f"\n✅ Test completato!")

if __name__ == "__main__":
    test_backoff_strategy()