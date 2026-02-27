import { Component, OnInit, OnDestroy } from '@angular/core';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';
import { DocumentoService } from '../../services/documento.service';
import { Documento, DocumentoRequest } from '../../models/documento.model';
import { CATEGORIE, STATI, CONSTANTS } from '../../shared/constants';

@Component({
    selector: 'dm-documento-form',
    templateUrl: './documento-form.component.html',
    styleUrls: ['./documento-form.component.scss']
})
export class DocumentoFormComponent implements OnInit, OnDestroy {
    documentoForm!: FormGroup;
    documentoId?: number;
    isEditMode = false;
    loading = false;
    saving = false;
    error: string | null = null;

    categorie = CATEGORIE;
    stati = STATI;
    pathHome = CONSTANTS.PATH_HOME;

    private destroy$ = new Subject<void>();

    constructor(
        private fb: FormBuilder,
        private documentoService: DocumentoService,
        private route: ActivatedRoute,
        private router: Router
    ) { }

    ngOnInit(): void {
        this.initForm();

        this.route.params
            .pipe(takeUntil(this.destroy$))
            .subscribe(params => {
                if (params['id']) {
                    this.documentoId = +params['id'];
                    this.isEditMode = true;
                    this.loadDocumento(this.documentoId);
                }
            });
    }

    ngOnDestroy(): void {
        this.destroy$.next();
        this.destroy$.complete();
    }

    initForm(): void {
        this.documentoForm = this.fb.group({
            titolo: ['', [Validators.required, Validators.maxLength(255)]],
            descrizione: ['', Validators.maxLength(1000)],
            autore: ['', Validators.maxLength(100)],
            categoria: ['', Validators.required],
            stato: ['BOZZA', Validators.required]
        });
    }

    loadDocumento(id: number): void {
        this.loading = true;
        this.documentoService.getById(id)
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (documento) => {
                    this.documentoForm.patchValue({
                        titolo: documento.titolo,
                        descrizione: documento.descrizione,
                        autore: documento.autore,
                        categoria: documento.categoria,
                        stato: documento.stato
                    });
                    this.loading = false;
                },
                error: (err) => {
                    this.error = err.message || 'Errore nel caricamento del documento';
                    this.loading = false;
                    console.error(err);
                }
            });
    }

    onSubmit(): void {
        if (this.documentoForm.invalid) {
            this.markFormGroupTouched(this.documentoForm);
            return;
        }

        this.saving = true;
        const request: DocumentoRequest = this.documentoForm.value;

        if (this.isEditMode && this.documentoId) {
            this.documentoService.update(this.documentoId, request)
                .pipe(takeUntil(this.destroy$))
                .subscribe({
                    next: () => {
                        this.saving = false;
                        this.router.navigate([`/${this.pathHome}`]);
                    },
                    error: (err) => {
                        this.error = err.message || 'Errore nel salvataggio del documento';
                        this.saving = false;
                        console.error(err);
                    }
                });
        } else {
            this.documentoService.create(request)
                .pipe(takeUntil(this.destroy$))
                .subscribe({
                    next: () => {
                        this.saving = false;
                        this.router.navigate([`/${this.pathHome}`]);
                    },
                    error: (err) => {
                        this.error = err.message || 'Errore nella creazione del documento';
                        this.saving = false;
                        console.error(err);
                    }
                });
        }
    }

    onCancel(): void {
        this.router.navigate([`/${this.pathHome}`]);
    }

    private markFormGroupTouched(formGroup: FormGroup): void {
        Object.values(formGroup.controls).forEach(control => {
            control.markAsTouched();
            if ((control as any).controls) {
                this.markFormGroupTouched(control as FormGroup);
            }
        });
    }

    get titolo() { return this.documentoForm.get('titolo'); }
    get descrizione() { return this.documentoForm.get('descrizione'); }
    get autore() { return this.documentoForm.get('autore'); }
    get categoria() { return this.documentoForm.get('categoria'); }
    get stato() { return this.documentoForm.get('stato'); }
}
