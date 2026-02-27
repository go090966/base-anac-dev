import { Component, OnInit, OnDestroy } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';
import { DocumentoService } from '../../services/documento.service';
import { Documento } from '../../models/documento.model';
import { CATEGORIE, STATI, CONSTANTS } from '../../shared/constants';

@Component({
    selector: 'dm-documento-detail',
    templateUrl: './documento-detail.component.html',
    styleUrls: ['./documento-detail.component.scss']
})
export class DocumentoDetailComponent implements OnInit, OnDestroy {
    documento?: Documento;
    loading = false;
    error: string | null = null;

    categorie = CATEGORIE;
    stati = STATI;
    pathHome = CONSTANTS.PATH_HOME;

    private destroy$ = new Subject<void>();

    constructor(
        private documentoService: DocumentoService,
        private route: ActivatedRoute,
        private router: Router
    ) { }

    ngOnInit(): void {
        this.route.params
            .pipe(takeUntil(this.destroy$))
            .subscribe(params => {
                if (params['id']) {
                    this.loadDocumento(+params['id']);
                }
            });
    }

    ngOnDestroy(): void {
        this.destroy$.next();
        this.destroy$.complete();
    }

    loadDocumento(id: number): void {
        this.loading = true;
        this.documentoService.getById(id)
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (documento) => {
                    this.documento = documento;
                    this.loading = false;
                },
                error: (err) => {
                    this.error = err.message || 'Errore nel caricamento del documento';
                    this.loading = false;
                    console.error(err);
                }
            });
    }

    onEdit(): void {
        if (this.documento?.id) {
            this.router.navigate([`/${this.pathHome}/modifica/${this.documento.id}`]);
        }
    }

    onBack(): void {
        this.router.navigate([`/${this.pathHome}`]);
    }

    getStatoClass(stato: string): string {
        const statoObj = this.stati.find(s => s.value === stato);
        return statoObj?.classe || 'dm-badge-bozza';
    }

    getCategoriaLabel(categoria: string): string {
        const cat = this.categorie.find(c => c.value === categoria);
        return cat?.label || categoria;
    }
}
