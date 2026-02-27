import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { FormsModule, ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatSelectModule } from '@angular/material/select';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatChipInputEvent, MatChipsModule } from '@angular/material/chips';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { CollectionService } from '@core/services/collection.service';

@Component({
  selector: 'app-collection-create',
  standalone: true,
  imports: [
    CommonModule, FormsModule, ReactiveFormsModule,
    MatCardModule, MatInputModule, MatFormFieldModule, MatSelectModule,
    MatButtonModule, MatIconModule, MatChipsModule, MatSnackBarModule,
  ],
  template: `
    <div class="page-container" style="max-width: 700px;">
      <h1>Nuova Collezione</h1>

      <mat-card>
        <mat-card-content>
          <form [formGroup]="form" (ngSubmit)="submit()">
            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Nome</mat-label>
              <input matInput formControlName="name" placeholder="es. Comune di Roma - AT 2024">
            </mat-form-field>

            <mat-form-field appearance="outline" class="full-width">
              <mat-label>URL Root</mat-label>
              <input matInput formControlName="root_url" placeholder="https://www.esempio.it/amministrazione-trasparente/">
            </mat-form-field>

            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Descrizione</mat-label>
              <textarea matInput formControlName="description" rows="3"></textarea>
            </mat-form-field>

            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Fonte</mat-label>
              <mat-select formControlName="source">
                <mat-option value="cdx">CDX (Wayback Machine Archive)</mat-option>
                <mat-option value="live">Live (Sito corrente)</mat-option>
              </mat-select>
            </mat-form-field>

            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Codice PA (IPA)</mat-label>
              <input matInput formControlName="pa_code" placeholder="Opzionale">
            </mat-form-field>

            <h3>Configurazione</h3>
            
            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Tipi di file</mat-label>
              <mat-select formControlName="file_types" multiple>
                <mat-option value="pdf">PDF</mat-option>
                <mat-option value="doc">DOC</mat-option>
                <mat-option value="docx">DOCX</mat-option>
                <mat-option value="xls">XLS</mat-option>
                <mat-option value="xlsx">XLSX</mat-option>
                <mat-option value="csv">CSV</mat-option>
                <mat-option value="xml">XML</mat-option>
                <mat-option value="json">JSON</mat-option>
              </mat-select>
            </mat-form-field>

            <mat-form-field appearance="outline">
              <mat-label>Limite URL</mat-label>
              <input matInput type="number" formControlName="url_limit" min="10" max="10000">
            </mat-form-field>

            <div class="form-actions">
              <button mat-button type="button" routerLink="/collections">Annulla</button>
              <button mat-raised-button color="primary" type="submit" [disabled]="form.invalid || saving">
                {{ saving ? 'Creazione...' : 'Crea Collezione' }}
              </button>
            </div>
          </form>
        </mat-card-content>
      </mat-card>
    </div>
  `,
  styles: [`
    .full-width { width: 100%; }
    .form-actions {
      display: flex;
      justify-content: flex-end;
      gap: 8px;
      margin-top: 16px;
    }
  `],
})
export class CollectionCreateComponent {
  saving = false;
  form: FormGroup;

  constructor(
    private fb: FormBuilder,
    private collectionService: CollectionService,
    private router: Router,
    private snackBar: MatSnackBar,
  ) {
    this.form = this.fb.group({
      name: ['', Validators.required],
      root_url: ['', [Validators.required, Validators.pattern(/^https?:\/\/.+/)]],
      description: [''],
      source: ['cdx', Validators.required],
      pa_code: [''],
      file_types: [['pdf']],
      url_limit: [500],
    });
  }

  submit() {
    if (this.form.invalid) return;
    this.saving = true;

    const v = this.form.value;
    const payload = {
      name: v.name,
      root_url: v.root_url,
      description: v.description,
      source: v.source,
      pa_code: v.pa_code,
      config: {
        file_types: v.file_types,
        scan_mode: 'path',
        url_limit: v.url_limit,
      },
      tags: [],
    };

    this.collectionService.create(payload).subscribe({
      next: (col) => {
        this.snackBar.open('Collezione creata con successo', 'OK', { duration: 3000 });
        this.router.navigate(['/collections', col.id]);
      },
      error: (err) => {
        this.snackBar.open('Errore nella creazione', 'OK', { duration: 5000 });
        this.saving = false;
      },
    });
  }
}
