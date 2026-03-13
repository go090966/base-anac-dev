import { Component, OnInit, OnDestroy, ViewChild, ElementRef } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { AdministrationStateService } from '../../services/administration-state.service';
import { TransparencyService, Administration } from '../../services/transparency.service';
import { Subscription, Subject, of } from 'rxjs';
import { takeUntil, switchMap, debounceTime, distinctUntilChanged, catchError } from 'rxjs/operators';
import { Chart, ChartConfiguration, registerables } from 'chart.js';
Chart.register(...registerables);
import { environment } from '../../../environments/environment';


interface SentimentData {
  avg_tone: number;
  tone_distribution: Record<string, number>;
  top_themes: string[];
  top_keywords: string[];
  coverage_trend: string;
  total_articles: number;
}

interface Article {
  title: string;
  url: string;
  date: string | null;
  source_domain: string;
  source_country: string;
  tone: number;
  themes: string[];
  keywords: string[];
  language: string;
  news_source?: string;  // 'gdelt' | 'newsdata'
}

interface PredictionData {
  predicted_ci: number;
  confidence: number;
  drivers: Record<string, number>;
  interpretation: string;
  warning?: string;
}

interface AiAnalysis {
  codice_fiscale_sa: string;
  pa_name: string;
  timespan: string;
  lines: string[];          // 10 analytical points
  sentiment_verdict: string; // positivo | misto | neutro | critico
  risk_level: string;        // basso | medio | alto | critico
  generated_at: string;
  model_used: string;
}

interface RssArticle {
  url: string;
  title: string;
  author: string;
  date: string;
  description: string;
  snippet: string;
  source_name: string;
  tags: string[];
  keywords_found: string[];
  has_full_text: boolean;
}

interface RssScanStats {
  sources_scanned: number;
  extracted_count: number;
  scan_time_s: number;
  scanned_at: string;
  cached: boolean;
  sources_detail: { name: string; url: string; found: number; error?: string }[];
}

@Component({
  selector: 'app-gdelt-news-monitoring',
  templateUrl: './gdelt-news-monitoring.component.html',
  styleUrls: ['./gdelt-news-monitoring.component.scss']
})
export class GdeltNewsMonitoringComponent implements OnInit, OnDestroy {
  // @ViewChild('timelineCanvas') timelineCanvas?: ElementRef<HTMLCanvasElement>;
  @ViewChild('sentimentCanvas') sentimentCanvas?: ElementRef<HTMLCanvasElement>;
  @ViewChild('toneCanvas') toneCanvas?: ElementRef<HTMLCanvasElement>;

  // State
  selectedPA: string = '';
  selectedPAName: string = '';
  selectedTimespan: string = '90d';
  activeTab: 'sentiment' | 'articles' | 'prediction' = 'sentiment';
  
  // PA Search
  searchQuery = '';
  searchResults: Administration[] = [];
  allPAs: Administration[] = [];
  showResults = false;
  searching = false;
  loadingPAs = false;
  private searchSubject = new Subject<string>();
  
  // Loading states
  // loadingTimeline = false;
  loadingSentiment = false;
  sentimentPhase: 'loading' | 'preliminary' | 'refining' | 'complete' = 'loading';
  loadingArticles = false;
  loadingMoreArticles = false;
  loadingPrediction = false;
  loadingAiAnalysis = false;
  aiAnalysisError: string | null = null;
  loadingRss = false;
  rssError: string | null = null;
  rssScanned = false;
  private _rssPreloading = false; // preload silenzioso, errori non visibili
  rssMaxPerFeed = 15;
  rssDaysBack = 14;

  rssMaxPerFeedOptions = [
    { value: 5,  label: '5 per fonte' },
    { value: 10, label: '10 per fonte' },
    { value: 15, label: '15 per fonte' },
    { value: 20, label: '20 per fonte' },
    { value: 30, label: '30 per fonte' },
  ];
  rssDaysBackOptions = [
    { value: 3,  label: '3 giorni' },
    { value: 7,  label: '7 giorni' },
    { value: 14, label: '14 giorni' },
    { value: 30, label: '30 giorni' },
    { value: 60, label: '60 giorni' },
  ];

