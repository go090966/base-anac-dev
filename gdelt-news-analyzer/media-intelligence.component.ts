import { Component, OnInit, OnDestroy, ViewChild, ElementRef } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { AdministrationStateService } from '../../services/administration-state.service';
import { Subscription } from 'rxjs';
import { Chart, ChartConfiguration } from 'chart.js/auto';

interface TimelineEntry {
  date: string;
  coverage_volume_percentage: number;
  articles_count: number;
  avg_tone: number;
}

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
  date: string;
  source_domain: string;
  tone: number;
  themes: string[];
  keywords: string[];
  language: string;
}

interface ArticlesResponse {
  articles: Article[];
  pa_name: string;
  timespan: string;
  total_found: number;
}

interface PredictionData {
  predicted_ci: number;
  confidence: number;
  drivers: Record<string, number>;
  interpretation: string;
  warning?: string;
  model_version: string;
}

interface TimelineResponse {
  timeline: TimelineEntry[];
  pa_name: string;
  timespan: string;
  total_articles: number;
}

@Component({
  selector: 'app-media-intelligence',
  templateUrl: './media-intelligence.component.html',
  styleUrls: ['./media-intelligence.component.css']
})
export class MediaIntelligenceComponent implements OnInit, OnDestroy {

  // Template references
  @ViewChild('timelineCanvas') timelineCanvas: ElementRef | null = null;

  // Data
  timelineData: TimelineResponse | null = null;
  sentimentData: SentimentData | null = null;
  articles: Article[] = [];
  predictionData: PredictionData | null = null;

  // UI State
  selectedAdministrationName: string = '';
  selectedAdministrationCf: string | null = null;
  loading: boolean = false;
  error: string | null = null;
  timespan: string = '90';

  // Charts
  timelineChart: Chart<'line'> | null = null;

  private subscriptions: Subscription[] = [];
  private readonly API_BASE = '/api/news';

  constructor(
    private http: HttpClient,
    private administrationStateService: AdministrationStateService
  ) {}

  ngOnInit(): void {
    // Subscribe to selected administration changes
    const adminSub = this.administrationStateService.selectedAdministration$.subscribe(pa => {
      if (pa) {
        this.selectedAdministrationName = pa.name || pa.denominazione || '';
        this.selectedAdministrationCf = pa.cf || pa.codice_fiscale || null;

        if (this.selectedAdministrationCf) {
          this.loadAllData();
        }
      }
    });

    this.subscriptions.push(adminSub);
  }

  ngOnDestroy(): void {
    this.subscriptions.forEach(sub => sub.unsubscribe());
    if (this.timelineChart) {
      this.timelineChart.destroy();
    }
  }

  loadAllData(): void {
    if (!this.selectedAdministrationCf) return;

    this.loading = true;
    this.error = null;

    // Load all data in parallel
    const requests = [
      this.loadTimeline(),
      this.loadSentiment(),
      this.loadArticles(),
      this.loadPrediction()
    ];

    Promise.all(requests)
      .catch(err => {
        console.error('Error loading media intelligence data:', err);
        this.error = 'Errore nel caricamento dei dati di media intelligence';
      })
      .finally(() => {
        this.loading = false;
      });
  }

  private loadTimeline(): Promise<void> {
    return new Promise((resolve, reject) => {
      this.http.get<TimelineResponse>(
        `${this.API_BASE}/timeline?codice_fiscale_sa=${this.selectedAdministrationCf}&timespan=${this.timespan}d`
      ).subscribe({
        next: (data) => {
          this.timelineData = data;
          // Render chart after data is set
          setTimeout(() => this.renderTimelineChart(), 100);
          resolve();
        },
        error: (err) => {
          console.error('Error loading timeline:', err);
          reject(err);
        }
      });
    });
  }

