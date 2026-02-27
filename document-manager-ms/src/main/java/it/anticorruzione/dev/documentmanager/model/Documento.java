package it.anticorruzione.dev.documentmanager.model;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import javax.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "documenti")
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class Documento {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "titolo", nullable = false, length = 255)
    private String titolo;

    @Column(name = "descrizione", length = 1000)
    private String descrizione;

    @Column(name = "nome_file", nullable = false, length = 255)
    private String nomeFile;

    @Column(name = "tipo_file", length = 50)
    private String tipoFile;

    @Column(name = "dimensione_bytes")
    private Long dimensioneBytes;

    @Column(name = "content_type", length = 100)
    private String contentType;

    @Column(name = "autore", length = 100)
    private String autore;

    @Column(name = "categoria", length = 50)
    private String categoria;

    @Column(name = "stato", length = 20)
    @Builder.Default
    private String stato = "BOZZA";

    @Column(name = "versione")
    @Builder.Default
    private Integer versione = 1;

    @Column(name = "data_creazione")
    private LocalDateTime dataCreazione;

    @Column(name = "data_modifica")
    private LocalDateTime dataModifica;

    @Column(name = "data_pubblicazione")
    private LocalDateTime dataPubblicazione;

    @Lob
    @Column(name = "contenuto")
    private byte[] contenuto;

    @PrePersist
    protected void onCreate() {
        dataCreazione = LocalDateTime.now();
        dataModifica = LocalDateTime.now();
    }

    @PreUpdate
    protected void onUpdate() {
        dataModifica = LocalDateTime.now();
    }
}