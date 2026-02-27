package it.anticorruzione.dev.documentmanager.service;

import it.anticorruzione.dev.documentmanager.dto.DocumentoDTO;
import it.anticorruzione.dev.documentmanager.dto.DocumentoRequest;

import java.util.List;

public interface DocumentoService {

    List<DocumentoDTO> findAll();

    DocumentoDTO findById(Long id);

    DocumentoDTO create(DocumentoRequest request);

    DocumentoDTO update(Long id, DocumentoRequest request);

    void delete(Long id);

    List<DocumentoDTO> findByStato(String stato);

    List<DocumentoDTO> findByCategoria(String categoria);

    List<DocumentoDTO> search(String titolo);
}