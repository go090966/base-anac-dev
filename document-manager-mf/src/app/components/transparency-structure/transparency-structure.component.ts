import { Component, OnInit, OnDestroy } from '@angular/core';
import { Router } from '@angular/router';
import { Subject, of, forkJoin } from 'rxjs';
import { takeUntil, catchError } from 'rxjs/operators';
import { TransparencyService, TreeNode, TreeFile, PublishingSchema } from '../../services/transparency.service';

declare var Chart: any;  // Chart.js loaded via CDN

/* ── Administrazione Trasparente sections (d.lgs. 33/2013) ── */
interface ATSection {
    id: string;
    label: string;
    articolo: string;
    schemaKey: string;
    matchKeywords: string[];
}

interface SectionResult {
    section: ATSection;
    files: TreeFile[];
    covered: boolean;
    branch: TreeNode | null;
    variants?: any[];
    evaluation?: any;
}

/** Rich keyword map aligned with Analysis component for accurate matching */
const SECTION_MATCH_KEYWORDS: { [key: string]: string[] } = {
    'disposizioni-generali': ['disposizioni generali', 'programma triennale', 'piano triennale', 'atti generali'],
    'organizzazione':        ['organizzazione', 'organi di indirizzo', 'organigramma', 'articolazione degli uffici', 'organi politico'],
    'consulenti-collaboratori': ['consulenti', 'collaboratori', 'incarichi di collaborazione', 'incarichi'],
    'personale':             ['personale', 'dotazione organica', 'costo del personale', 'tassi di assenza', 'incarichi conferiti', 'contrattazione', 'dirigenti', 'posizioni organizzative'],
    'bandi-concorso':        ['bandi di concorso', 'concorsi', 'selezioni', 'reclutamento'],
    'performance':           ['performance', 'piano della performance', 'relazione sulla performance', 'valutazione', 'ammontare', 'benessere'],
    'enti-controllati':      ['enti controllati', 'enti vigilati', 'società partecipate', 'enti di diritto privato', 'rappresentazione grafica'],
    'attivita-procedimenti': ['attività e procedimenti', 'procedimenti', 'dati aggregati', 'tipologie di procedimento', 'dichiarazioni sostitutive'],
    'provvedimenti':         ['provvedimenti', 'provvedimenti dirigenti', 'provvedimenti organi', 'organi indirizzo'],
    'bandi-gara-contratti':  ['bandi di gara', 'contratti', 'gare', 'avvisi', 'somme liquidate'],
    'sovvenzioni':           ['sovvenzioni', 'contributi', 'sussidi', 'vantaggi economici', 'criteri e modalità', 'albo beneficiari'],
    'bilanci':               ['bilanci', 'bilancio preventivo', 'bilancio consuntivo', 'piano degli indicatori', 'piano indicatori'],
    'beni-immobili':         ['beni immobili', 'patrimonio', 'canoni locazione', 'gestione patrimonio'],
    'altri-contenuti':       ['corruzione', 'accesso civico', 'accessibilità', 'dati ulteriori', 'altri contenuti'],
};

@Component({
    selector: 'dm-transparency-structure',
    templateUrl: './transparency-structure.component.html',
    styleUrls: ['./transparency-structure.component.scss']
})
export class TransparencyStructureComponent implements OnInit, OnDestroy {

    /* ── PA context ──────────────────────────────── */
    paCode = '';
    paName = '';
    rootURL = '';

