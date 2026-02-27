#!/usr/bin/env python3
"""
Test script per verificare il contatore delle richieste.
"""

import time
from wayback_logger import get_rate_limited_logger

def test_request_counter():
    """Testa il contatore delle richieste."""
    print("🧪 Test del contatore delle richieste")
    print("=" * 50)
    
    # Crea logger con contatore
    logger = get_rate_limited_logger(
        requests_per_minute=60,  # Più permissivo per test veloce
        delay_seconds=0.1,       # Ritardo minimo per test veloce
        max_retries=1
    )
    
    print(f"\n📊 Statistiche iniziali:")
    stats = logger.get_request_counter_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print(f"\n🔄 Simulazione di 5 chiamate API...")
    
    # Simula alcune chiamate API
    for i in range(5):
        logger.log_api_call(
            api_type="availability",
            method="newest",
            url="https://example.com",
            success=True,
            response_time=0.1,
            apply_rate_limit=True
        )
        print(f"   Chiamata {i+1} completata")
        time.sleep(0.2)  # Piccola pausa tra le chiamate
    
    print(f"\n📊 Statistiche dopo 5 chiamate:")
    stats = logger.get_request_counter_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print(f"\n⏱️  Attesa di 65 secondi per testare la pulizia del contatore per minuto...")
    print(f"   (Simulazione veloce: attesa di 2 secondi)")
    time.sleep(2)
    
    # Aggiungi un'altra chiamata
    logger.log_api_call(
        api_type="save",
        method="save",
        url="https://example2.com",
        success=True,
        response_time=0.15,
        apply_rate_limit=True
    )
    
    print(f"\n📊 Statistiche finali:")
    stats = logger.get_request_counter_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    # Test delle metriche generali
    print(f"\n📈 Metriche generali:")
    print(f"   Chiamate totali: {logger.metrics['api_calls']}")
    print(f"   Chiamate riuscite: {logger.metrics['successful_calls']}")
    print(f"   Chiamate fallite: {logger.metrics['failed_calls']}")
    print(f"   Chiamate per API: {logger.metrics['calls_by_api']}")
    
    print(f"\n✅ Test completato!")

if __name__ == "__main__":
    test_request_counter()