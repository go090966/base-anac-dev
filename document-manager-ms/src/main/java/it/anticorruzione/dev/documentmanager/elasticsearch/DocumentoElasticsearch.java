package it.anticorruzione.dev.documentmanager.elasticsearch;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

/**
 * Modello per documenti Elasticsearch.
 * NOTA: Non usa annotazioni Spring Data ES per compatibilità con ES 8.x
 * Il mapping viene gestito manualmente nel servizio.
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class DocumentoElasticsearch {

    private Long id;
    private String titolo;
    private String descrizione;
    private String nomeFile;
    private String tipoFile;
    private Long dimensioneBytes;
    private String contentType;
    private String autore;
    private String categoria;
    private String stato;
    private Integer versione;
    private LocalDateTime dataCreazione;
    private LocalDateTime dataModifica;
    private LocalDateTime dataPubblicazione;
}