    /* ── AT Sections ─────────────────────────────── */
    /**
     * Schema disponibili nel backend: art13, art31, art4-bis.
     * Solo le sezioni con uno schema reale hanno schemaKey valorizzato;
     * le altre hanno schemaKey = '' → il bottone "Valuta conformità" è disabilitato.
     */
    atSections: ATSection[] = [
        { id: 'disposizioni-generali', label: 'Disposizioni generali', articolo: 'Art. 10, 12', schemaKey: '', matchKeywords: ['disposizioni', 'generali', 'programma', 'atti generali'] },
        { id: 'organizzazione', label: 'Organizzazione', articolo: 'Art. 13, 14', schemaKey: 'art13', matchKeywords: ['organizzazione', 'organi', 'articolazione', 'telefono'] },
        { id: 'consulenti-collaboratori', label: 'Consulenti e collaboratori', articolo: 'Art. 15', schemaKey: '', matchKeywords: ['consulenti', 'collaboratori', 'incarichi'] },
        { id: 'personale', label: 'Personale', articolo: 'Art. 16-20', schemaKey: '', matchKeywords: ['personale', 'dirigenti', 'posizioni organizzative', 'dotazione organica', 'contrattazione'] },
        { id: 'bandi-concorso', label: 'Bandi di concorso', articolo: 'Art. 19', schemaKey: '', matchKeywords: ['bandi', 'concorso', 'selezione', 'reclutamento'] },
        { id: 'performance', label: 'Performance', articolo: 'Art. 20', schemaKey: '', matchKeywords: ['performance', 'piano', 'relazione', 'ammontare', 'benessere'] },
        { id: 'enti-controllati', label: 'Enti controllati', articolo: 'Art. 22', schemaKey: '', matchKeywords: ['enti controllati', 'società partecipate', 'enti di diritto privato', 'rappresentazione grafica'] },
        { id: 'attivita-procedimenti', label: 'Attività e procedimenti', articolo: 'Art. 24, 35', schemaKey: '', matchKeywords: ['attività', 'procedimenti', 'dichiarazioni sostitutive'] },
        { id: 'provvedimenti', label: 'Provvedimenti', articolo: 'Art. 23', schemaKey: '', matchKeywords: ['provvedimenti', 'organi indirizzo', 'dirigenti'] },
        { id: 'bandi-gara-contratti', label: 'Bandi di gara e contratti', articolo: 'Art. 37', schemaKey: '', matchKeywords: ['bandi', 'gara', 'contratti', 'avvisi', 'somme liquidate'] },
        { id: 'sovvenzioni', label: 'Sovvenzioni, contributi, sussidi', articolo: 'Art. 26, 27', schemaKey: '', matchKeywords: ['sovvenzioni', 'contributi', 'sussidi', 'vantaggi', 'albo beneficiari'] },
        { id: 'bilanci', label: 'Bilanci', articolo: 'Art. 29', schemaKey: 'art4-bis', matchKeywords: ['bilanci', 'preventivo', 'consuntivo', 'piano indicatori'] },
        { id: 'beni-immobili', label: 'Beni immobili e gestione patrimonio', articolo: 'Art. 30', schemaKey: 'art31', matchKeywords: ['beni immobili', 'patrimonio', 'canoni locazione'] },
        { id: 'altri-contenuti', label: 'Altri contenuti', articolo: 'Art. 10', schemaKey: '', matchKeywords: ['corruzione', 'accesso civico', 'accessibilità', 'dati ulteriori'] }
    ];

    sectionResults: SectionResult[] = [];
    selectedSection: SectionResult | null = null;

    /* ── Loading states ──────────────────────────── */
    loading = true;
    error = '';

    /* ── Stats ───────────────────────────────────── */
    coveredCount = 0;
    totalSections = 0;

    /* ── Schemas ─────────────────────────────────── */
    schemas: PublishingSchema[] = [];

    /* ── Analysis offcanvas ───────────────────────── */
    showAnalysis = false;
    analysisLoading = false;
    analysisResult: any = null;
    bilancioFile: TreeFile | null = null;
    private bilancioChartInstances: any[] = [];

    private destroy$ = new Subject<void>();

    constructor(
        private transparencyService: TransparencyService,
        private router: Router
    ) { }

    ngOnInit(): void {
        const ctx = JSON.parse(sessionStorage.getItem('pa_context') || '{}');
        this.paCode = ctx.code || '';
        this.paName = ctx.name || '';
        this.rootURL = ctx.rootURL || '';

        if (!this.paCode) {
            this.router.navigate(['/transparency']);
            return;
        }

        this.totalSections = this.atSections.length;
        this.loadAllData();
    }

