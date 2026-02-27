package it.anticorruzione.dev.documentmanager.mapper;

import it.anticorruzione.dev.documentmanager.dto.DocumentoDTO;
import it.anticorruzione.dev.documentmanager.dto.DocumentoRequest;
import it.anticorruzione.dev.documentmanager.model.Documento;
import org.mapstruct.Mapper;
import org.mapstruct.Mapping;
import org.mapstruct.MappingTarget;
import org.mapstruct.NullValuePropertyMappingStrategy;

import java.util.List;

@Mapper(
    componentModel = "spring",
    nullValuePropertyMappingStrategy = NullValuePropertyMappingStrategy.IGNORE
)
public interface DocumentoMapper {

    DocumentoDTO toDTO(Documento documento);

    List<DocumentoDTO> toDTOList(List<Documento> documenti);

    @Mapping(target = "id", ignore = true)
    @Mapping(target = "dataCreazione", ignore = true)
    @Mapping(target = "dataModifica", ignore = true)
    @Mapping(target = "dataPubblicazione", ignore = true)
    @Mapping(target = "nomeFile", ignore = true)
    @Mapping(target = "tipoFile", ignore = true)
    @Mapping(target = "dimensioneBytes", ignore = true)
    @Mapping(target = "contentType", ignore = true)
    @Mapping(target = "contenuto", ignore = true)
    Documento toEntity(DocumentoRequest request);

    @Mapping(target = "id", ignore = true)
    @Mapping(target = "dataCreazione", ignore = true)
    @Mapping(target = "dataModifica", ignore = true)
    @Mapping(target = "dataPubblicazione", ignore = true)
    @Mapping(target = "nomeFile", ignore = true)
    @Mapping(target = "tipoFile", ignore = true)
    @Mapping(target = "dimensioneBytes", ignore = true)
    @Mapping(target = "contentType", ignore = true)
    @Mapping(target = "contenuto", ignore = true)
    void updateEntityFromRequest(DocumentoRequest request, @MappingTarget Documento documento);
}