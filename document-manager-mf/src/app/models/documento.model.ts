export interface Documento {
    id?: number;
    titolo: string;
    descrizione?: string;
    nomeFile?: string;
    tipoFile?: string;
    dimensioneBytes?: number;
    contentType?: string;
    autore?: string;
    categoria?: string;
    stato: string;
    versione?: number;
    dataCreazione?: string;
    dataModifica?: string;
    dataPubblicazione?: string;
}

export interface DocumentoRequest {
    titolo: string;
    descrizione?: string;
    autore?: string;
    categoria?: string;
    stato?: string;
}

export interface ApiResponse<T> {
    success: boolean;
    message?: string;
    data: T;
    timestamp?: string;
}