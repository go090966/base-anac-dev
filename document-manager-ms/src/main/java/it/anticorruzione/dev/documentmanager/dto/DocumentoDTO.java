package it.anticorruzione.dev.documentmanager.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Size;
import java.time.LocalDateTime;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class DocumentoDTO {

    private Long id;

    @NotBlank(message = "Il titolo è obbligatorio")
    @Size(max = 255, message = "Il titolo non può superare i 255 caratteri")
    private String titolo;

    @Size(max = 1000, message = "La descrizione non può superare i 1000 caratteri")
    private String descrizione;

    @NotBlank(message = "Il nome file è obbligatorio")
    @Size(max = 255, message = "Il nome file non può superare i 255 caratteri")
    private String nomeFile;

    @Size(max = 50, message = "Il tipo file non può superare i 50 caratteri")
    private String tipoFile;

    private Long dimensioneBytes;

    @Size(max = 100, message = "Il content type non può superare i 100 caratteri")
    private String contentType;

    @Size(max = 100, message = "L'autore non può superare i 100 caratteri")
    private String autore;

    @Size(max = 50, message = "La categoria non può superare i 50 caratteri")
    private String categoria;

    @Builder.Default
    private String stato = "BOZZA";

    @Builder.Default
    private Integer versione = 1;

    private LocalDateTime dataCreazione;

    private LocalDateTime dataModifica;

    private LocalDateTime dataPubblicazione;
}