  // Pagination
  articlesPage = 1;
  articlesPageSize = 20;
  articlesTotalFound = 0;
  hasMoreArticles = false;
  
  // Data
  // timeline: TimelineEntry[] = [];
  sentiment: SentimentData | null = null;
  articles: Article[] = [];
  prediction: PredictionData | null = null;
  aiAnalysis: AiAnalysis | null = null;
  rssArticles: RssArticle[] = [];
  rssStats: RssScanStats | null = null;
  rssSourceNames = [
    // Reddit Italia (JSON API)
    'Reddit r/italy — corruzione', 'Reddit r/politicaitaliana', 'Reddit r/italy — appalti PA', 'Reddit r/italiadollaro',
    // Google News (dinamico per PA)
    'Google News',
    // Fonti PA / legalità
    'Agenda Digitale PA', 'Forum PA', 'Diritto.it', 'LeggiOggi', 'Openpolis',
    'Sole 24 Ore Norme', 'Sole 24 Ore PA',
    // ANSA
    'ANSA Cronaca', 'ANSA Politica', 'ANSA Economia',
    // Fonti generaliste
    'Il Fatto Quotidiano', 'Open Online',
    'Corriere della Sera', 'Corriere Politica', 'La Repubblica', 'La Repubblica Politica', 'La Repubblica Cronaca',
    'Il Giornale', 'Il Messaggero', 'Libero Quotidiano', 'Il Riformista',
    'Linkiesta', 'Panorama', 'Inside Over', 'Il Sole 24 Ore',
  ];
  
  // Calculated aggregates
  // timelineTotalArticles = 0;
  // timelineAvgTone = 0;
  // timelineCoverageMax = 0;
  
  // Publication state
  showPublishDialog = false;
  publishTypes = ['all', 'sentiment', 'articles', 'prediction'];
  selectedPublishType = 'all';
  publishingPA = false;
  publicationId: string | null = null;
  publicationUrl: string | null = null;
  
  // Cache stats
  cacheStats: any = null;

  // AI Synthesis modal
  showAiModal = false;
  aiLoading = false;
  aiContent = '';
  aiAnalyzingTitle = '';

  private _sentimentArticlesReady = false;
  private _sentimentRssReady = false;
  private destroy$ = new Subject<void>();
  private gdeltBaseUrl = (environment as any).gdeltApiUrl || 'http://localhost:9003/api/news';
  private administrationSubscription?: Subscription;
  
  // Charts
  // timelineChart?: Chart;
  sentimentChart?: Chart;
  toneChart?: Chart;

  timespanOptions = [
    { value: '30d', label: '30 giorni' },
    { value: '90d', label: '90 giorni' },
    { value: '180d', label: '6 mesi' },
    { value: '365d', label: '1 anno' }
  ];

  constructor(
    private http: HttpClient,
    private administrationStateService: AdministrationStateService,
    private transparencyService: TransparencyService
  ) {}

  ngOnInit() {
    // Search subject with debounce
    this.searchSubject.pipe(
      debounceTime(300),
      distinctUntilChanged(),
      takeUntil(this.destroy$),
      switchMap(q => {
        if (!q || q.length < 2) {
          this.searchResults = [];
          this.searching = false;
          return of([]);
        }
        this.searching = true;
        return this.transparencyService.searchAdministrations(q, 50).pipe(
          catchError(() => of([]))
        );
      })
    ).subscribe(results => {
      this.searchResults = results;
      this.searching = false;
    });

    // Listen to PA selection from AdministrationStateService
    this.administrationSubscription = this.administrationStateService.selectedAdministration$
      .pipe(
        switchMap(pa => {
          if (pa && pa.cf) {
            this.selectedPA = pa.cf;
            this.selectedPAName = pa.name;
            return Promise.resolve(this.loadAllData());
          }
          return Promise.resolve();
        }),
        takeUntil(this.destroy$)
      )
      .subscribe(() => {}, error => console.error('Error loading PA data:', error));
    
    // Check if PA already selected
    const currentPA = this.administrationStateService.currentAdministration;
    if (currentPA && currentPA.cf) {
      this.selectedPA = currentPA.cf;
      this.selectedPAName = currentPA.name;
      this.loadAllData();
    }

    // Load cache stats
    this.loadCacheStats();
  }