    ngOnDestroy(): void {
        this.destroy$.next();
        this.destroy$.complete();
        this.destroyBilancioCharts();
    }

    private loadAllData(): void {
        this.loading = true;

        forkJoin([
            this.transparencyService.getStructure(this.paCode, this.rootURL).pipe(catchError(() => of([]))),
            this.transparencyService.getFiles(this.paCode, this.rootURL, undefined, 20000).pipe(catchError(() => of([]))),
            this.transparencyService.getPublishingSchemas().pipe(catchError(() => of([])))
        ]).pipe(takeUntil(this.destroy$)).subscribe(([structure, files, schemas]) => {
            this.schemas = schemas;
            this.mapFilesToSections(structure as TreeNode[], files as TreeFile[]);
            this.loading = false;
        });
    }

    private mapFilesToSections(tree: TreeNode[], files: TreeFile[]): void {
        // Get top-level tree nodes for branch matching
        const firstLevel = Array.isArray(tree) ? tree : (tree as any)?.children || [];

        this.sectionResults = this.atSections.map(section => {
            const keywords = SECTION_MATCH_KEYWORDS[section.id] || section.matchKeywords;

            // Match files using rich text fields (path_text, path_labeled, title, anchor_text)
            const matchedFiles = files.filter(f => {
                const searchText = [
                    f.path_text || '',
                    f.path_labeled || '',
                    f.title || '',
                    f.name || '',
                    f.url || '',
                    (f.meta as any)?.anchor_text || ''
                ].join(' ').toLowerCase();
                return keywords.some(kw => searchText.includes(kw.toLowerCase()));
            });

            // Find matching tree branch
            const branch = this.findMatchingBranch(firstLevel, keywords);

            return {
                section,
                files: matchedFiles,
                branch,
                covered: matchedFiles.length > 0 || !!branch
            };
        });

        this.coveredCount = this.sectionResults.filter(r => r.covered).length;
    }

    /** Find a tree branch whose label matches any of the keywords */
    private findMatchingBranch(nodes: TreeNode[], keywords: string[]): TreeNode | null {
        for (const node of nodes) {
            const label = (node.label || node.title || '').toLowerCase();
            if (keywords.some(kw => label.includes(kw.toLowerCase()))) {
                return node;
            }
            if (node.children?.length) {
                const found = this.findMatchingBranch(node.children, keywords);
                if (found) { return found; }
            }
        }
        return null;
    }

    private flattenTreeLabels(nodes: TreeNode[]): string[] {
        const labels: string[] = [];
        const walk = (n: TreeNode) => {
            labels.push(n.label);
            (n.children || []).forEach(walk);
        };
        nodes.forEach(walk);
        return labels;
    }

    /* ── Section selection ────────────────────────── */

    selectSection(result: SectionResult): void {
        this.selectedSection = result;
    }

    /* ── Bilancio Analysis ────────────────────────── */

    /** Check if a file is a bilancio document */
    isBilancioFile(file: TreeFile): boolean {
        const text = ((file.name || '') + (file.url || '') + (file.title || '') + (file.path_text || '')).toLowerCase();
        const extOk = /\.(pdf|xls|xlsx|csv)\b/i.test(file.url || '');
        return extOk && ['bilancio', 'consuntivo', 'preventivo', 'rendiconto'].some(kw => text.includes(kw));
    }

    /** Check if currently selected section is Bilanci */
    get isBilancioSection(): boolean {
        return this.selectedSection?.section.id === 'bilanci';
    }

    /** Get bilancio-eligible files from the selected section */
    get bilancioFiles(): TreeFile[] {
        if (!this.selectedSection) { return []; }
        return this.selectedSection.files.filter(f => this.isBilancioFile(f));
    }

