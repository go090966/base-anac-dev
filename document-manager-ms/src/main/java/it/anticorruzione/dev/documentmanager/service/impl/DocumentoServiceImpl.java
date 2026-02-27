package it.anticorruzione.dev.documentmanager.service.impl;

import it.anticorruzione.dev.documentmanager.dto.DocumentoDTO;
import it.anticorruzione.dev.documentmanager.dto.DocumentoRequest;
import it.anticorruzione.dev.documentmanager.mapper.DocumentoMapper;
import it.anticorruzione.dev.documentmanager.model.Documento;
import it.anticorruzione.dev.documentmanager.repository.DocumentoRepository;
import it.anticorruzione.dev.documentmanager.service.DocumentoService;
import it.anticorruzione.dev.documentmanager.service.ElasticsearchService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import javax.annotation.PostConstruct;
import javax.persistence.EntityNotFoundException;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import java.util.concurrent.Executors;

/**
 * Implementazione del servizio Documento.
 * Gestisce la sincronizzazione con Elasticsearch in modo asincrono.
 */
@Service
@RequiredArgsConstructor
@Slf4j
@Transactional(readOnly = true)
public class DocumentoServiceImpl implements DocumentoService {

    private final DocumentoRepository documentoRepository;
    private final DocumentoMapper documentoMapper;
    private final ElasticsearchService elasticsearchService;
    private final Executor asyncExecutor;

    @org.springframework.beans.factory.annotation.Value("${elasticsearch.auto-create-index:false}")
    private boolean autoCreateIndex;

    /**
     * Inizializzazione asincrona dell'indice Elasticsearch.
     * Disabilitata quando si usa un ES condiviso (es. pt-porting) per non inquinare gli indici.
     */
    @PostConstruct
    public void init() {
        if (!autoCreateIndex) {
            log.info("Sincronizzazione documenti interni verso Elasticsearch disabilitata (elasticsearch.auto-create-index=false)");
            return;
        }
        // Usa CompletableFuture per ritardo asincrono senza bloccare l'avvio
        CompletableFuture.runAsync(() -> {
            try {
                Thread.sleep(5000);
                initializeElasticsearchIndex();
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }, asyncExecutor);
    }

    private void initializeElasticsearchIndex() {
        try {
            log.info("Inizializzazione indice Elasticsearch...");
            List<Documento> documenti = documentoRepository.findAll();
            List<DocumentoDTO> dtoList = documentoMapper.toDTOList(documenti);
            elasticsearchService.reindexAll(dtoList);
            log.info("Indicizzazione completata: {} documenti", dtoList.size());
        } catch (Exception e) {
            log.warn("Errore durante l'indicizzazione iniziale: {}. L'applicazione continuerà a funzionare.", e.getMessage());
        }
    }

    @Override
    public List<DocumentoDTO> findAll() {
        log.info("Recupero di tutti i documenti");
        return documentoMapper.toDTOList(documentoRepository.findAll());
    }

    @Override
    public DocumentoDTO findById(Long id) {
        log.info("Recupero documento con id: {}", id);
        Documento documento = documentoRepository.findById(id)
                .orElseThrow(() -> new EntityNotFoundException("Documento non trovato con id: " + id));
        return documentoMapper.toDTO(documento);
    }

    @Override
    @Transactional
    public DocumentoDTO create(DocumentoRequest request) {
        log.info("Creazione nuovo documento: {}", request.getTitolo());
        Documento documento = documentoMapper.toEntity(request);
        // Genera nome file pulito
        String nomeFilePulito = generaNomeFile(request.getTitolo());
        documento.setNomeFile(nomeFilePulito);

        Documento saved = documentoRepository.save(documento);
        DocumentoDTO dto = documentoMapper.toDTO(saved);

        // Indicizza su Elasticsearch in modo asincrono
        indicizzaDocumentoAsync(dto);

        return dto;
    }

    @Override
    @Transactional
    public DocumentoDTO update(Long id, DocumentoRequest request) {
        log.info("Aggiornamento documento con id: {}", id);
        Documento documento = documentoRepository.findById(id)
                .orElseThrow(() -> new EntityNotFoundException("Documento non trovato con id: " + id));

        documentoMapper.updateEntityFromRequest(request, documento);
        documento.setVersione(documento.getVersione() + 1);

        Documento updated = documentoRepository.save(documento);
        DocumentoDTO dto = documentoMapper.toDTO(updated);

        // Aggiorna indice Elasticsearch in modo asincrono
        indicizzaDocumentoAsync(dto);

        return dto;
    }

    @Override
    @Transactional
    public void delete(Long id) {
        log.info("Eliminazione documento con id: {}", id);
        if (!documentoRepository.existsById(id)) {
            throw new EntityNotFoundException("Documento non trovato con id: " + id);
        }
        documentoRepository.deleteById(id);

        // Elimina da Elasticsearch in modo asincrono
        eliminaDaElasticsearchAsync(id);
    }

    @Override
    public List<DocumentoDTO> findByStato(String stato) {
        log.info("Ricerca documenti per stato: {}", stato);
        return documentoMapper.toDTOList(documentoRepository.findByStato(stato));
    }

    @Override
    public List<DocumentoDTO> findByCategoria(String categoria) {
        log.info("Ricerca documenti per categoria: {}", categoria);
        return documentoMapper.toDTOList(documentoRepository.findByCategoria(categoria));
    }

    @Override
    public List<DocumentoDTO> search(String titolo) {
        log.info("Ricerca documenti per titolo contenente: {}", titolo);
        return documentoMapper.toDTOList(documentoRepository.findByTitoloContainingIgnoreCase(titolo));
    }

    /**
     * Genera un nome file pulito dal titolo
     */
    private String generaNomeFile(String titolo) {
        if (titolo == null || titolo.trim().isEmpty()) {
            return "documento.pdf";
        }
        // Rimuovi caratteri speciali e sostituisci spazi con underscore
        String pulito = titolo.trim()
                .replaceAll("[^a-zA-Z0-9\\s]", "")
                .replaceAll("\\s+", "_")
                .toLowerCase();
        return pulito + ".pdf";
    }

    @Async
    private void indicizzaDocumentoAsync(DocumentoDTO dto) {
        try {
            elasticsearchService.indexDocumento(dto);
        } catch (Exception e) {
            log.warn("Errore durante l'indicizzazione su Elasticsearch: {}", e.getMessage());
        }
    }

    @Async
    private void eliminaDaElasticsearchAsync(Long id) {
        try {
            elasticsearchService.deleteDocumento(id);
        } catch (Exception e) {
            log.warn("Errore durante l'eliminazione da Elasticsearch: {}", e.getMessage());
        }
    }
}
