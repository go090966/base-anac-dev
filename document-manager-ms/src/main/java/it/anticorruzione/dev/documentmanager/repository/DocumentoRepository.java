package it.anticorruzione.dev.documentmanager.repository;

import it.anticorruzione.dev.documentmanager.model.Documento;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface DocumentoRepository extends JpaRepository<Documento, Long>, JpaSpecificationExecutor<Documento> {

    List<Documento> findByStato(String stato);

    List<Documento> findByCategoria(String categoria);

    List<Documento> findByAutore(String autore);

    List<Documento> findByTitoloContainingIgnoreCase(String titolo);
}