    openBilancioAnalysis(file: TreeFile): void {
        this.showAnalysis = true;
        this.analysisLoading = true;
        this.analysisResult = null;
        this.bilancioFile = file;
        this.destroyBilancioCharts();

        this.transparencyService.getBilanciDataset({
            url: file.url, title: file.name || file.title || '', pa_id: this.paCode
        }).pipe(
            catchError(err => {
                const detail = err?.error?.detail || err?.error?.error || err?.error?.message || err?.message || 'Errore analisi bilancio';
                this.analysisResult = { error: detail };
                this.analysisLoading = false;
                return of(null);
            }),
            takeUntil(this.destroy$)
        ).subscribe(res => {
            if (res) {
                this.analysisResult = res;
                if (res.status === 'success' && res.dataset) {
                    setTimeout(() => this.renderBilancioCharts(res.dataset), 50);
                }
            }
            this.analysisLoading = false;
        });
    }

    closeAnalysis(): void {
        this.showAnalysis = false;
        this.analysisResult = null;
        this.bilancioFile = null;
        this.destroyBilancioCharts();
    }

    private destroyBilancioCharts(): void {
        (this.bilancioChartInstances || []).forEach(ch => {
            try { ch.destroy(); } catch (_) {}
        });
        this.bilancioChartInstances = [];
    }

    private renderBilancioCharts(dataset: any): void {
        const container = document.getElementById('bilancioChartsContainer');
        if (!container) { return; }
        this.destroyBilancioCharts();
        container.innerHTML = '';

        const ChartCtor = (typeof Chart !== 'undefined') ? Chart : null;
        const charts = (dataset || {}).charts || {};

        if (!ChartCtor) {
            container.innerHTML = '<div class="alert alert-warning">Grafici non disponibili: Chart.js non è caricato.</div>';
            return;
        }

        const escapeHtml = (s: string) => {
            const div = document.createElement('div');
            div.appendChild(document.createTextNode(s || ''));
            return div.innerHTML;
        };

        const mkCard = (titleHtml: string): HTMLElement => {
            const card = document.createElement('div');
            card.className = 'card shadow-sm mb-3';
            const header = document.createElement('div');
            header.className = 'card-header bg-white d-flex align-items-center';
            header.innerHTML = '<div class="fw-semibold">' + titleHtml + '</div>';
            const body = document.createElement('div');
            body.className = 'card-body';
            card.appendChild(header);
            card.appendChild(body);
            container.appendChild(card);
            return body;
        };

        const toPct = (v: any): number | null => (typeof v === 'number' && isFinite(v) ? v : null);

        Object.keys(charts).forEach(key => {
            const ch = charts[key];
            if (!ch) { return; }
            const type = ch.type || 'bar';
            const labels = ch.labels || [];
            const values = (ch.data || ch.values || []).map(toPct);
            const title = ch.title || key;

            const body = mkCard('<i class="bi bi-bar-chart-line me-2 text-primary"></i>' + escapeHtml(title));
            const canvas = document.createElement('canvas');
            canvas.height = 260;
            body.appendChild(canvas);

            const baseColors = ['#0d6efd', '#198754', '#ffc107', '#dc3545', '#6f42c1', '#0dcaf0', '#20c997', '#adb5bd'];
            const bg = labels.map((_: any, i: number) => baseColors[i % baseColors.length]);

            const chart = new ChartCtor(canvas.getContext('2d'), {
                type: type === 'pie' ? 'pie' : type === 'line' ? 'line' : 'bar',
                data: {
                    labels,
                    datasets: [{
                        label: ch.label || '%',
                        data: values.map((v: any) => (v === null ? 0 : v)),
                        backgroundColor: type === 'pie' ? bg : 'rgba(13,110,253,0.65)',
                        borderColor: type === 'pie' ? bg : 'rgba(13,110,253,1)',
                        borderWidth: 1,
                        ...(type === 'line' ? { tension: 0.25, pointRadius: 3 } : {})
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: type === 'pie', position: 'bottom' } },
                    ...(type !== 'pie' ? { scales: { y: { beginAtZero: true } } } : {})
                }
            });
            this.bilancioChartInstances.push(chart);
        });

        if (Object.keys(charts).length === 0 && dataset.summary) {
            const body = mkCard('<i class="bi bi-info-circle me-2 text-primary"></i>Riepilogo');
            body.innerHTML = '<p class="small">' + escapeHtml(typeof dataset.summary === 'string' ? dataset.summary : JSON.stringify(dataset.summary)) + '</p>';
        }
    }

