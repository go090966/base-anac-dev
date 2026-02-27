import { Component, OnInit, OnDestroy } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';
import { ExternalDocumentService, ExternalDocument } from '../../services/external-document.service';

@Component({
    selector: 'dm-external-document-detail',
    templateUrl: './external-document-detail.component.html',
    styleUrls: ['./external-document-detail.component.scss']
})
export class ExternalDocumentDetailComponent implements OnInit, OnDestroy {
    documentId = '';
    document: ExternalDocument | null = null;
    loading = false;
    error: string | null = null;
    selectedIndex: string | undefined;
    displayFields: string[] = [];

    private destroy$ = new Subject<void>();

    constructor(
        private externalDocumentService: ExternalDocumentService,
        private route: ActivatedRoute,
        private router: Router
    ) { }

    ngOnInit(): void {
        this.route.queryParams.pipe(takeUntil(this.destroy$)).subscribe(q => {
            this.selectedIndex = q['index'] || undefined;
        });
        this.route.params.pipe(takeUntil(this.destroy$)).subscribe(params => {
            if (params['id']) {
                this.documentId = params['id'];
                this.loadDocument(this.documentId);
                this.loadDisplayFields();
            }
        });
    }

    ngOnDestroy(): void {
        this.destroy$.next();
        this.destroy$.complete();
    }

    loadDocument(id: string): void {
        this.loading = true;
        this.externalDocumentService.getById(id, this.selectedIndex)
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (doc) => {
                    this.document = doc;
                    this.loading = false;
                },
                error: (err) => {
                    this.error = err?.userMessage || err?.message || 'Errore nel caricamento del documento';
                    this.loading = false;
                }
            });
    }

    loadDisplayFields(): void {
        this.externalDocumentService.getDisplayFields(this.selectedIndex)
            .pipe(takeUntil(this.destroy$))
            .subscribe({
                next: (fields) => this.displayFields = fields || [],
                error: () => {}
            });
    }

    get allFields(): string[] {
        if (!this.document?.fields) { return []; }
        return Object.keys(this.document.fields);
    }

    getFieldValue(field: string): any {
        if (!this.document?.fields) { return null; }
        const val = this.document.fields[field];
        if (val == null) { return null; }
        if (Array.isArray(val)) { return val.join(', '); }
        if (typeof val === 'object') { return JSON.stringify(val, null, 2); }
        return val;
    }

    getFieldLabel(field: string): string {
        return field.replace(/[_.]/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    }

    isDisplayField(field: string): boolean {
        return this.displayFields.includes(field);
    }

    isUrl(value: any): boolean {
        if (typeof value !== 'string') { return false; }
        return value.startsWith('http://') || value.startsWith('https://');
    }

    isLongText(value: any): boolean {
        return typeof value === 'string' && value.length > 200;
    }

    goBack(): void {
        this.router.navigate(['/external-documents']);
    }

    goToEdit(): void {
        const queryParams = this.selectedIndex ? { index: this.selectedIndex } : {};
        this.router.navigate(['/external-documents', this.documentId, 'edit'], { queryParams });
    }
}
