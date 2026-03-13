import { Component, OnInit, OnDestroy } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Subscription } from 'rxjs';
import { AdministrationStateService } from '../../services/administration-state.service';
import { environment } from '../../../environments/environment';

const RISK_API = (environment as any).riskApiUrl || 'http://localhost:9000/api/risk';

interface RiskAward {
  id: string;
  anno: number;
  importo_lordo?: number;
  importo_base?: number;
  importo_aggiudicazione?: number;
  cig?: string;
  ci_award: number;
  ind_missing_start?: boolean;
  ind_missing_end?: boolean;
  ind_missing_funds?: boolean;
  [key: string]: any;
}

interface RiskAwardsResponse {
  data?: RiskAward[];
  awards?: RiskAward[];
  total?: number;
}

interface RiskStatsResponse {
  total_awards: number;
  awards_with_ci: number;
  mean_ci_award: number;
  median_ci_award: number;
  q1: number;
  q3: number;
  pct_no_open: number;
  pct_direct: number;
  pct_single_bid: number;
  pct_re_winner: number;
  pct_missing_start: number;
  pct_missing_end: number;
  pct_missing_funds: number;
  pct_anomalous_no_open: number;
  pct_anomalous_direct: number;
  pct_meat: number;
  pct_np_invited_low: number;
  pct_sub_request: number;
  min_anno: number;
  max_anno: number;
  [key: string]: any;
}

interface Authority {
  codice_fiscale_sa: string;
  denominazione_sa?: string;
  num_awards: number;
  ci_authority: number;
  tipo_sa?: string;
  regione_sa?: string;
}

interface Contractor {
  codice_fiscale_vincitore: string;
  ragione_sociale?: string;
  num_awards: number;
  ci_contractor: number;
  regione_vincitore?: string;
}

interface RegionData {
  regione: string;
  num_sa?: number;
  num_oe?: number;
  num_awards: number;
  ci_mean: number;
}

@Component({
  selector: 'dm-risk-indicators',
  template: `
    <div class="risk-indicators-container">
      <div class="stats-header">
        <h1>Indicatori di Rischio Corruttivo</h1>
        <p class="subtitle">Analisi dei dati ANAC utilizzando il quaderno UIF 23/2024</p>
        <div *ngIf="selectedAdministrationName" class="active-filter-badge">
          <i class="fas fa-filter"></i>
          Filtro attivo: {{ selectedAdministrationName }}
        </div>
      </div>

      <!-- Loading and error states -->
      <div *ngIf="loading" class="alert alert-info">
        <i class="fas fa-spinner fa-spin"></i> Caricamento dati...
      </div>
      <div *ngIf="error" class="alert alert-danger">
        <i class="fas fa-exclamation-triangle"></i> {{ error }}
      </div>

      <!-- Stats section -->
      <div *ngIf="stats && !loading" class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">Totale Award</div>
          <div class="stat-value">{{ stats.total_awards | number }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Awards con CI</div>
          <div class="stat-value">{{ stats.awards_with_ci | number }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Media CI</div>
          <div class="stat-value">{{ stats.mean_ci_award | number: '1.2-4' }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Mediana CI</div>
          <div class="stat-value">{{ stats.median_ci_award | number: '1.2-4' }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Periodo</div>
          <div class="stat-value">{{ stats.min_anno }} - {{ stats.max_anno }}</div>
        </div>
      </div>

      <!-- Binary Indicators -->
      <div *ngIf="stats && !loading" class="indicators-section">
        <h2 (click)="indicatorsAccordionOpen = !indicatorsAccordionOpen" style="cursor: pointer;">
          <i class="fas fa-chart-bar"></i> Indicatori Binari di Rischio
          <i [ngClass]="indicatorsAccordionOpen ? 'fas fa-chevron-up' : 'fas fa-chevron-down'" style="float: right; font-size: 1rem;"></i>
        </h2>
        
        <!-- Accordion content with descriptions -->
        <div *ngIf="indicatorsAccordionOpen" class="accordion-content">
          <div class="info-panel">
            <h3>Descrizione degli Indicatori</h3>
            <dl class="indicator-descriptions">
              <dt><i class="fas fa-lock"></i> Procedure non aperte</dt>
              <dd>Percentuale di appalti aggiudicati tramite procedure negoziate o ristrette anziché aperte. Le procedure non aperte limitano la concorrenza e possono favorire specifici operatori.</dd>
              
              <dt><i class="fas fa-handshake"></i> Affidamenti diretti</dt>
              <dd>Quota di contratti assegnati direttamente a un fornitore senza gara competitiva. Gli affidamenti diretti, se non giustificati, possono indicare favoritismi.</dd>
              
              <dt><i class="fas fa-user"></i> Offerta unica</dt>
              <dd>Gare in cui è stata presentata una sola offerta. Può indicare barriere all'ingresso, scarsa attrattività della gara o coordinamento anticoncorrenziale.</dd>
              
              <dt><i class="fas fa-redo"></i> Vincitore ricorrente</dt>
              <dd>Operatori economici che vincono ripetutamente appalti della stessa stazione appaltante, possibile segnale di relazioni preferenziali.</dd>
              
              <dt><i class="fas fa-calendar-times"></i> Mancata data inizio</dt>
              <dd>Assenza della data di inizio effettivo dei lavori/servizi. La mancata registrazione può indicare scarsa trasparenza o difficoltà nell'esecuzione.</dd>
              
              <dt><i class="fas fa-calendar-check"></i> Mancata data fine</dt>
              <dd>Assenza della data di conclusione dell'appalto. Può segnalare ritardi, proroghe non documentate o problemi amministrativi.</dd>
              
              <dt><i class="fas fa-euro-sign"></i> Fondi mancanti</dt>
              <dd>Appalti per cui non sono specificatele fonti di finanziamento. La mancanza di tracciabilità delle risorse può nascondere irregolarità.</dd>
              
              <dt><i class="fas fa-exclamation-triangle"></i> Anomalie procedure non aperte</dt>
              <dd>Procedure negoziate/ristrette con caratteristiche anomale (es. tempi ridotti, requisiti restrittivi). Segnala possibili tentativi di limitare ulteriormente la concorrenza.</dd>
              
              <dt><i class="fas fa-exclamation-circle"></i> Anomalie affidamenti diretti</dt>
              <dd>Affidamenti diretti con importi o frequenze anomale rispetto alla norma. Può indicare abuso di questa procedura semplificata.</dd>
              
              <dt><i class="fas fa-balance-scale"></i> Criterio OEPV (Offerta Economicamente Più Vantaggiosa)</dt>
              <dd>Appalti aggiudicati con criterio qualità-prezzo anziché solo minor prezzo. L'OEPV offre più discrezionalità valutativa, richiedendo maggiore attenzione.</dd>
              
              <dt><i class="fas fa-users"></i> Inviti insufficienti</dt>
              <dd>Procedure negoziate con un numero di inviti inferiore al minimo raccomandato. Riduce la concorrenza e può favorire operatori predeterminati.</dd>
              
              <dt><i class="fas fa-hard-hat"></i> Richiesta subappalto</dt>
              <dd>Appalti in cui è previsto o richiesto il subappalto. Il subappalto può frammentare responsabilità e rendere meno trasparente l'esecuzione contrattuale.</dd>
            </dl>
          </div>
        </div>

        <div class="indicators-grid">
          <div class="indicator-card">
            <div class="indicator-label">Procedure non aperte</div>
            <div class="indicator-value">{{ (stats.pct_no_open * 100) | number: '1.1-1' }}%</div>
          </div>
          <div class="indicator-card">
            <div class="indicator-label">Affidamenti diretti</div>
            <div class="indicator-value">{{ (stats.pct_direct * 100) | number: '1.1-1' }}%</div>
          </div>
          <div class="indicator-card">
            <div class="indicator-label">Offerta unica</div>
            <div class="indicator-value">{{ (stats.pct_single_bid * 100) | number: '1.1-1' }}%</div>
          </div>
          <div class="indicator-card">
            <div class="indicator-label">Vincitore ricorrente</div>
            <div class="indicator-value">{{ (stats.pct_re_winner * 100) | number: '1.1-1' }}%</div>
          </div>
          <div class="indicator-card">
            <div class="indicator-label">Mancata data inizio</div>
            <div class="indicator-value">{{ (stats.pct_missing_start * 100) | number: '1.1-1' }}%</div>
          </div>
          <div class="indicator-card">
            <div class="indicator-label">Mancata data fine</div>
            <div class="indicator-value">{{ (stats.pct_missing_end * 100) | number: '1.1-1' }}%</div>
          </div>
          <div class="indicator-card">
            <div class="indicator-label">Fondi mancanti</div>
            <div class="indicator-value">{{ (stats.pct_missing_funds * 100) | number: '1.1-1' }}%</div>
          </div>
          <div class="indicator-card">
            <div class="indicator-label">Anomalie procedure non aperte</div>
            <div class="indicator-value">{{ (stats.pct_anomalous_no_open * 100) | number: '1.1-1' }}%</div>
          </div>
          <div class="indicator-card">
            <div class="indicator-label">Anomalie affidamenti diretti</div>
            <div class="indicator-value">{{ (stats.pct_anomalous_direct * 100) | number: '1.1-1' }}%</div>
          </div>
          <div class="indicator-card">
            <div class="indicator-label">Criterio OEPV</div>
            <div class="indicator-value">{{ stats.pct_meat ? ((stats.pct_meat * 100) | number: '1.1-1') + '%' : 'N/D' }}</div>
          </div>
          <div class="indicator-card">
            <div class="indicator-label">Inviti insufficienti</div>
            <div class="indicator-value">{{ (stats.pct_np_invited_low * 100) | number: '1.1-1' }}%</div>
          </div>
          <div class="indicator-card">
            <div class="indicator-label">Richiesta subappalto</div>
            <div class="indicator-value">{{ (stats.pct_sub_request * 100) | number: '1.1-1' }}%</div>
          </div>
        </div>
      </div>

      <!-- Top Authorities -->
      <div *ngIf="topAuthorities.length > 0 && !loading" class="ranking-section">
        <h2><i class="fas fa-building"></i> Top 10 Stazioni Appaltanti a Rischio</h2>
        <table class="ranking-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Codice Fiscale</th>
              <th>Denominazione</th>
              <th>Tipo</th>
              <th>Regione</th>
              <th>N. Appalti</th>
              <th>CI Authority</th>
            </tr>
          </thead>
          <tbody>
            <tr *ngFor="let auth of topAuthorities; let i = index">
              <td>{{ i + 1 }}</td>
              <td><code>{{ auth.codice_fiscale_sa }}</code></td>
              <td>{{ auth.denominazione_sa || 'N/D' }}</td>
              <td>{{ auth.tipo_sa || 'N/D' }}</td>
              <td>{{ auth.regione_sa || 'N/D' }}</td>
              <td>{{ auth.num_awards | number }}</td>
              <td>
                <span [ngClass]="{
                  'risk-high': auth.ci_authority > 0.7,
                  'risk-medium': auth.ci_authority > 0.4 && auth.ci_authority <= 0.7,
                  'risk-low': auth.ci_authority <= 0.4
                }">
                  {{ auth.ci_authority | number: '1.3-3' }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Awards Table -->
      <div *ngIf="awards.length > 0 && !loading" class="awards-section">
        <h2 (click)="awardsAccordionOpen = !awardsAccordionOpen" style="cursor: pointer;">
          <i class="fas fa-file-contract"></i> Dettaglio Award
          <i [ngClass]="awardsAccordionOpen ? 'fas fa-chevron-up' : 'fas fa-chevron-down'" style="float: right; font-size: 0.9rem;"></i>
        </h2>
        
        <!-- Accordion content with description -->
        <div *ngIf="awardsAccordionOpen" class="accordion-content accordion-mini">
          <p style="margin: 0; color: #555; font-size: 0.9rem;">
            <i class="fas fa-building" style="color: #1a73e8; margin-right: 0.5rem;"></i>
            <strong>Appalti della PA selezionata:</strong> 
            <span *ngIf="selectedAdministrationName">{{ selectedAdministrationName }}</span>
            <span *ngIf="!selectedAdministrationName">Tutti gli appalti (nessun filtro PA attivo)</span><br/>
            Questa tabella mostra gli appalti con il relativo Indice di Corruzione (CI Award), ordinati per anno. 
            Il CI è un valore da 0.0 (basso rischio) a 1.0 (alto rischio) calcolato dalla combinazione dei 12 indicatori binari di rischio.
          </p>
        </div>
        
        <p class="info-text">
          <i class="fas fa-info-circle"></i>
          Visualizzati {{ awards.length }} appalti (escluisi record con dati essenziali mancanti)
        </p>
        <table class="awards-table">
          <thead>
            <tr>
              <th (click)="sortAwardsBy('anno')" style="cursor: pointer;">
                Anno 
                <i class="fas fa-sort-down"></i>
              </th>
              <th>Importo</th>
              <th>CI Award</th>
              <th>Azioni</th>
            </tr>
          </thead>
          <tbody>
            <tr *ngFor="let award of awards">
              <td>{{ award.anno }}</td>
              <td>{{ award.importo_lordo | number }}</td>
              <td>
                <span [ngClass]="{
                  'risk-high': award.ci_award > 0.7,
                  'risk-medium': award.ci_award > 0.4 && award.ci_award <= 0.7,
                  'risk-low': award.ci_award <= 0.4
                }">
                  {{ award.ci_award | number: '1.2-4' }}
                </span>
              </td>
              <td>
                <button class="btn-sm btn-info" (click)="viewAwardDetail(award)">Dettagli</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Charts section -->
      <div class="charts-section">
        <h3 (click)="chartsAccordionOpen = !chartsAccordionOpen" style="cursor: pointer;">
            <i class="fas fa-chart-bar"></i> Distribuzione Percentuale Indicatori di Rischio
            <i [ngClass]="chartsAccordionOpen ? 'fas fa-chevron-up' : 'fas fa-chevron-down'" style="float: right; font-size: 0.9rem;"></i>
          </h3>
          
          <!-- Accordion content with descriptions -->
          <div *ngIf="chartsAccordionOpen" class="accordion-content accordion-mini">
            <dl class="indicator-descriptions-mini">
              <dt><i class="fas fa-lock"></i> Procedure non aperte</dt>
              <dd>Percentuale di appalti aggiudicati tramite procedure negoziate o ristrette anziché aperte.</dd>
              
              <dt><i class="fas fa-handshake"></i> Affidamenti diretti</dt>
              <dd>Quota di contratti assegnati direttamente senza gara competitiva.</dd>
              
              <dt><i class="fas fa-user"></i> Offerta unica</dt>
              <dd>Gare in cui è stata presentata una sola offerta.</dd>
              
              <dt><i class="fas fa-redo"></i> Vincitore ricorrente</dt>
              <dd>Percentuale di operatori che vincono ripetutamente appalti della stessa stazione appaltante.</dd>
              
              <dt><i class="fas fa-euro-sign"></i> Fondi mancanti</dt>
              <dd>Appalti per cui non sono specificate le fonti di finanziamento.</dd>
              
              <dt><i class="fas fa-exclamation-triangle"></i> Anomalie non aperte</dt>
              <dd>Procedure negoziate/ristrette con caratteristiche anomale (tempi ridotti, requisiti restrittivi).</dd>
            </dl>
          </div>

      <!-- Charts section -->
      <div *ngIf="!loading && stats" class="charts-section">
        <h2><i class="fas fa-chart-line"></i> Visualizzazioni</h2>
        
        <!-- Distribuzione Indicatori -->
        <div class="chart-container">
          <h3>Distribuzione Percentuale Indicatori di Rischio</h3>
          <div class="bar-chart">
            <div class="bar-item">
              <div class="bar-label">Procedure non aperte</div>
              <div class="bar-wrapper">
                <div class="bar-fill" [style.width.%]="stats.pct_no_open * 100"></div>
                <span class="bar-value">{{ (stats.pct_no_open * 100) | number: '1.1-1' }}%</span>
              </div>
            </div>
            <div class="bar-item">
              <div class="bar-label">Affidamenti diretti</div>
              <div class="bar-wrapper">
                <div class="bar-fill" [style.width.%]="stats.pct_direct * 100"></div>
                <span class="bar-value">{{ (stats.pct_direct * 100) | number: '1.1-1' }}%</span>
              </div>
            </div>
            <div class="bar-item">
              <div class="bar-label">Offerta unica</div>
              <div class="bar-wrapper">
                <div class="bar-fill" [style.width.%]="stats.pct_single_bid * 100"></div>
                <span class="bar-value">{{ (stats.pct_single_bid * 100) | number: '1.1-1' }}%</span>
              </div>
            </div>
            <div class="bar-item">
              <div class="bar-label">Vincitore ricorrente</div>
              <div class="bar-wrapper">
                <div class="bar-fill" [style.width.%]="stats.pct_re_winner * 100"></div>
                <span class="bar-value">{{ (stats.pct_re_winner * 100) | number: '1.1-1' }}%</span>
              </div>
            </div>
            <div class="bar-item">
              <div class="bar-label">Fondi mancanti</div>
              <div class="bar-wrapper">
                <div class="bar-fill" [style.width.%]="stats.pct_missing_funds * 100"></div>
                <span class="bar-value">{{ (stats.pct_missing_funds * 100) | number: '1.1-1' }}%</span>
              </div>
            </div>
            <div class="bar-item">
              <div class="bar-label">Anomalie non aperte</div>
              <div class="bar-wrapper">
                <div class="bar-fill" [style.width.%]="stats.pct_anomalous_no_open * 100"></div>
                <span class="bar-value">{{ (stats.pct_anomalous_no_open * 100) | number: '1.1-1' }}%</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Distribuzione CI Award -->
        <div class="chart-container">
          <h3 (click)="ciDistributionAccordionOpen = !ciDistributionAccordionOpen" style="cursor: pointer;">
            <i class="fas fa-chart-area"></i> Distribuzione Indice Corruttivo (CI Award)
            <i [ngClass]="ciDistributionAccordionOpen ? 'fas fa-chevron-up' : 'fas fa-chevron-down'" style="float: right; font-size: 0.9rem;"></i>
          </h3>
          
          <!-- Accordion content with description -->
          <div *ngIf="ciDistributionAccordionOpen" class="accordion-content accordion-mini">
            <p style="margin: 0; color: #555; font-size: 0.9rem;">
              <i class="fas fa-chart-line" style="color: #1a73e8; margin-right: 0.5rem;"></i>
              <strong>Distribuzione statistica dell'Indice Corruttivo:</strong> 
              Questa visualizzazione mostra la distribuzione dei valori di CI Award attraverso i quartili e le misure di tendenza centrale (mediana e media). 
              Permette di valutare la concentrazione del rischio corruttivo negli appalti della PA selezionata.
            </p>
          </div>
          
          <div class="distribution-chart">
            <div class="dist-item">
              <div class="dist-label">Minimo</div>
              <div class="dist-value">0.00</div>
            </div>
            <div class="dist-item">
              <div class="dist-label">25° percentile (Q1)</div>
              <div class="dist-value">{{ stats.q1 | number: '1.2-4' }}</div>
            </div>
            <div class="dist-item highlight">
              <div class="dist-label">Mediana</div>
              <div class="dist-value">{{ stats.median_ci_award | number: '1.2-4' }}</div>
            </div>
            <div class="dist-item highlight">
              <div class="dist-label">Media</div>
              <div class="dist-value">{{ stats.mean_ci_award | number: '1.2-4' }}</div>
            </div>
            <div class="dist-item">
              <div class="dist-label">75° percentile (Q3)</div>
              <div class="dist-value">{{ stats.q3 | number: '1.2-4' }}</div>
            </div>
            <div class="dist-item">
              <div class="dist-label">Massimo</div>
              <div class="dist-value">1.00</div>
            </div>
          </div>
          <div class="boxplot-visual">
            <div class="boxplot-line" [style.left.%]="0"></div>
            <div class="boxplot-box" [style.left.%]="stats.q1 * 100" [style.width.%]="(stats.q3 - stats.q1) * 100">
              <div class="boxplot-median" [style.left.%]="((stats.median_ci_award - stats.q1) / (stats.q3 - stats.q1)) * 100"></div>
            </div>
            <div class="boxplot-line" [style.left.%]="100"></div>
          </div>
        </div>
      </div>

      <!-- API Health status -->
      <div class="api-status">
        <small>
          <i [ngClass]="{
            'fas fa-check-circle': apiHealthy,
            'fas fa-times-circle': !apiHealthy
          }"></i>
          API Elysia: {{ apiHealthy ? 'Connessa' : 'Non disponibile' }}
        </small>
      </div>
    </div>
  `,
  styles: [`
    .risk-indicators-container {
      padding: 2rem;
      max-width: 1200px;
      margin: 0 auto;
    }

    .stats-header {
      margin-bottom: 2rem;
      text-align: center;
    }

    .stats-header h1 {
      font-size: 2rem;
      font-weight: 600;
      color: #333;
      margin-bottom: 0.5rem;
    }

    .subtitle {
      color: #666;
      font-size: 0.95rem;
    }

    .active-filter-badge {
      margin: 0.8rem auto 0;
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      padding: 0.45rem 0.8rem;
      border-radius: 999px;
      background: #e8f2ff;
      color: #0b4ea2;
      border: 1px solid #b8d4ff;
      font-size: 0.88rem;
      font-weight: 600;
    }

    .alert {
      padding: 1rem;
      border-radius: 0.5rem;
      margin-bottom: 1.5rem;
    }

    .alert-info {
      background-color: #d1ecf1;
      color: #0c5460;
      border: 1px solid #bee5eb;
    }

    .alert-danger {
      background-color: #f8d7da;
      color: #721c24;
      border: 1px solid #f5c6cb;
    }

    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 1rem;
      margin-bottom: 2rem;
    }

    .stat-card {
      background: white;
      border: 1px solid #e0e0e0;
      border-radius: 0.5rem;
      padding: 1.5rem;
      text-align: center;
      box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }

    .stat-label {
      font-size: 0.85rem;
      color: #666;
      margin-bottom: 0.5rem;
      text-transform: uppercase;
    }

    .stat-value {
      font-size: 1.8rem;
      font-weight: 600;
      color: #1a73e8;
    }

    .indicators-section, .ranking-section {
      background: white;
      border-radius: 0.5rem;
      padding: 1.5rem;
      box-shadow: 0 1px 3px rgba(0,0,0,0.1);
      margin-bottom: 2rem;
    }

    .indicators-section h2, .ranking-section h2 {
      font-size: 1.3rem;
      margin-bottom: 1.2rem;
      color: #333;
      display: flex;
      align-items: center;
      gap: 0.5rem;
    }

    .indicators-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 1rem;
    }

    .indicator-card {
      background: #f8f9fa;
      border: 1px solid #e0e0e0;
      border-radius: 0.4rem;
      padding: 1rem;
      text-align: center;
    }

    .indicator-label {
      font-size: 0.8rem;
      color: #555;
      margin-bottom: 0.5rem;
      line-height: 1.3;
    }

    .indicator-value {
      font-size: 1.5rem;
      font-weight: 600;
      color: #d32f2f;
    }

    .ranking-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.9rem;
    }

    .ranking-table th {
      background-color: #f5f5f5;
      padding: 0.7rem;
      text-align: left;
      font-weight: 600;
      border-bottom: 2px solid #ddd;
      font-size: 0.85rem;
    }

    .ranking-table td {
      padding: 0.7rem;
      border-bottom: 1px solid #eee;
    }

    .ranking-table tbody tr:hover {
      background-color: #f9f9f9;
    }

    .ranking-table code {
      background: #f0f0f0;
      padding: 0.2rem 0.4rem;
      border-radius: 0.3rem;
      font-size: 0.85rem;
    }

    .stat-value {
      font-size: 1.8rem;
      font-weight: 600;
      color: #1a73e8;
    }

    .awards-section {
      background: white;
      border-radius: 0.5rem;
      padding: 1.5rem;
      box-shadow: 0 1px 3px rgba(0,0,0,0.1);
      margin-bottom: 2rem;
    }

    .awards-section h2 {
      font-size: 1.3rem;
      margin-bottom: 1rem;
      color: #333;
    }

    .awards-table {
      width: 100%;
      border-collapse: collapse;
    }

    .awards-table th {
      background-color: #f5f5f5;
      padding: 0.75rem;
      text-align: left;
      font-weight: 600;
      border-bottom: 2px solid #ddd;
    }

    .awards-table td {
      padding: 0.75rem;
      border-bottom: 1px solid #eee;
    }

    .awards-table tbody tr:hover {
      background-color: #f9f9f9;
    }

    .risk-high {
      color: #d32f2f;
      font-weight: 600;
    }

    .risk-medium {
      color: #f57c00;
      font-weight: 600;
    }

    .risk-low {
      color: #388e3c;
      font-weight: 600;
    }

    .btn-sm {
      padding: 0.35rem 0.7rem;
      font-size: 0.8rem;
      border-radius: 0.3rem;
      border: 1px solid #ddd;
      cursor: pointer;
      background: white;
      transition: all 0.2s;
    }

    .btn-info {
      color: #1a73e8;
      border-color: #1a73e8;
    }

    .btn-info:hover {
      background-color: #f0f8ff;
    }

    .charts-section {
      background: white;
      border-radius: 0.5rem;
      padding: 1.5rem;
      box-shadow: 0 1px 3px rgba(0,0,0,0.1);
      margin-bottom: 2rem;
    }

    .charts-section h2 {
      font-size: 1.3rem;
      margin-bottom: 1rem;
      color: #333;
    }

    .info-text {
      color: #666;
      font-size: 0.9rem;
    }

    .api-status {
      text-align: center;
      color: #999;
      padding-top: 1rem;
      border-top: 1px solid #eee;
      margin-top: 2rem;
    }

    .api-status small {
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
    }

    .api-status i {
      font-size: 0.9rem;
    }

    /* Accordion styles */
    .accordion-content {
      margin-top: 1rem;
      animation: slideDown 0.3s ease-out;
    }

    @keyframes slideDown {
      from {
        opacity: 0;
        max-height: 0;
      }
      to {
        opacity: 1;
        max-height: 2000px;
      }
    }

    .info-panel {
      background: #f8f9fa;
      border-left: 4px solid #1a73e8;
      padding: 1.5rem;
      margin-bottom: 1.5rem;
      border-radius: 0.3rem;
    }

    .info-panel h3 {
      font-size: 1.1rem;
      margin-bottom: 1rem;
      color: #1a73e8;
    }

    .indicator-descriptions {
      display: grid;
      grid-template-columns: 1fr;
      gap: 1rem;
    }

    .indicator-descriptions dt {
      font-weight: 600;
      color: #333;
      margin-bottom: 0.3rem;
      display: flex;
      align-items: center;
      gap: 0.5rem;
    }

    .indicator-descriptions dt i {
      color: #1a73e8;
      width: 20px;
    }

    .indicator-descriptions dd {
      margin: 0 0 0 1.8rem;
      color: #555;
      font-size: 0.9rem;
      line-height: 1.5;
      padding-bottom: 0.8rem;
      border-bottom: 1px solid #e0e0e0;
    }

    .indicator-descriptions dd:last-child {
      border-bottom: none;
    }

    /* Mini accordion for charts */
    .accordion-content.accordion-mini {
      margin-bottom: 1.5rem;
      padding: 1rem;
      background: #f8f9fa;
      border-left: 3px solid #1a73e8;
      border-radius: 0.3rem;
    }

    .indicator-descriptions-mini {
      display: grid;
      grid-template-columns: 1fr;
      gap: 0.8rem;
      margin: 0;
    }

    .indicator-descriptions-mini dt {
      font-weight: 600;
      color: #333;
      margin: 0;
      display: flex;
      align-items: center;
      gap: 0.5rem;
      font-size: 0.9rem;
    }

    .indicator-descriptions-mini dt i {
      color: #1a73e8;
      width: 16px;
    }

    .indicator-descriptions-mini dd {
      margin: 0 0 0 1.6rem;
      color: #555;
      font-size: 0.85rem;
      line-height: 1.4;
      padding-bottom: 0;
      border-bottom: none;
    }

    .indicator-descriptions-mini dd:last-child {
      padding-bottom: 0;
    }

    /* Chart styles */
    .chart-container {
      margin-bottom: 2.5rem;
      padding-bottom: 2rem;
      border-bottom: 1px solid #eee;
    }

    .chart-container:last-child {
      border-bottom: none;
    }

    .chart-container h3 {
      font-size: 1.1rem;
      margin-bottom: 1.5rem;
      color: #444;
      font-weight: 600;
    }

    .bar-chart {
      display: flex;
      flex-direction: column;
      gap: 1rem;
    }

    .bar-item {
      display: grid;
      grid-template-columns: 200px 1fr;
      gap: 1rem;
      align-items: center;
    }

    .bar-label {
      font-size: 0.9rem;
      color: #555;
      text-align: right;
      padding-right: 0.5rem;
    }

    .bar-wrapper {
      position: relative;
      background: #f0f0f0;
      border-radius: 4px;
      height: 32px;
      overflow: visible;
    }

    .bar-fill {
      height: 100%;
      background: linear-gradient(90deg, #1a73e8, #4a90e2);
      border-radius: 4px;
      transition: width 0.6s ease-out;
      box-shadow: 0 2px 4px rgba(26, 115, 232, 0.3);
    }

    .bar-fill.regional {
      background: linear-gradient(90deg, #d32f2f, #f44336);
      box-shadow: 0 2px 4px rgba(211, 47, 47, 0.3);
    }

    .bar-value {
      position: absolute;
      right: 8px;
      top: 50%;
      transform: translateY(-50%);
      font-size: 0.85rem;
      font-weight: 600;
      color: #333;
      background: rgba(255, 255, 255, 0.9);
      padding: 0.2rem 0.5rem;
      border-radius: 3px;
    }

    .distribution-chart {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      gap: 1rem;
      margin-bottom: 2rem;
    }

    .dist-item {
      text-align: center;
      padding: 1rem;
      background: #f8f9fa;
      border-radius: 0.4rem;
      border: 1px solid #e0e0e0;
    }

    .dist-item.highlight {
      background: #e3f2fd;
      border-color: #1a73e8;
    }

    .dist-label {
      font-size: 0.8rem;
      color: #666;
      margin-bottom: 0.5rem;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    .dist-value {
      font-size: 1.4rem;
      font-weight: 600;
      color: #1a73e8;
    }

    .boxplot-visual {
      position: relative;
      height: 60px;
      margin: 2rem 1rem 1rem;
      background: linear-gradient(to bottom, transparent 44%, #ddd 44%, #ddd 56%, transparent 56%);
    }

    .boxplot-line {
      position: absolute;
      width: 2px;
      height: 40px;
      top: 10px;
      background: #666;
    }

    .boxplot-box {
      position: absolute;
      height: 40px;
      top: 10px;
      background: rgba(26, 115, 232, 0.3);
      border: 2px solid #1a73e8;
      border-radius: 4px;
    }

    .boxplot-median {
      position: absolute;
      width: 3px;
      height: 100%;
      background: #d32f2f;
      top: 0;
    }
  `]
})
export class RiskIndicatorsComponent implements OnInit, OnDestroy {
  loading = true;
  error = '';
  apiHealthy = false;
  selectedAdministrationName = '';
  selectedAdministrationCf: string | null = null;

