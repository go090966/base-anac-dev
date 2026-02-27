-- Dati iniziali di esempio
INSERT INTO documenti (titolo, descrizione, nome_file, tipo_file, dimensione_bytes, content_type, autore, categoria, stato, versione, data_creazione, data_modifica) 
VALUES 
('Manuale Utente', 'Manuale completo per l''utilizzo del sistema', 'manuale_utente.pdf', 'PDF', 2048000, 'application/pdf', 'Mario Rossi', 'MANUALI', 'PUBBLICATO', 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),

('Guida Installazione', 'Guida passo passo per l''installazione', 'guida_installazione.pdf', 'PDF', 1536000, 'application/pdf', 'Luigi Bianchi', 'GUIDE', 'PUBBLICATO', 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),

('Specifiche Tecniche', 'Documento con le specifiche tecniche del progetto', 'specifiche_tecniche.pdf', 'PDF', 3072000, 'application/pdf', 'Anna Verdi', 'SPECIFICHE', 'BOZZA', 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),

('Contratto Servizi', 'Contratto per i servizi di consulenza', 'contratto_servizi.pdf', 'PDF', 1024000, 'application/pdf', 'Giuseppe Neri', 'CONTRATTI', 'IN_REVISIONE', 2, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),

('Report Mensile', 'Report delle attività del mese corrente', 'report_mensile.pdf', 'PDF', 819200, 'application/pdf', 'Maria Gialli', 'REPORT', 'BOZZA', 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP);