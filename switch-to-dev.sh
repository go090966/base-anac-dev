#!/bin/bash
# Script per passare alla versione DEV

echo "🛑 Spegnimento versione PRODUZIONE..."
cd /Users/giovanniolive/Progetti/Base-anac
docker-compose down

echo "✅ Avvio versione DEV..."
cd /Users/giovanniolive/Progetti/Base-anac-DEV
docker-compose up -d

echo "🎉 Versione DEV attiva!"
echo "Servizi disponibili su:"
echo "  - Document Manager MS: http://localhost:8081"
echo "  - Elasticsearch: http://localhost:29200"
echo "  - PostgreSQL: localhost:5433"