  ngOnDestroy() {
    this.destroy$.next();
    this.destroy$.complete();
  }

  loadAllData(): void {
    if (!this.selectedPA) return;

    // Reset tutti gli stati prima della nuova PA
    this.sentiment = null;
    this.sentimentPhase = 'loading';
    this.loadingSentiment = true;
    this._sentimentArticlesReady = false;
    this._sentimentRssReady = false;
    this.aiAnalysis = null;
    this.aiAnalysisError = null;
    this.articlesPage = 1;
    this.hasMoreArticles = false;
    this.articlesTotalFound = 0;
    this.rssArticles = [];
    this.rssStats = null;
    this.rssScanned = false;
    this.rssError = null;
    this.loadingRss = false; // resetta flag per evitare blocco se cambio PA durante scansione

    // Carica articoli (subito) e RSS in background per affinare il sentiment
    this.loadArticles();
    this._rssPreloading = true;
    this.loadRssScan(false);
  }

  selectTab(tab: string): void {
    this.activeTab = tab as any;
    // Avvia scansione RSS solo se non già avviata/completata (precaricata da loadAllData)
    if (tab === 'prediction' && !this.rssScanned && !this.loadingRss) {
      this.loadRssScan(false);
    }
    // Re-render grafici: il *ngIf sul tab distrugge/ricrea il canvas
    if (tab === 'sentiment' && this.sentiment) {
      setTimeout(() => this.renderSentimentChart(), 0);
    }
    if (tab === 'prediction' && this.prediction) {
      setTimeout(() => this.renderToneChart(), 0);
    }
  }

  onRssParamChange(): void {
    // Reset dei risultati correnti: al cambio parametri mostra il pannello idle
    this.rssScanned = false;
    this.rssArticles = [];
    this.rssStats = null;
    this.rssError = null;
  }



  loadSentiment() {
    if (!this.selectedPA) return;
    
    this.loadingSentiment = true;
    this.http.get<SentimentData>(`${this.gdeltBaseUrl}/sentiment`, {
      params: {
        codice_fiscale_sa: this.selectedPA,
        timespan: this.selectedTimespan,
        pa_name: this.selectedPAName
      }
    }).pipe(takeUntil(this.destroy$)).subscribe(
      (response) => {
        this.sentiment = response;
        this.loadingSentiment = false;
        setTimeout(() => this.renderSentimentChart(), 0);
      },
      (error) => {
        console.error('Sentiment load error:', error);
        this.loadingSentiment = false;
      }
    );
  }

  loadArticles() {
    if (!this.selectedPA) return;
    
    this.loadingArticles = true;
    this.articlesPage = 1;
    this.articles = [];
    const days = parseInt(this.selectedTimespan);
    this.http.get<any>(`${this.gdeltBaseUrl}/articles`, {
      params: {
        codice_fiscale_sa: this.selectedPA,
        limit: this.articlesPageSize.toString(),
        days: days.toString(),
        pa_name: this.selectedPAName,
        page: '1'
      }
    }).pipe(takeUntil(this.destroy$)).subscribe(
      (response) => {
        this.articles = response.articles || [];
        this.articlesTotalFound = response.total_found || this.articles.length;
        this.hasMoreArticles = response.has_more || false;
        this.loadingArticles = false;
        this._onArticlesReadyForSentiment();
      },
      (error) => {
        console.error('Articles load error:', error);
        this.loadingArticles = false;
        this._onArticlesReadyForSentiment(); // anche in caso di errore, sblocca il flusso
      }
    );
  }