  stats?: RiskStatsResponse;
  awards: RiskAward[] = [];
  topAuthorities: Authority[] = [];
  topContractors: Contractor[] = [];
  regionsSA: RegionData[] = [];
  regionsOE: RegionData[] = [];

  // Accordion state
  indicatorsAccordionOpen = false;
  chartsAccordionOpen = false;
  ciDistributionAccordionOpen = false;
  awardsAccordionOpen = false;

  private subs: Subscription[] = [];

  constructor(
    private http: HttpClient,
    private administrationStateService: AdministrationStateService
  ) {}

  ngOnInit(): void {
    const adminSub = this.administrationStateService.selectedAdministration$.subscribe(pa => {
      this.selectedAdministrationName = pa?.name || '';
      this.selectedAdministrationCf = pa?.cf || null;
      this.loadData();
    });
    this.subs.push(adminSub);
  }

  ngOnDestroy(): void {
    this.subs.forEach(sub => sub.unsubscribe());
  }

  private loadData(): void {
    this.loading = true;
    this.error = '';

    const querySuffix = this.selectedAdministrationCf
      ? `?codice_fiscale_sa=${encodeURIComponent(this.selectedAdministrationCf)}`
      : '';

    // Check health first via proxy
    const healthSub = this.http.get<any>(`${RISK_API}/health`).subscribe({
      next: (response) => {
        console.log('Elysia API health:', response);
        this.apiHealthy = response.status === 'ok';
      },
      error: (err) => {
        console.warn('Elysia API not available:', err);
        this.apiHealthy = false;
        this.error = 'API Elysia non disponibile. Assicurati che il servizio elysia-dev sia in esecuzione.';
        this.loading = false;
      }
    });
    this.subs.push(healthSub);

    // Load stats via proxy
    const statsSub = this.http.get<RiskStatsResponse>(`${RISK_API}/stats${querySuffix}`).subscribe({
      next: (data) => {
        this.stats = data;
        console.log('Risk stats loaded:', this.stats);
      },
      error: (err) => {
        console.error('Error loading stats:', err);
        this.error = 'Non è stato possibile caricare le statistiche di rischio.';
      }
    });
    this.subs.push(statsSub);

    // Load awards via proxy
    const awardsUrl = querySuffix
      ? `${RISK_API}/awards${querySuffix}&limit=50`
      : `${RISK_API}/awards?limit=50`;

    const awardsSub = this.http.get<RiskAwardsResponse>(awardsUrl).subscribe({
      next: (data) => {
        const list = data.data || data.awards || [];
        // Filtra dati non validi: esclude solo awards completamente invalidi
        const filteredList = list.filter(a => {
          // Accetta se ha anno e ci_award validi
          return (a.anno && a.ci_award !== null && a.ci_award !== undefined);
        });
        this.awards = filteredList.map(a => ({
          ...a,
          id: a.id || a.cig || '',
          importo_lordo: a.importo_lordo ?? a.importo_aggiudicazione ?? a.importo_base ?? 0
        })).sort((a, b) => b.anno - a.anno); // Ordina per anno decrescente
        console.log('Awards loaded:', this.awards.length, '(filtered from', list.length, ')');
        this.loading = false;
      },
      error: (err) => {
        console.error('Error loading awards:', err);
        if (!this.error) {
          this.error = 'Non è stato possibile caricare i dati degli appalti.';
        }
        this.loading = false;
      }
    });
    this.subs.push(awardsSub);

    // Load top authorities (only if no PA filter is active)
    if (!this.selectedAdministrationCf) {
      const authSub = this.http.get<any>(`${RISK_API}/authorities?limit=10`).subscribe({
        next: (response) => {
          this.topAuthorities = response.data || [];
          console.log('Top authorities loaded:', this.topAuthorities.length);
        },
        error: (err) => {
          console.error('Error loading authorities:', err);
        }
      });
      this.subs.push(authSub);
    } else {
      this.topAuthorities = [];
    }

    // Load top contractors
    const contrSub = this.http.get<any>(`${RISK_API}/contractors?limit=10`).subscribe({
      next: (response) => {
        this.topContractors = response.data || [];
        console.log('Top contractors loaded:', this.topContractors.length);
      },
      error: (err) => {
        console.error('Error loading contractors:', err);
      }
    });
    this.subs.push(contrSub);

    // Load regional data
    const regionsSub = this.http.get<any>(`${RISK_API}/regions`).subscribe({
      next: (response) => {
        this.regionsSA = (response.sa || []).sort((a: RegionData, b: RegionData) => b.ci_mean - a.ci_mean);
        this.regionsOE = (response.oe || []).sort((a: RegionData, b: RegionData) => b.ci_mean - a.ci_mean);
        console.log('Regions loaded - SA:', this.regionsSA.length, 'OE:', this.regionsOE.length);
      },
      error: (err) => {
        console.error('Error loading regions:', err);
      }
    });
    this.subs.push(regionsSub);
  }

  sortAwardsBy(field: string): void {
    if (field === 'anno') {
      this.awards.sort((a, b) => b.anno - a.anno);
    }
  }

  viewAwardDetail(award: RiskAward): void {
    console.log('Award detail:', award);
    alert(`Dettagli award ${award.id}:\n\nAnno: ${award.anno}\nImporto: ${award.importo_lordo}\nCI: ${award.ci_award}`);
  }
}
