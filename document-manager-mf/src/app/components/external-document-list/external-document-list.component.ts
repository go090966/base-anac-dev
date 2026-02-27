import { Component, OnInit, OnDestroy } from '@angular/core';
import { Router } from '@angular/router';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';
import { ExternalDocumentService, ExternalDocument } from '../../services/external-document.service';

@Component({
    selector: 'dm-external-document-list',
    templateUrl: './external-document-list.component.html',
    styleUrls: ['./external-document-list.component.scss']
})
export class ExternalDocumentListComponent implements OnInit, OnDestroy {
    documents: ExternalDocument[] = [];
    filteredDocuments: ExternalDocument[] = [];
    loading = false;
    error: string | null = null;
    searchTerm = '';
    searchField = 'all'; // Campo su cui cercare
    searchSuggestions: string[] = [];
    editableFields: string[] = [];
    displayFields: string[] = [];
    /** Indice Elasticsearch selezionato (vuoto = indice default) */
    selectedIndex = '';

    private destroy$ = new Subject<void>();

    constructor(
        private externalDocumentService: ExternalDocumentService,
        private router: Router
    ) { }

    ngOnInit(): void {
        // L'IndexSelector emetterà l'indice selezionato, che attiverà il caricamento
    }

    onIndexSelected(index: string): void {
        this.selectedIndex = index || '';
        this.loadDocuments();
        this.loadConfiguration();
    }

    ngOnDestroy(): void {
        this.destroy$.next();
        this.destroy$.complete();
    }

    loadDocuments(): void {
        this.loading = true;
        this.error = null;
        const index = this.selectedIndex || undefined;
        this.externalDocumentService.getAll(index)
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (data) => {
                    this.documents = data || [];
                    this.filteredDocuments = this.documents;
                    this.loading = false;
                },
                error: (err) => {
                    this.error = err?.userMessage || err?.message || 'Errore nel caricamento dei documenti esterni';
                    this.loading = false;
                    console.error(err);
                }
            });
    }

    loadConfiguration(): void {
        const index = this.selectedIndex || undefined;
        this.externalDocumentService.getDisplayFields(index)
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (fields) => this.displayFields = fields || [],
                error: (err) => console.error('Errore caricamento campi visualizzabili:', err)
            });

        this.externalDocumentService.getEditableFields(index)
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (fields) => this.editableFields = fields || [],
                error: (err) => console.error('Errore caricamento campi modificabili:', err)
            });
    }

    onSearch(): void {
        if (!this.searchTerm.trim()) {
            this.filteredDocuments = this.documents;
            return;
        }

        this.loading = true;
        const index = this.selectedIndex || undefined;
        
        // Usa endpoint specifico in base al campo selezionato
        let searchObservable;
        switch (this.searchField) {
            case 'title':
                searchObservable = this.externalDocumentService.searchByTitolo(this.searchTerm, index);
                break;
            case 'author':
                searchObservable = this.externalDocumentService.searchByAutore(this.searchTerm, index);
                break;
            case 'category':
                searchObservable = this.externalDocumentService.searchByCategoria(this.searchTerm, index);
                break;
            case 'tag':
                searchObservable = this.externalDocumentService.searchByTag(this.searchTerm, index);
                break;
            case 'all':
            default:
                searchObservable = this.externalDocumentService.search(this.searchTerm, index);
                break;
        }
        
        searchObservable
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (data) => {
                    this.filteredDocuments = data || [];
                    this.loading = false;
                    // Aggiungi ai suggerimenti
                    this.addToSuggestions(this.searchTerm);
                },
                error: (err) => {
                    this.error = err?.userMessage || err?.message || 'Errore nella ricerca';
                    this.loading = false;
                    console.error(err);
                }
            });
    }
    
    private addToSuggestions(term: string): void {
        if (!this.searchSuggestions.includes(term)) {
            this.searchSuggestions.unshift(term);
            // Mantieni solo gli ultimi 10 suggerimenti
            if (this.searchSuggestions.length > 10) {
                this.searchSuggestions = this.searchSuggestions.slice(0, 10);
            }
        }
    }
    
    useSuggestion(suggestion: string): void {
        this.searchTerm = suggestion;
        this.onSearch();
    }

    clearSearch(): void {
        this.searchTerm = '';
        this.filteredDocuments = this.documents;
    }

    viewDocument(id: string | undefined): void {
        if (id) {
            const queryParams = this.selectedIndex ? { index: this.selectedIndex } : {};
            this.router.navigate(['/external-documents', id, 'detail'], { queryParams });
        }
    }

    editMetadata(id: string | undefined): void {
        if (id) {
            const queryParams = this.selectedIndex ? { index: this.selectedIndex } : {};
            this.router.navigate(['/external-documents', id, 'edit'], { queryParams });
        }
    }

    /**
     * Ottiene il valore di un campo dal documento dinamico.
     * Supporta sia campi top-level di fields sia campi annidati con dot-notation (es. 'meta.page_title').
     */
    getFieldValue(doc: ExternalDocument, field: string): any {
        if (!doc?.fields) { return null; }
        // Supporta dot-notation per campi annidati
        const parts = field.split('.');
        let value: any = doc.fields;
        for (const part of parts) {
            if (value == null || typeof value !== 'object') { return null; }
            value = value[part];
        }
        // Se è un array, formattalo come stringa
        if (Array.isArray(value)) {
            return value.join(', ');
        }
        return value;
    }

    /** Etichetta user-friendly per un campo: replace _ e . con spazi, Title Case */
    getFieldLabel(field: string): string {
        return field
            .replace(/[_.]/g, ' ')
            .replace(/\b\w/g, l => l.toUpperCase());
    }

    /** Colonne da visualizzare nella tabella (max 6 per leggibilità) */
    get tableColumns(): string[] {
        if (this.displayFields.length === 0) { return []; }
        // Mostra al massimo 6 colonne nella tabella
        return this.displayFields.slice(0, 6);
    }

    /** Tronca testo lungo per la tabella */
    truncate(value: any, maxLen: number = 80): string {
        if (value == null) { return '-'; }
        const str = String(value);
        return str.length > maxLen ? str.substring(0, maxLen) + '...' : str;
    }
    
    /** Restituisce l'orario corrente formattato */
    getCurrentTime(): string {
        return new Date().toLocaleTimeString('it-IT');
    }
}
