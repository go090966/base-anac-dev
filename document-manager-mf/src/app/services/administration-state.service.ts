import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable } from 'rxjs';
import { Administration } from './transparency.service';

/**
 * Servizio globale per gestire l'amministrazione selezionata dall'utente.
 * Tutti i componenti che necessitano di filtrare per PA devono sottoscrivere
 * selectedAdministration$ e reagire ai cambiamenti.
 */
@Injectable({ providedIn: 'root' })
export class AdministrationStateService {

    private readonly STORAGE_KEY = 'anac_selected_pa';

    // BehaviorSubject per reattività - inizializzato con valore da localStorage
    private selectedAdministrationSubject = new BehaviorSubject<Administration | null>(
        this.loadFromStorage()
    );

    // Observable pubblico per sottoscrizioni
    public selectedAdministration$: Observable<Administration | null> = 
        this.selectedAdministrationSubject.asObservable();

    constructor() {
        console.log('[AdministrationStateService] Inizializzato con PA:', this.currentAdministration?.name || 'Nessuna');
    }

    /**
     * Getter sincrono per accesso immediato al valore corrente
     */
    get currentAdministration(): Administration | null {
        return this.selectedAdministrationSubject.value;
    }

    /**
     * Setter per cambiare l'amministrazione selezionata.
     * Notifica tutti i subscriber e persiste su localStorage.
     */
    setAdministration(admin: Administration | null): void {
        console.log('[AdministrationStateService] Cambio PA:', {
            from: this.currentAdministration?.name || 'Nessuna',
            to: admin?.name || 'Nessuna',
            code: admin?.code,
            cf: admin?.cf
        });

        this.selectedAdministrationSubject.next(admin);
        this.saveToStorage(admin);
    }

    /**
     * Reset della selezione (visualizza tutte le PA)
     */
    clearSelection(): void {
        console.log('[AdministrationStateService] Reset selezione PA');
        this.setAdministration(null);
    }

    /**
     * Verifica se c'è una PA selezionata
     */
    hasSelection(): boolean {
        return this.currentAdministration !== null;
    }

    /**
     * Ottiene il codice fiscale della PA corrente (utile per Elysia)
     */
    getCurrentCF(): string | null {
        return this.currentAdministration?.cf || null;
    }

    /**
     * Ottiene il codice IPA della PA corrente
     */
    getCurrentCode(): string | null {
        return this.currentAdministration?.code || null;
    }

    /**
     * Salva su localStorage per persistenza tra sessioni
     */
    private saveToStorage(admin: Administration | null): void {
        try {
            if (admin) {
                localStorage.setItem(this.STORAGE_KEY, JSON.stringify(admin));
            } else {
                localStorage.removeItem(this.STORAGE_KEY);
            }
        } catch (error) {
            console.error('[AdministrationStateService] Errore salvataggio localStorage:', error);
        }
    }

    /**
     * Carica da localStorage all'avvio
     */
    private loadFromStorage(): Administration | null {
        try {
            const stored = localStorage.getItem(this.STORAGE_KEY);
            if (stored) {
                const admin = JSON.parse(stored);
                console.log('[AdministrationStateService] Caricato da localStorage:', admin.name);
                return admin;
            }
        } catch (error) {
            console.error('[AdministrationStateService] Errore caricamento localStorage:', error);
            localStorage.removeItem(this.STORAGE_KEY);
        }
        return null;
    }
}
