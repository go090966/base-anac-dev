import { Component, OnInit, OnDestroy } from '@angular/core';
import { FormBuilder, FormGroup } from '@angular/forms';
import { ActivatedRoute, Router } from '@angular/router';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';
import { ExternalDocumentService, ExternalDocument } from '../../services/external-document.service';

@Component({
    selector: 'dm-external-document-edit',
    templateUrl: './external-document-edit.component.html',
    styleUrls: ['./external-document-edit.component.scss']
})
export class ExternalDocumentEditComponent implements OnInit, OnDestroy {
    documentId: string = '';
    document: ExternalDocument | null = null;
    metadataForm!: FormGroup;
    loading = false;
    saving = false;
    error: string | null = null;
    editableFields: string[] = [];
    displayFields: string[] = [];
    /** Indice Elasticsearch (da query param) per operazioni su indici diversi dal default */
    selectedIndex: string | undefined;

    private destroy$ = new Subject<void>();

    constructor(
        private fb: FormBuilder,
        private externalDocumentService: ExternalDocumentService,
        private route: ActivatedRoute,
        private router: Router
    ) { }

    ngOnInit(): void {
        this.route.queryParams.pipe(takeUntil(this.destroy$)).subscribe(q => {
            this.selectedIndex = q['index'] || undefined;
        });
        this.route.params
            .pipe(takeUntil(this.destroy$))
            .subscribe(params => {
                if (params['id']) {
                    this.documentId = params['id'];
                    this.loadConfiguration();
                    this.loadDocument(this.documentId);
                }
            });
    }

    ngOnDestroy(): void {
        this.destroy$.next();
        this.destroy$.complete();
    }

    loadConfiguration(): void {
        this.externalDocumentService.getEditableFields(this.selectedIndex)
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (fields) => {
                    this.editableFields = fields || [];
                    this.initForm();
                },
                error: (err) => {
                    console.error('Errore caricamento campi modificabili:', err);
                    this.error = 'Errore nel caricamento della configurazione';
                }
            });
        this.externalDocumentService.getDisplayFields(this.selectedIndex)
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (fields) => this.displayFields = fields || [],
                error: (err) => console.error('Errore caricamento display fields:', err)
            });
    }

    loadDocument(id: string): void {
        this.loading = true;
        this.externalDocumentService.getById(id, this.selectedIndex)
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (doc) => {
                    this.document = doc;
                    this.initForm();
                    this.loading = false;
                },
                error: (err) => {
                    this.error = err?.userMessage || err?.message || 'Errore nel caricamento del documento';
                    this.loading = false;
                    console.error(err);
                }
            });
    }

    initForm(): void {
        const formControls: { [key: string]: any } = {};

        this.editableFields.forEach(field => {
            let value = '';
            if (this.document?.fields && this.document.fields[field] != null) {
                const raw = this.document.fields[field];
                value = Array.isArray(raw) ? raw.join(', ') : String(raw);
            }
            formControls[field] = [value];
        });

        this.metadataForm = this.fb.group(formControls);
    }

    onSubmit(): void {
        if (this.metadataForm.invalid) {
            return;
        }

        this.saving = true;
        const metadata = this.metadataForm.value;

        this.externalDocumentService.updateMetadata(this.documentId, metadata, this.selectedIndex)
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: () => {
                    this.saving = false;
                    this.router.navigate(['/external-documents']);
                },
                error: (err) => {
                    this.error = err?.userMessage || err?.message || 'Errore nel salvataggio dei metadati';
                    this.saving = false;
                    console.error(err);
                }
            });
    }

    onCancel(): void {
        this.router.navigate(['/external-documents']);
    }

    getFieldLabel(field: string): string {
        return field
            .replace(/[_.]/g, ' ')
            .replace(/\b\w/g, l => l.toUpperCase());
    }

    /** Valore di un campo del documento per la sezione read-only */
    getDocFieldValue(field: string): any {
        if (!this.document?.fields) { return null; }
        const val = this.document.fields[field];
        if (val == null) { return 'N/A'; }
        if (Array.isArray(val)) { return val.join(', '); }
        return val;
    }
}