    /* ── Evaluate schema ─────────────────────────── */

    evaluateSection(result: SectionResult): void {
        if (!result.files.length || !result.section.schemaKey) { return; }

        const expectedSchema = result.section.schemaKey;
        result.evaluation = { loading: true };
        const payload = {
            schema_key: expectedSchema,
            files: result.files.map(f => ({ url: f.url, name: f.name || f.title || '' }))
        };

        this.transparencyService.evaluateBatch(payload).pipe(
            catchError(err => {
                const detail = err?.error?.error || err?.error?.detail || err?.error?.message
                    || err?.message || 'Errore sconosciuto';
                return of({ error: true, errorDetail: detail, httpStatus: err?.status });
            })
        ).subscribe(res => {
            // Post-process: il backend ignora schema_key e inferisce gli schema
            // autonomamente. Filtriamo i risultati per mostrare solo la conformità
            // relativa allo schema atteso dalla sezione.
            if (res && res.results && !res.error) {
                res.results = res.results.map((r: any) => {
                    const matchesExpected = (r.schema_keys || []).includes(expectedSchema);
                    const hasWrongSchema = (r.schema_keys || []).length > 0 && !matchesExpected;
                    return {
                        ...r,
                        // Conforme solo se lo schema atteso è tra quelli inferiti
                        eligible: r.eligible && matchesExpected,
                        // Stato specifico per questa sezione
                        conformityNote: matchesExpected
                            ? 'Conforme allo schema ' + expectedSchema
                            : hasWrongSchema
                                ? 'Schema non corrispondente (atteso: ' + expectedSchema + ')'
                                : r.error || 'Non classificabile per ' + expectedSchema
                    };
                });
                // Ricalcola conteggio conformi
                res.conformCount = res.results.filter((r: any) => r.eligible).length;
            }
            result.evaluation = res;
        });
    }

    /* ── Navigate back ───────────────────────────── */

    goBack(): void {
        this.router.navigate(['/transparency']);
    }

    /* ── Coverage bar percent ────────────────────── */

    get coveragePercent(): number {
        return this.totalSections ? Math.round((this.coveredCount / this.totalSections) * 100) : 0;
    }

    /* ── File helpers ────────────────────────────── */

    getFileIcon(file: TreeFile): string {
        const url = file.name || file.url || '';
        const m = url.match(/\.(pdf|docx?|xlsx?|csv|xml|zip|rar|7z|p7m|odt|ods|odp|rtf|txt|png|jpe?g|gif|svg)(?:[\/?#]|$)/i);
        const ext = m ? m[1].toLowerCase() : '';
        switch (ext) {
            case 'pdf': return 'bi-file-earmark-pdf text-danger';
            case 'doc': case 'docx': return 'bi-file-earmark-word text-primary';
            case 'xls': case 'xlsx': case 'csv': return 'bi-file-earmark-excel text-success';
            case 'xml': return 'bi-file-earmark-code text-info';
            case 'zip': case 'rar': case '7z': return 'bi-file-earmark-zip text-warning';
            case 'p7m': return 'bi-file-earmark-lock text-secondary';
            case 'odt': case 'ods': case 'odp': return 'bi-file-earmark-richtext text-primary';
            case 'rtf': case 'txt': return 'bi-file-earmark-text text-secondary';
            case 'png': case 'jpg': case 'jpeg': case 'gif': case 'svg': return 'bi-file-earmark-image text-success';
            default: return 'bi-link-45deg text-info';
        }
    }

    downloadFile(url: string): void {
        window.open(this.transparencyService.getDownloadUrl(url), '_blank');
    }
}
