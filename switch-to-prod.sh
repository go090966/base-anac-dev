#!/bin/bash
# Script per tornare alla versione PRODUZIONE

echo "🛑 Spegnimento versione DEV..."
cd /Users/giovanniolive/Progetti/Base-anac-DEV 2>/dev/null
docker-compose down 2>/dev/null

echo "✅ Avvio versione PRODUZIONE..."
cd /Users/giovanniolive/Progetti/Base-anac
docker-compose up -d

echo "🎉 Versione PRODUZIONE attiva!"
echo "Servizi disponibili su:"
echo "  - Document Manager MS: http://localhost:8081"
echo "  - Elasticsearch: http://localhost:29200"
echo "  - PostgreSQL: localhost:5433"