  loadMoreArticles() {
    if (!this.selectedPA || this.loadingMoreArticles || !this.hasMoreArticles) return;

    this.loadingMoreArticles = true;
    this.articlesPage++;
    const days = parseInt(this.selectedTimespan);
    this.http.get<any>(`${this.gdeltBaseUrl}/articles`, {
      params: {
        codice_fiscale_sa: this.selectedPA,
        limit: this.articlesPageSize.toString(),
        days: days.toString(),
        pa_name: this.selectedPAName,
        page: this.articlesPage.toString()
      }
    }).pipe(takeUntil(this.destroy$)).subscribe(
      (response) => {
        this.articles = [...this.articles, ...(response.articles || [])];
        this.articlesTotalFound = response.total_found || this.articlesTotalFound;
        this.hasMoreArticles = response.has_more || false;
        this.loadingMoreArticles = false;
      },
      (error) => {
        console.error('Load more error:', error);
        this.articlesPage--;
        this.loadingMoreArticles = false;
      }
    );
  }

  loadPrediction() {
    if (!this.selectedPA) return;
    
    this.loadingPrediction = true;
    const days = parseInt(this.selectedTimespan);
    this.http.get<PredictionData>(`${this.gdeltBaseUrl}/predict`, {
      params: {
        codice_fiscale_sa: this.selectedPA,
        days: days.toString(),
        pa_name: this.selectedPAName
      }
    }).pipe(takeUntil(this.destroy$)).subscribe(
      (response) => {
        this.prediction = response;
        this.loadingPrediction = false;
        setTimeout(() => this.renderToneChart(), 0);
      },
      (error) => {
        console.error('Prediction load error:', error);
        this.loadingPrediction = false;
      }
    );
  }

  loadRssScan(forceRefresh = false): void {
    if (!this.selectedPA || !this.selectedPAName || this.loadingRss) return;
    this.loadingRss = true;
    this.rssError = null;
    this.http.get<any>(`${this.gdeltBaseUrl}/rss-scan`, {
      params: {
        codice_fiscale_sa: this.selectedPA,
        pa_name: this.selectedPAName,
        max_per_feed: this.rssMaxPerFeed.toString(),
        days_back: this.rssDaysBack.toString(),
        force_refresh: forceRefresh.toString(),
      }
    }).pipe(takeUntil(this.destroy$)).subscribe(
      (r) => {
        this.rssArticles = r.articles || [];
        this.rssStats = {
          sources_scanned: r.sources_scanned,
          extracted_count: r.extracted_count,
          scan_time_s: r.scan_time_s,
          scanned_at: r.scanned_at,
          cached: r.cached,
          sources_detail: r.sources_detail || [],
        };
        this.rssScanned = true;
        this.loadingRss = false;
        this._rssPreloading = false;
        this._onRssReadyForSentiment();
      },
      (err) => {
        // Errore visibile solo se l'utente ha avviato la scansione manualmente
        if (!this._rssPreloading) {
          this.rssError = err?.error?.detail || 'Errore durante la scansione RSS';
        }
        this._rssPreloading = false;
        this.loadingRss = false;
        this._sentimentRssReady = true; // sblocca il flusso sentiment anche se RSS fallisce
      }
    );
  }

  loadCacheStats() {
    this.http.get<any>(`${this.gdeltBaseUrl}/cache/stats`, {})
      .pipe(takeUntil(this.destroy$))
      .subscribe(
        (response) => { this.cacheStats = response; },
        (error) => console.error('Cache stats error:', error)
      );
  }

