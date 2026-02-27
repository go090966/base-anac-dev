import { Component, OnInit, OnDestroy, Output, EventEmitter } from '@angular/core';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';
import { ExternalDocumentService } from '../../services/external-document.service';

@Component({
    selector: 'dm-index-selector',
    templateUrl: './index-selector.component.html',
    styleUrls: ['./index-selector.component.scss']
})
export class IndexSelectorComponent implements OnInit, OnDestroy {
    availableIndices: string[] = [];
    selectedIndex = '';
    loading = false;
    error: string | null = null;

    @Output() indexSelected = new EventEmitter<string>();

    private destroy$ = new Subject<void>();

    constructor(private externalDocumentService: ExternalDocumentService) { }

    ngOnInit(): void {
        this.loadIndices();
    }

    ngOnDestroy(): void {
        this.destroy$.next();
        this.destroy$.complete();
    }

    loadIndices(): void {
        this.loading = true;
        this.error = null;
        this.externalDocumentService.getAvailableIndices()
            .pipe(takeUntil(this.destroy$))
            .subscribe({
            next: (indices) => {
                this.availableIndices = indices || [];
                this.loading = false;
                if (indices.length > 0 && !this.selectedIndex) {
                    this.selectIndex(indices[0]);
                }
            },
            error: (err) => {
                this.error = err?.error?.message || err?.message || 'Errore nel caricamento degli indici.';
                this.loading = false;
            }
        });
    }

    selectIndex(index: string): void {
        this.selectedIndex = index;
        this.indexSelected.emit(this.selectedIndex);
    }

    refreshIndices(): void {
        this.loadIndices();
    }
}
