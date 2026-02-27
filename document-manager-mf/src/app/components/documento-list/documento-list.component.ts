import { Component, OnInit, OnDestroy } from '@angular/core';
import { Router } from '@angular/router';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';
import { DocumentoService } from '../../services/documento.service';
import { Documento } from '../../models/documento.model';
import { CATEGORIE, STATI, CONSTANTS } from '../../shared/constants';

@Component({
    selector: 'dm-documento-list',
    templateUrl: './documento-list.component.html',
    styleUrls: ['./documento-list.component.scss']
})
export class DocumentoListComponent implements OnInit, OnDestroy {
    documenti: Documento[] = [];
    documentiFiltrati: Documento[] = [];
    loading = false;
    error: string | null = null;
    searchTerm = '';

    categorie = CATEGORIE;
    stati = STATI;
    pathHome = CONSTANTS.PATH_HOME;

    filtroCategoria = '';
    filtroStato = '';

    private destroy$ = new Subject<void>();

    constructor(
        private documentoService: DocumentoService,
        private router: Router
    ) { }

    ngOnInit(): void {
        this.loadDocumenti();
    }

    ngOnDestroy(): void {
        this.destroy$.next();
        this.destroy$.complete();
    }

    loadDocumenti(): void {
        this.loading = true;
        this.error = null;
        console.log('[DocumentoList] Inizio caricamento documenti...');

        this.documentoService.getAll()
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (data) => {
                    console.log('[DocumentoList] Documenti caricati:', data.length);
                    this.documenti = data;
                    this.applyFilters();
                    this.loading = false;
                },
                error: (err) => {
                    console.error('[DocumentoList] Errore caricamento:', err);
                    this.error = err.message || 'Errore nel caricamento dei documenti';
                    this.loading = false;
                    this.documenti = [];
                    this.documentiFiltrati = [];
                }
            });
    }

    applyFilters(): void {
        let result = [...this.documenti];

        if (this.searchTerm) {
            const term = this.searchTerm.toLowerCase();
            result = result.filter(d =>
                d.titolo.toLowerCase().includes(term) ||
                d.descrizione?.toLowerCase().includes(term) ||
                d.autore?.toLowerCase().includes(term)
            );
        }

        if (this.filtroCategoria) {
            result = result.filter(d => d.categoria === this.filtroCategoria);
        }

        if (this.filtroStato) {
            result = result.filter(d => d.stato === this.filtroStato);
        }

        this.documentiFiltrati = result;
    }

    onSearch(): void {
        this.applyFilters();
    }

    clearFilters(): void {
        this.searchTerm = '';
        this.filtroCategoria = '';
        this.filtroStato = '';
        this.applyFilters();
    }

    nuovoDocumento(): void {
        this.router.navigate([`/${this.pathHome}/nuovo`]);
    }

    modificaDocumento(id: number): void {
        this.router.navigate([`/${this.pathHome}/modifica/${id}`]);
    }

    visualizzaDocumento(id: number): void {
        this.router.navigate([`/${this.pathHome}/dettaglio/${id}`]);
    }

    eliminaDocumento(id: number): void {
        if (confirm('Sei sicuro di voler eliminare questo documento?')) {
            this.documentoService.delete(id)
                .pipe(takeUntil(this.destroy$))
                .subscribe({
                    next: () => {
                        this.loadDocumenti();
                    },
                    error: (err) => {
                        this.error = err.message || 'Errore nell\'eliminazione del documento';
                        console.error(err);
                    }
                });
        }
    }

    getStatoClass(stato: string): string {
        const statoObj = this.stati.find(s => s.value === stato);
        return statoObj?.classe || 'dm-badge-bozza';
    }

    getStatoBadgeClass(stato: string): string {
        switch (stato) {
            case 'PUBBLICATO': return 'tspl-badge-success';
            case 'BOZZA': return 'tspl-badge-warning';
            case 'IN_REVISIONE': return 'tspl-badge-info';
            default: return 'tspl-badge-muted';
        }
    }

    getCategoriaLabel(categoria: string): string {
        const cat = this.categorie.find(c => c.value === categoria);
        return cat?.label || categoria;
    }
}