  loadAiAnalysis() {
    if (!this.selectedPA) return;
    // Aspetta che gli articoli siano caricati prima di avviare l'analisi AI
    if (this.loadingArticles) {
      // Richiama dopo che gli articoli sono pronti
      const waitSub = setInterval(() => {
        if (!this.loadingArticles) {
          clearInterval(waitSub);
          this._doLoadAiAnalysis();
        }
      }, 300);
      return;
    }
    this._doLoadAiAnalysis();
  }

  private _doLoadAiAnalysis() {
    this.loadingAiAnalysis = true;
    this.http.get<AiAnalysis>(`${this.gdeltBaseUrl}/ai-analysis`, {
      params: {
        codice_fiscale_sa: this.selectedPA,
        timespan: this.selectedTimespan,
        pa_name: this.selectedPAName
      }
    }).pipe(takeUntil(this.destroy$)).subscribe(
      (response) => {
        this.aiAnalysis = response;
        this.loadingAiAnalysis = false;
        this.aiAnalysisError = null;
      },
      (error) => {
        console.error('AI analysis load error:', error);
        this.aiAnalysisError = error?.error?.detail || error?.error?.message || 'Errore nella chiamata AI. Riprova tra qualche secondo.';
        this.loadingAiAnalysis = false;
      }
    );
  }

  // ── Sentiment pipeline (due fasi: articoli → articoli+RSS) ──────────────

  private _onArticlesReadyForSentiment(): void {
    this._sentimentArticlesReady = true;
    if (this.articles.length === 0) {
      this.loadingSentiment = false;
      return;
    }
    this.sentiment = this._buildSentimentData(this.articles, []);
    this.sentimentPhase = 'preliminary';
    this.loadingSentiment = false;
    setTimeout(() => this.renderSentimentChart(), 0);
    if (this._sentimentRssReady) {
      this._refineWithRss();
    }
  }

  private _onRssReadyForSentiment(): void {
    this._sentimentRssReady = true;
    if (!this._sentimentArticlesReady || !this.sentiment) return;
    this._refineWithRss();
  }

  private _refineWithRss(): void {
    this.sentimentPhase = 'refining';
    setTimeout(() => {
      this.sentiment = this._buildSentimentData(this.articles, this.rssArticles);
      this.sentimentPhase = 'complete';
      setTimeout(() => this.renderSentimentChart(), 0);
    }, 600);
  }

  private _buildSentimentData(articles: Article[], rssArticles: RssArticle[]): SentimentData {
    const dist: Record<string, number> = {
      'Molto Negativo': 0, 'Negativo': 0, 'Neutro': 0, 'Positivo': 0, 'Molto Positivo': 0
    };
    let toneSum = 0;

    for (const a of articles) {
      toneSum += a.tone;
      if      (a.tone < -3) dist['Molto Negativo']++;
      else if (a.tone < -1) dist['Negativo']++;
      else if (a.tone <= 1) dist['Neutro']++;
      else if (a.tone <= 3) dist['Positivo']++;
      else                  dist['Molto Positivo']++;
    }

    // Stima del tono per gli articoli RSS in base alle keyword trovate
    const veryNeg = new Set(['corruzione', 'tangente', 'antimafia', 'riciclaggio',
      'peculato', 'concussione', 'collusione', 'racket', 'pizzo', 'turbativa']);
    for (const a of rssArticles) {
      let t = 0;
      for (const kw of a.keywords_found) {
        t += veryNeg.has(kw.toLowerCase()) ? -2 : -1;
      }
      t = t === 0 ? -0.5 : Math.max(-5, t);
      toneSum += t;
      if      (t < -3) dist['Molto Negativo']++;
      else if (t < -1) dist['Negativo']++;
      else             dist['Neutro']++;
    }

    const total = articles.length + rssArticles.length;
    const avgTone = total > 0 ? Math.round((toneSum / total) * 100) / 100 : 0;

    const kwMap: Record<string, number> = {};
    for (const a of articles)    { for (const kw of a.keywords)       kwMap[kw] = (kwMap[kw] || 0) + 1; }
    for (const a of rssArticles) { for (const kw of a.keywords_found) kwMap[kw] = (kwMap[kw] || 0) + 1; }
    const topKeywords = Object.entries(kwMap).sort((x, y) => y[1] - x[1]).slice(0, 12).map(e => e[0]);

    const thMap: Record<string, number> = {};
    for (const a of articles) { for (const t of a.themes) thMap[t] = (thMap[t] || 0) + 1; }
    const topThemes = Object.entries(thMap).sort((x, y) => y[1] - x[1]).slice(0, 6).map(e => e[0]);

    const now = Date.now();
    const week = 7 * 86400 * 1000;
    const recentCount = [...articles, ...rssArticles].filter(a => {
      const d = (a as any).date;
      return d && new Date(d).getTime() > now - week;
    }).length;
    const coverageTrend = total > 0 && recentCount / total > 0.4 ? '📈 In aumento' :
                          total > 0 && recentCount / total > 0.2 ? '📊 Stabile' : '📉 In calo';

    return { avg_tone: avgTone, tone_distribution: dist, top_themes: topThemes,
             top_keywords: topKeywords, coverage_trend: coverageTrend, total_articles: total };
  }