  private loadSentiment(): Promise<void> {
    return new Promise((resolve, reject) => {
      this.http.get<SentimentData>(
        `${this.API_BASE}/sentiment?codice_fiscale_sa=${this.selectedAdministrationCf}&timespan=${this.timespan}d`
      ).subscribe({
        next: (data) => {
          this.sentimentData = data;
          resolve();
        },
        error: (err) => {
          console.error('Error loading sentiment:', err);
          reject(err);
        }
      });
    });
  }

  private loadArticles(): Promise<void> {
    return new Promise((resolve, reject) => {
      this.http.get<ArticlesResponse>(
        `${this.API_BASE}/articles?codice_fiscale_sa=${this.selectedAdministrationCf}&limit=15&days=${this.timespan}`
      ).subscribe({
        next: (data) => {
          this.articles = data.articles || [];
          resolve();
        },
        error: (err) => {
          console.error('Error loading articles:', err);
          reject(err);
        }
      });
    });
  }

  private loadPrediction(): Promise<void> {
    return new Promise((resolve, reject) => {
      this.http.get<PredictionData>(
        `${this.API_BASE}/predict?codice_fiscale_sa=${this.selectedAdministrationCf}&days=${this.timespan}`
      ).subscribe({
        next: (data) => {
          this.predictionData = data;
          resolve();
        },
        error: (err) => {
          console.error('Error loading prediction:', err);
          reject(err);
        }
      });
    });
  }

  private renderTimelineChart(): void {
    if (!this.timelineData || !this.timelineCanvas) return;

    const { timeline } = this.timelineData;

    const config: ChartConfiguration<'line'> = {
      type: 'line',
      data: {
        labels: timeline.map(entry => new Date(entry.date).toLocaleDateString('it-IT')),
        datasets: [
          {
            label: 'Coverage Volume %',
            data: timeline.map(entry => entry.coverage_volume_percentage),
            borderColor: '#1a73e8',
            backgroundColor: 'rgba(26, 115, 232, 0.05)',
            tension: 0.4,
            fill: true,
            yAxisID: 'y'
          },
          {
            label: 'Avg Tone',
            data: timeline.map(entry => entry.avg_tone),
            borderColor: '#ea4335',
            backgroundColor: 'rgba(234, 67, 53, 0.05)',
            tension: 0.4,
            fill: true,
            yAxisID: 'y1'
          }
        ]
      },
      options: {
        responsive: true,
        interaction: {
          mode: 'index',
          intersect: false
        },
        plugins: {
          legend: {
            position: 'top' as const
          },
          title: {
            display: true,
            text: `News Timeline - ${this.timespan} days`
          }
        },
        scales: {
          y: {
            type: 'linear' as const,
            display: true,
            position: 'left' as const,
            title: {
              display: true,
              text: 'Coverage %'
            }
          },
          y1: {
            type: 'linear' as const,
            display: true,
            position: 'right' as const,
            title: {
              display: true,
              text: 'Tone Score'
            },
            grid: {
              drawOnChartArea: false
            }
          }
        }
      }
    };

    // Destroy existing chart if any
    if (this.timelineChart) {
      this.timelineChart.destroy();
    }

    // Create new chart
    const canvas = this.timelineCanvas?.nativeElement;
    if (canvas) {
      this.timelineChart = new Chart(canvas, config);
    }
  }

  getRiskLevel(ci: number): string {
    if (ci >= 0.7) return 'ALTO';
    if (ci >= 0.4) return 'MEDIO';
    return 'BASSO';
  }

  getRiskColor(ci: number): string {
    if (ci >= 0.7) return '#d32f2f';
    if (ci >= 0.4) return '#f57c00';
    return '#388e3c';
  }

  getTrendIcon(trend: string): string {
    switch (trend?.toLowerCase()) {
      case 'increasing': return 'trending_up';
      case 'decreasing': return 'trending_down';
      default: return 'trending_flat';
    }
  }

  openArticle(url: string): void {
    window.open(url, '_blank');
  }

  onTimespanChange(): void {
    this.loadAllData();
  }
}
