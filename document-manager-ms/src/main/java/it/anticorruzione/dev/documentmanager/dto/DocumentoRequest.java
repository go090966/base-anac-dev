package it.anticorruzione.dev.documentmanager.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.Size;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class DocumentoRequest {

    @NotBlank(message = "Il titolo è obbligatorio")
    @Size(max = 255, message = "Il titolo non può superare i 255 caratteri")
    private String titolo;

    @Size(max = 1000, message = "La descrizione non può superare i 1000 caratteri")
    private String descrizione;

    @Size(max = 100, message = "L'autore non può superare i 100 caratteri")
    private String autore;

    @Size(max = 50, message = "La categoria non può superare i 50 caratteri")
    private String categoria;

    @Size(max = 20, message = "Lo stato non può superare i 20 caratteri")
    private String stato;
}