  renderSentimentChart() {
    if (!this.sentimentCanvas || !this.sentiment) return;

    const ctx = this.sentimentCanvas.nativeElement.getContext('2d');
    if (!ctx) return;

    if (this.sentimentChart) this.sentimentChart.destroy();

    const labels = Object.keys(this.sentiment.tone_distribution);
    const data = Object.values(this.sentiment.tone_distribution);

    this.sentimentChart = new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels,
        datasets: [
          {
            data,
            backgroundColor: [
              '#B71C1C',  // Molto Negativo - Dark Red
              '#F44336',  // Negativo - Red
              '#FFC107',  // Neutro - Amber
              '#4CAF50',  // Positivo - Green
              '#2E7D32'   // Molto Positivo - Dark Green
            ]
          }
        ]
      },
      options: {
        responsive: true,
        plugins: {
          legend: { position: 'bottom' }
        }
      } as ChartConfiguration['options']
    });
  }

  renderToneChart() {
    if (!this.toneCanvas || !this.prediction?.drivers) return;

    const ctx = this.toneCanvas.nativeElement.getContext('2d');
    if (!ctx) return;

    if (this.toneChart) this.toneChart.destroy();

    const labels = Object.keys(this.prediction.drivers);
    const data = Object.values(this.prediction.drivers);

    this.toneChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels,
        datasets: [
          {
            label: 'Fattori di Rischio',
            data,
            backgroundColor: '#FF6F00'
          }
        ]
      },
      options: {
        responsive: true,
        scales: {
          y: {
            beginAtZero: true,
            title: { display: true, text: 'Impatto Fattore' }
          }
        }
      } as ChartConfiguration['options']
    });
  }

  openPublishDialog() {
    this.showPublishDialog = true;
  }

  closePublishDialog() {
    this.showPublishDialog = false;
    this.publicationId = null;
    this.publicationUrl = null;
  }

  publishReport() {
    if (!this.selectedPA) return;

    this.publishingPA = true;
    this.http.post<any>(`${this.gdeltBaseUrl}/publish`, {}, {
      params: {
        codice_fiscale_sa: this.selectedPA,
        data_type: this.selectedPublishType
      }
    }).pipe(takeUntil(this.destroy$)).subscribe(
      (response) => {
        this.publicationId = response.publication_id;
        this.publicationUrl = response.view_url;
        this.publishingPA = false;
      },
      (error) => {
        console.error('Publish error:', error);
        this.publishingPA = false;
        alert('Errore durante la pubblicazione. Riprova.');
      }
    );
  }

  copyPublicationUrl() {
    if (!this.publicationUrl) return;
    
    const fullUrl = `${window.location.origin}${this.publicationUrl}`;
    navigator.clipboard.writeText(fullUrl).then(() => {
      alert('Link copiato negli appunti!');
    });
  }



  onTimespanChange() {
    this.loadAllData();
  }

  getToneClass(tone: number): string {
    if (tone > 0.5) return 'tone-positive';
    if (tone < -0.5) return 'tone-negative';
    return 'tone-neutral';
  }

  getToneLabel(tone: number): string {
    if (tone > 10) return 'Positivo';
    if (tone < -10) return 'Negativo';
    return 'Neutro';
  }

  getRiskLevel(ci: number): string {
    if (ci >= 0.8) return 'CRITICO';
    if (ci >= 0.6) return 'ALTO';
    if (ci >= 0.4) return 'MEDIO';
    return 'BASSO';
  }

  getDriversList() {
    if (!this.prediction || !this.prediction.drivers) return [];
    return Object.entries(this.prediction.drivers).map(([key, value]) => ({
      label: this.formatDriverLabel(key),
      value: typeof value === 'number' ? value : 0
    }));
  }

  private formatDriverLabel(key: string): string {
    // Convert snake_case or camelCase to Title Case
    return key
      .replace(/([A-Z])/g, ' $1')
      .replace(/_/g, ' ')
      .trim()
      .split(' ')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
      .join(' ');
  }

  openArticleLink(url: string) {
    window.open(url, '_blank');
  }

  // PA Search methods
  onSearchInput(): void {
    this.searchSubject.next(this.searchQuery);
  }

  selectPA(pa: Administration): void {
    // If cf is missing (from /api/pas), enrich via search
    if (!pa.cf) {
      this.transparencyService.searchAdministrations(pa.name).pipe(
        catchError(() => of([]))
      ).subscribe(results => {
        const match = results.find(r =>
          r.code === pa.code || r.name.toLowerCase() === pa.name.toLowerCase()
        );
        const enriched: Administration = match ? { ...pa, ...match } : pa;
        this.selectedPA = enriched.cf || enriched.code || '';
        this.selectedPAName = enriched.name;
        this.administrationStateService.setAdministration(enriched);
        this.loadAllData();
      });
    } else {
      this.selectedPA = pa.cf || '';
      this.selectedPAName = pa.name;
      this.administrationStateService.setAdministration(pa);
      this.loadAllData();
    }
    this.searchQuery = pa.name;
    this.showResults = false;
  }

  hideResults(): void {
    setTimeout(() => {
      this.showResults = false;
    }, 200);
  }

  // ── AI Synthesis ─────────────────────────────────────────────────

  analyzeUrl(url: string, title: string = ''): void {
    this.showAiModal = true;
    this.aiLoading = true;
    this.aiContent = '';
    this.aiAnalyzingTitle = title;
    this.transparencyService.analyzeDocument({ url }).pipe(
      catchError(err => {
        const detail = err?.error?.detail || err?.error?.error || err?.error?.message || err?.message || 'Errore sconosciuto';
        this.aiContent = '<div class="alert alert-danger"><i class="bi bi-exclamation-triangle me-2"></i><strong>Errore durante la sintesi:</strong><br>' + detail + '</div>';
        this.aiLoading = false;
        return of(null);
      })
    ).subscribe(res => {
      if (res) {
        this.aiContent = this.parseMarkdown(res.result || res.content || JSON.stringify(res));
      }
      this.aiLoading = false;
    });
  }

  closeAiModal(): void {
    this.showAiModal = false;
    this.aiContent = '';
    this.aiAnalyzingTitle = '';
  }

  parseMarkdown(text: string): string {
    if (!text) { return ''; }
    return text
      .replace(/^### (.*$)/gim, '<h6 class="mt-2 text-secondary">$1</h6>')
      .replace(/^## (.*$)/gim, '<h5 class="mt-3 text-primary">$1</h5>')
      .replace(/\*\*(.*?)\*\*/gim, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/gim, '<em>$1</em>')
      .replace(/^- (.*$)/gim, '<li class="mb-1">$1</li>')
      .replace(/\n/gim, '<br>');
  }
}
