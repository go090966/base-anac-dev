import { Component } from '@angular/core';

@Component({
  selector: 'ui-kit-app-error-boundary',
  template: `
    <div class="error-boundary" *ngIf="hasError">
      <div class="error-container">
        <div class="error-icon">⚠️</div>
        <h2>Si è verificato un errore</h2>
        <p>{{ errorMessage }}</p>
        <button class="btn btn-primary" (click)="reload()">Ricarica</button>
        <button class="btn btn-secondary" (click)="goHome()">Vai alla Home</button>
      </div>
    </div>
    <ng-content *ngIf="!hasError"></ng-content>
  `,
  styles: [`
    .error-boundary {
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      background-color: #f8f9fa;
    }
    .error-container {
      text-align: center;
      padding: 2rem;
      background: white;
      border-radius: 8px;
      box-shadow: 0 2px 10px rgba(0,0,0,0.1);
      max-width: 400px;
    }
    .error-icon {
      font-size: 3rem;
      margin-bottom: 1rem;
    }
    .btn {
      margin: 0.5rem;
      padding: 0.5rem 1rem;
      border: none;
      border-radius: 4px;
      cursor: pointer;
    }
    .btn-primary {
      background-color: #007bff;
      color: white;
    }
    .btn-secondary {
      background-color: #6c757d;
      color: white;
    }
  `]
})
export class ErrorBoundaryComponent {
  hasError = false;
  errorMessage = 'Si è verificato un errore imprevisto. Riprova più tardi.';

  reload(): void {
    window.location.reload();
  }

  goHome(): void {
    window.location.href = '/';
  }
}