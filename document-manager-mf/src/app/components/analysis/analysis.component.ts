import { Component, OnInit, OnDestroy, NgZone } from '@angular/core';
import { Router } from '@angular/router';
import { DomSanitizer } from '@angular/platform-browser';

declare var Chart: any;  // Chart.js loaded via CDN
import { Subject, of, forkJoin } from 'rxjs';
import { debounceTime, distinctUntilChanged, switchMap, catchError, takeUntil } from 'rxjs/operators';
import {
    TransparencyService,
    Administration,
    TreeNode,
    TreeFile,
    PublishingSchema
} from '../../services/transparency.service';

/* ── Sezioni d.lgs. 33/2013 ──────────────────────────── */
interface ATSection {
    id: string;
    label: string;
    articolo: string;
    schemaKey: string | null;
}

interface SectionData {
    files: TreeFile[];
    branch: TreeNode | null;
    schemaId: string;
}

const AT_SECTIONS: ATSection[] = [
    { id: 'disposizioni-generali', label: 'Disposizioni generali',             articolo: 'Art. 12',    schemaKey: null },
    { id: 'organizzazione',        label: 'Organizzazione',                    articolo: 'Art. 13',    schemaKey: 'art13' },
    { id: 'consulenti',            label: 'Consulenti e collaboratori',         articolo: 'Art. 15',    schemaKey: null },
    { id: 'personale',             label: 'Personale',                          articolo: 'Art. 16-17', schemaKey: null },
    { id: 'bandi-concorso',        label: 'Bandi di concorso',                 articolo: 'Art. 19',    schemaKey: null },
    { id: 'performance',           label: 'Performance',                       articolo: 'Art. 20',    schemaKey: null },
    { id: 'enti-controllati',      label: 'Enti controllati',                  articolo: 'Art. 22',    schemaKey: null },
    { id: 'attivita-procedimenti', label: 'Attivit\u00e0 e procedimenti',      articolo: 'Art. 24',    schemaKey: null },
    { id: 'provvedimenti',         label: 'Provvedimenti',                     articolo: 'Art. 23',    schemaKey: null },
    { id: 'bandi-gara',           label: 'Bandi di gara e contratti',          articolo: 'Art. 37',    schemaKey: null },
    { id: 'sovvenzioni',           label: 'Sovvenzioni e contributi',          articolo: 'Art. 26-27', schemaKey: null },
    { id: 'bilanci',              label: 'Bilanci',                            articolo: 'Art. 29',    schemaKey: null },
    { id: 'pagamenti',            label: 'Pagamenti dell\'amministrazione',    articolo: 'Art. 4-bis', schemaKey: 'art4-bis' },
    { id: 'controlli-rilievi',    label: 'Controlli e rilievi sull\'amm.',     articolo: 'Art. 31',    schemaKey: 'art31' },
];

const SECTION_MATCH_KEYWORDS: { [key: string]: string[] } = {
    'disposizioni-generali': ['disposizioni generali', 'programma triennale', 'piano triennale'],
    'organizzazione':        ['organizzazione', 'organi di indirizzo', 'organigramma', 'articolazione degli uffici', 'organi politico'],
    'consulenti':            ['consulenti', 'collaboratori', 'incarichi di collaborazione'],
    'personale':             ['personale', 'dotazione organica', 'costo del personale', 'tassi di assenza', 'incarichi conferiti', 'contrattazione'],
    'bandi-concorso':        ['bandi di concorso', 'concorsi', 'selezioni'],
    'performance':           ['performance', 'piano della performance', 'relazione sulla performance', 'valutazione'],
    'enti-controllati':      ['enti controllati', 'enti vigilati', 'societ\u00e0 partecipate', 'enti di diritto privato'],
    'attivita-procedimenti': ['attivit\u00e0 e procedimenti', 'procedimenti', 'dati aggregati', 'tipologie di procedimento'],
    'provvedimenti':         ['provvedimenti', 'provvedimenti dirigenti', 'provvedimenti organi'],
    'bandi-gara':           ['bandi di gara', 'contratti', 'gare', 'avvisi'],
    'sovvenzioni':           ['sovvenzioni', 'contributi', 'sussidi', 'vantaggi economici', 'criteri e modalit\u00e0'],
    'bilanci':              ['bilanci', 'bilancio preventivo', 'bilancio consuntivo', 'piano degli indicatori'],
    'pagamenti':            ['pagamenti', 'iban', 'pagamenti informatici', 'indicatore di tempestivit\u00e0'],
    'controlli-rilievi':    ['controlli e rilievi', 'oiv', 'organismo indipendente', 'organi di revisione', 'corte dei conti', 'rilievi'],
};

const BILANCIO_KEYWORDS = ['bilancio', 'consuntivo', 'preventivo', 'rendiconto'];

@Component({
    selector: 'dm-analysis',
    templateUrl: './analysis.component.html',
    styleUrls: ['./analysis.component.scss']
})
export class AnalysisComponent implements OnInit, OnDestroy {

    /* ── PA Context ─────────────────────────────────── */
    paCode = '';
    paName = '';
    rootURL = '';

    /* ── PA search ──────────────────────────────────── */
    paSearchQuery = '';
    paSearchResults: Administration[] = [];
    showPaSearch = false;
    searching = false;

    /* ── Data loading ───────────────────────────────── */
    loading = false;
    loadError = '';

    /* ── AT Sections ────────────────────────────────── */
    atSections = AT_SECTIONS;
    sectionData: { [key: string]: SectionData } = {};
    selectedSection: ATSection | null = null;
    coveredCount = 0;
    totalSections = AT_SECTIONS.length;
    coveragePct = 0;

    /* ── Tree & Files ───────────────────────────────── */
    crawledTree: any = null;
    allFiles: TreeFile[] = [];
    anacSchemas: PublishingSchema[] = [];

    /* ── AI Modal ───────────────────────────────────── */
    showAiModal = false;
    aiLoading = false;
    aiContent = '';

    /* ── Bilancio Offcanvas ─────────────────────────── */
    showBilancioPanel = false;
    bilancioLoading = false;
    bilancioResult: any = null;
    private bilancioChartInstances: any[] = [];

    /* ── Schema Evaluation ──────────────────────────── */
    schemaEvalLoading = false;
    schemaEvalResults: any[] = [];
    schemaEvalDone = false;

    /* ── Extracted Data ─────────────────────────────── */
    extractedData: any = null;
    extractLoading = false;

    /* ── Strategic Analysis ──────────────────────────── */
    showStrategicReport = false;
    strategicLoading = false;
    strategicReport = '';
    strategicError = '';

    /* ── Internal ───────────────────────────────────── */
    private destroy$ = new Subject<void>();
    private searchSubject = new Subject<string>();

    constructor(
        private transparencyService: TransparencyService,
        private router: Router,
        private sanitizer: DomSanitizer,
        private ngZone: NgZone
    ) { }

    ngOnInit(): void {
        const ctx = JSON.parse(sessionStorage.getItem('pa_context') || '{}');
        this.paCode = ctx.code || '';
        this.paName = ctx.name || '';
        this.rootURL = ctx.rootURL || '';

        if (this.paCode && this.rootURL) {
            this.loadAllData();
        }

        this.searchSubject.pipe(
            debounceTime(300),
            distinctUntilChanged(),
            takeUntil(this.destroy$),
            switchMap(q => {
                if (!q || q.length < 2) { return of([]); }
                this.searching = true;
                return this.transparencyService.searchAdministrations(q).pipe(
                    catchError(() => of([]))
                );
            })
        ).subscribe(results => {
            this.paSearchResults = results;
            this.showPaSearch = results.length > 0;
            this.searching = false;
        });
    }

    ngOnDestroy(): void {
        this.destroy$.next();
        this.destroy$.complete();
    }

    /* ══════════════════════════════════════════════════
       PA SEARCH / SELECTION
       ══════════════════════════════════════════════════ */

    onPaSearchInput(): void {
        this.searchSubject.next(this.paSearchQuery);
    }

    selectPA(pa: Administration): void {
        this.paCode = pa.code;
        this.paName = pa.name;
        this.paSearchQuery = '';
        this.showPaSearch = false;
        this.selectedSection = null;

        this.transparencyService.getTransparencyUrl(pa.code).pipe(
            catchError(() => of({ url: '' }))
        ).subscribe((res: any) => {
            this.rootURL = res?.url || res?.transparency_url || '';
            if (!this.rootURL && pa.website) {
                const w = pa.website;
                const base = w.startsWith('http') ? w : 'https://' + w;
                this.rootURL = base.replace(/\/$/, '') + '/amministrazione-trasparente';
            }
            sessionStorage.setItem('pa_context', JSON.stringify({
                code: this.paCode, name: this.paName, rootURL: this.rootURL, ts: Date.now()
            }));
            this.loadAllData();
        });
    }

    clearPA(): void {
        this.paCode = '';
        this.paName = '';
        this.rootURL = '';
        this.crawledTree = null;
        this.allFiles = [];
        this.sectionData = {};
        this.selectedSection = null;
        this.coveredCount = 0;
        this.coveragePct = 0;
        sessionStorage.removeItem('pa_context');
    }

    hidePaSearch(): void {
        setTimeout(() => this.showPaSearch = false, 200);
    }

    /* ══════════════════════════════════════════════════
       DATA LOADING
       ══════════════════════════════════════════════════ */

    loadAllData(): void {
        if (!this.paCode) { return; }
        this.loading = true;
        this.loadError = '';
        this.selectedSection = null;
        this.sectionData = {};

        forkJoin({
            tree: this.transparencyService.getStructure(this.paCode, this.rootURL).pipe(
                catchError(() => of([]))
            ),
            files: this.transparencyService.getFiles(this.paCode, this.rootURL, undefined, 20000).pipe(
                catchError(() => of([]))
            ),
            schemas: this.transparencyService.getPublishingSchemas().pipe(
                catchError(() => of([]))
            )
        }).subscribe(({ tree, files, schemas }) => {
            this.crawledTree = tree;
            this.allFiles = files || [];
            this.anacSchemas = (schemas as any)?.schemas || schemas || [];
            this.mapFilesToSections();
            this.loading = false;
        });
    }

    private mapFilesToSections(): void {
        AT_SECTIONS.forEach(sec => {
            this.sectionData[sec.id] = { files: [], branch: null, schemaId: '' };
        });

        AT_SECTIONS.forEach(sec => {
            if (sec.schemaKey) {
                const schema = this.anacSchemas.find((s: any) =>
                    ((s as any).key || (s as any).id || '').toLowerCase().includes(sec.schemaKey!)
                );
                if (schema) {
                    this.sectionData[sec.id].schemaId = (schema as any).id || (schema as any).key || '';
                }
            }
        });

        this.allFiles.forEach(file => {
            const searchText = [
                file.path_text || '',
                file.path_labeled || '',
                file.title || '',
                file.meta?.anchor_text || ''
            ].join(' ').toLowerCase();

            for (const sec of AT_SECTIONS) {
                const keywords = SECTION_MATCH_KEYWORDS[sec.id] || [];
                if (keywords.some(kw => searchText.includes(kw))) {
                    this.sectionData[sec.id].files.push(file);
                    break;
                }
            }
        });

        if (this.crawledTree) {
            const firstLevel = Array.isArray(this.crawledTree)
                ? this.crawledTree
                : (this.crawledTree.children || [this.crawledTree]);
            AT_SECTIONS.forEach(sec => {
                this.sectionData[sec.id].branch = this.findMatchingBranch(
                    firstLevel, SECTION_MATCH_KEYWORDS[sec.id] || []
                );
            });
        }

        this.coveredCount = AT_SECTIONS.filter(s =>
            this.sectionData[s.id].files.length > 0 || this.sectionData[s.id].branch
        ).length;
        this.coveragePct = this.totalSections > 0
            ? Math.round((this.coveredCount / this.totalSections) * 100) : 0;
    }

    private findMatchingBranch(nodes: any[], keywords: string[]): TreeNode | null {
        if (!nodes || !keywords.length) { return null; }
        const arr = Array.isArray(nodes) ? nodes : [nodes];
        for (const node of arr) {
            const title = (node.title || node.label || node.text || '').toLowerCase().trim();
            if (keywords.some(kw => title.includes(kw))) { return node; }
        }
        for (const node of arr) {
            if (node.children) {
                for (const child of node.children) {
                    const t = (child.title || child.label || child.text || '').toLowerCase().trim();
                    if (keywords.some(kw => t.includes(kw))) { return child; }
                }
            }
        }
        return null;
    }

    /* ══════════════════════════════════════════════════
       SECTION SELECTION
       ══════════════════════════════════════════════════ */

    selectSection(sec: ATSection): void {
        this.selectedSection = sec;
        this.schemaEvalDone = false;
        this.schemaEvalResults = [];
        this.extractedData = null;
    }

    isSectionSelected(sec: ATSection): boolean {
        return this.selectedSection?.id === sec.id;
    }

    getSectionFiles(): TreeFile[] {
        if (!this.selectedSection) { return []; }
        return this.sectionData[this.selectedSection.id]?.files || [];
    }

    getSectionBranch(): TreeNode | null {
        if (!this.selectedSection) { return null; }
        return this.sectionData[this.selectedSection.id]?.branch || null;
    }

    hasContent(sec: ATSection): boolean {
        const data = this.sectionData[sec.id];
        return data ? (data.files.length > 0 || !!data.branch) : false;
    }

    hasSchema(sec: ATSection): boolean {
        return !!sec.schemaKey && !!this.sectionData[sec.id]?.schemaId;
    }

    getFileCount(sec: ATSection): number {
        return this.sectionData[sec.id]?.files?.length || 0;
    }

    /* ══════════════════════════════════════════════════
       FILE UTILITIES
       ══════════════════════════════════════════════════ */

    fileExt(url: string): string {
        const m = (url || '').match(/\.(pdf|docx?|xlsx?|csv|xml|zip|rar|7z|p7m|odt|ods|odp|rtf|txt|png|jpe?g|gif|svg)(?:[\/?#]|$)/i);
        return m ? m[1].toLowerCase() : '';
    }

    fileExtBadgeClass(url: string): string {
        const ext = this.fileExt(url);
        if (ext === 'pdf') { return 'bg-danger'; }
        if (['xls', 'xlsx', 'csv'].includes(ext)) { return 'bg-success'; }
        if (['doc', 'docx'].includes(ext)) { return 'bg-info'; }
        return 'bg-secondary';
    }

    fileExtLabel(url: string): string {
        const ext = this.fileExt(url);
        return ext ? ext.toUpperCase() : 'LINK';
    }

    /** Bootstrap Icons class per tipo file (colorata) */
    fileIcon(url: string): string {
        const ext = this.fileExt(url);
        switch (ext) {
            case 'pdf':  return 'bi-file-earmark-pdf text-danger';
            case 'doc':  case 'docx': return 'bi-file-earmark-word text-primary';
            case 'xls':  case 'xlsx': case 'csv': return 'bi-file-earmark-excel text-success';
            case 'xml':  return 'bi-file-earmark-code text-info';
            case 'zip':  case 'rar': case '7z': return 'bi-file-earmark-zip text-warning';
            case 'p7m':  return 'bi-file-earmark-lock text-secondary';
            case 'odt':  case 'ods': case 'odp': return 'bi-file-earmark-richtext text-primary';
            case 'rtf':  case 'txt': return 'bi-file-earmark-text text-secondary';
            case 'png': case 'jpg': case 'jpeg': case 'gif': case 'svg': return 'bi-file-earmark-image text-success';
            default:     return 'bi-link-45deg text-info';
        }
    }

    isBilancioFile(file: TreeFile): boolean {
        const text = ((file.name || '') + (file.url || '') + (file.title || '') + (file.path_text || '')).toLowerCase();
        const extOk = /\.(pdf|xls|xlsx|csv)\b/i.test(file.url || '');
        return extOk && BILANCIO_KEYWORDS.some(kw => text.includes(kw));
    }

    fileTitle(file: TreeFile): string {
        return file.title || file.path_text || file.name || file.url || '';
    }

    /* ══════════════════════════════════════════════════
       BRANCH TREE FLATTENING
       ══════════════════════════════════════════════════ */

    flattenBranch(branch: TreeNode): { node: TreeNode; depth: number; isFile: boolean }[] {
        const result: { node: TreeNode; depth: number; isFile: boolean }[] = [];
        const walk = (n: TreeNode, depth: number) => {
            const isFile = n.type === 'file' || (!n.children || n.children.length === 0);
            result.push({ node: n, depth, isFile });
            if (n.children) { n.children.forEach(c => walk(c, depth + 1)); }
        };
        if (branch.children) { branch.children.forEach(c => walk(c, 0)); }
        return result;
    }

    /* ══════════════════════════════════════════════════
       AI DOCUMENT ANALYSIS
       ══════════════════════════════════════════════════ */

    analyzeDocument(url: string): void {
        this.showAiModal = true;
        this.aiLoading = true;
        this.aiContent = '';
        this.transparencyService.analyzeDocument({ url }).pipe(
            catchError(err => {
                const detail = err?.error?.detail || err?.error?.error || err?.error?.message || err?.message || 'errore sconosciuto';
                this.aiContent = '<div class="alert alert-danger"><i class="bi bi-exclamation-triangle me-2"></i><strong>Errore:</strong> ' + detail + '</div>';
                this.aiLoading = false;
                return of(null);
            })
        ).subscribe(res => {
            if (res) {
                const model = this.displayModelName(res?.meta?.model || '');
                const modelLine = model ? '<div class="small text-muted mb-2">Modello: ' + model + '</div>' : '';
                this.aiContent = modelLine + this.parseMarkdown(res.result || res.content || JSON.stringify(res));
            }
            this.aiLoading = false;
        });
    }

    closeAiModal(): void { this.showAiModal = false; this.aiContent = ''; }

    /* ══════════════════════════════════════════════════
       BILANCIO ANALYSIS
       ══════════════════════════════════════════════════ */

    runBilancioAnalysis(file: TreeFile): void {
        this.showBilancioPanel = true;
        this.bilancioLoading = true;
        this.bilancioResult = null;
        this.destroyBilancioCharts();
        this.transparencyService.getBilanciDataset({
            url: file.url, title: file.name || file.title || '', pa_id: this.paCode
        }).pipe(
            catchError(err => {
                const detail = err?.error?.detail || err?.error?.error || err?.error?.message || err?.message || 'Errore analisi bilancio';
                this.bilancioResult = { error: detail };
                this.bilancioLoading = false;
                return of(null);
            })
        ).subscribe(res => {
            if (res) {
                this.bilancioResult = res;
                // Render Chart.js charts after Angular updates the DOM
                if (res.status === 'success' && res.dataset) {
                    setTimeout(() => this.renderBilancioCharts(res.dataset), 50);
                }
            }
            this.bilancioLoading = false;
        });
    }

    closeBilancioPanel(): void {
        this.showBilancioPanel = false;
        this.bilancioResult = null;
        this.bilancioLoading = false;
        this.destroyBilancioCharts();
    }

    copyBilancioJson(): void {
        const el = document.getElementById('bilancioDatasetJson');
        const raw = el?.textContent || '';
        if (navigator.clipboard && raw) {
            navigator.clipboard.writeText(raw).catch(() => {});
        }
    }

    /** Destroy all Chart.js instances */
    private destroyBilancioCharts(): void {
        (this.bilancioChartInstances || []).forEach(ch => {
            try { ch.destroy(); } catch (_) {}
        });
        this.bilancioChartInstances = [];
    }

    /** Render Chart.js charts — ported from original app.js renderBilancioCharts() */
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
            header.className = 'card-header bg-white d-flex align-items-center justify-content-between';
            header.innerHTML = '<div class="fw-semibold">' + titleHtml + '</div>';
            const body = document.createElement('div');
            body.className = 'card-body';
            card.appendChild(header);
            card.appendChild(body);
            container.appendChild(card);
            return body;
        };

        const toPct = (v: any): number | null => (typeof v === 'number' && isFinite(v) ? v : null);
        const toColors = (vals: any[], okColor: string, nullColor: string) =>
            (vals || []).map((v: any) => (toPct(v) === null ? nullColor : okColor));

        const addBar = (title: string, labels: string[], values: any[]) => {
            const body = mkCard('<i class="bi bi-bar-chart-line me-2 text-primary"></i>' + escapeHtml(title));
            const canvas = document.createElement('canvas');
            canvas.height = 260;
            body.appendChild(canvas);
            const vals = (values || []).map(toPct);
            const chart = new ChartCtor(canvas.getContext('2d'), {
                type: 'bar',
                data: {
                    labels: labels || [],
                    datasets: [{
                        label: '%',
                        data: vals.map((v: any) => (v === null ? 0 : v)),
                        backgroundColor: toColors(vals, 'rgba(13,110,253,0.65)', 'rgba(108,117,125,0.25)'),
                        borderColor: toColors(vals, 'rgba(13,110,253,1)', 'rgba(108,117,125,0.35)'),
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false }, tooltip: { callbacks: { label: (ctx: any) => ctx.parsed.y + '%' } } },
                    scales: { y: { beginAtZero: true, max: 100, ticks: { callback: (v: any) => v + '%' } } }
                }
            });
            this.bilancioChartInstances.push(chart);
        };

        const addPie = (title: string, labels: string[], values: any[]) => {
            const body = mkCard('<i class="bi bi-pie-chart me-2 text-primary"></i>' + escapeHtml(title));
            const canvas = document.createElement('canvas');
            canvas.height = 240;
            body.appendChild(canvas);
            const vals = (values || []).map(toPct);
            const baseColors = ['#0d6efd', '#198754', '#ffc107', '#dc3545', '#6f42c1', '#0dcaf0', '#20c997', '#adb5bd'];
            const bg = (labels || []).map((_: any, i: number) => (vals[i] === null ? 'rgba(108,117,125,0.25)' : baseColors[i % baseColors.length]));
            const chart = new ChartCtor(canvas.getContext('2d'), {
                type: 'pie',
                data: { labels: labels || [], datasets: [{ data: vals.map((v: any) => (v === null ? 0 : v)), backgroundColor: bg, borderWidth: 1 }] },
                options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } } }
            });
            this.bilancioChartInstances.push(chart);
        };

        const addLine = (title: string, xLabels: string[], series: any[]) => {
            const body = mkCard('<i class="bi bi-graph-up me-2 text-primary"></i>' + escapeHtml(title));
            const canvas = document.createElement('canvas');
            canvas.height = 240;
            body.appendChild(canvas);
            const vals = (series || []).map(toPct);
            const chart = new ChartCtor(canvas.getContext('2d'), {
                type: 'line',
                data: {
                    labels: xLabels || [],
                    datasets: [{
                        label: '%',
                        data: vals,
                        borderColor: 'rgba(25,135,84,1)',
                        backgroundColor: 'rgba(25,135,84,0.15)',
                        pointRadius: 3,
                        spanGaps: false,
                        tension: 0.25
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: { y: { beginAtZero: true, max: 100, ticks: { callback: (v: any) => v + '%' } } }
                }
            });
            this.bilancioChartInstances.push(chart);
        };

        const addHeatmap = (title: string, xLabels: string[], yLabels: string[], matrix: any[][]) => {
            const body = mkCard('<i class="bi bi-grid-3x3-gap me-2 text-primary"></i>' + escapeHtml(title));
            const x = Array.isArray(xLabels) ? xLabels : [];
            const y = Array.isArray(yLabels) ? yLabels : [];
            const m = Array.isArray(matrix) ? matrix : [];
            const flat: number[] = [];
            for (let i = 0; i < m.length; i++) {
                const row = Array.isArray(m[i]) ? m[i] : [];
                for (let j = 0; j < row.length; j++) {
                    const v = toPct(row[j]);
                    if (v !== null) { flat.push(v); }
                }
            }
            const min = flat.length ? Math.min(...flat) : 0;
            const max = flat.length ? Math.max(...flat) : 100;
            const color = (v: any) => {
                const vv = toPct(v);
                if (vv === null) { return 'rgba(108,117,125,0.12)'; }
                const t = max === min ? 0.5 : (vv - min) / (max - min);
                const g = Math.round(210 * t);
                const r = Math.round(220 * (1 - t));
                return 'rgba(' + r + ',' + g + ',120,0.55)';
            };

            const table = document.createElement('table');
            table.className = 'table table-sm align-middle mb-0';
            const thead = document.createElement('thead');
            thead.className = 'table-light';
            const trh = document.createElement('tr');
            trh.innerHTML = '<th style="width:260px">KPI</th>' + x.map(xx => '<th class="text-center">' + escapeHtml(xx) + '</th>').join('');
            thead.appendChild(trh);
            table.appendChild(thead);
            const tbody = document.createElement('tbody');
            y.forEach((yy: string, i: number) => {
                const tr = document.createElement('tr');
                tr.innerHTML = '<td class="small">' + escapeHtml(yy) + '</td>';
                x.forEach((_: any, j: number) => {
                    const v = (m[i] && Array.isArray(m[i])) ? m[i][j] : null;
                    const vv = toPct(v);
                    const td = document.createElement('td');
                    td.className = 'text-center small';
                    td.style.background = color(vv);
                    td.style.borderRadius = '6px';
                    td.textContent = vv === null ? '—' : vv + '%';
                    tr.appendChild(td);
                });
                tbody.appendChild(tr);
            });
            table.appendChild(tbody);
            body.appendChild(table);
        };

        // ── Map chart keys to render functions (same order as original) ──
        if (charts.spesa_macro_common_size) {
            addBar('Spesa (common-size)', charts.spesa_macro_common_size.x_labels, charts.spesa_macro_common_size.values_pct);
        }
        if (charts.entrate_macro_common_size) {
            addBar('Entrate (common-size)', charts.entrate_macro_common_size.x_labels, charts.entrate_macro_common_size.values_pct);
        }
        if (charts.corrente_vs_capitale_common_size) {
            addPie('Spesa Corrente vs Capitale', charts.corrente_vs_capitale_common_size.labels, charts.corrente_vs_capitale_common_size.values_pct);
        }
        if (charts.personale_quote) {
            addLine('Quota Personale su Spesa Corrente', charts.personale_quote.x_labels, charts.personale_quote.series);
        }
        if (charts.rigidita_spesa) {
            addLine('Rigidità Spesa', charts.rigidita_spesa.x_labels, charts.rigidita_spesa.series);
        }
        if (charts.saldo_corrente) {
            addBar('Saldo Corrente (waterfall semplificato)', charts.saldo_corrente.x_labels, charts.saldo_corrente.values_pct);
        }
        if (charts.onere_finanziario) {
            addLine('Onere Finanziario', charts.onere_finanziario.x_labels, charts.onere_finanziario.series);
        }
        if (charts.kpi_heatmap) {
            addHeatmap('KPI Heatmap', charts.kpi_heatmap.x_labels, charts.kpi_heatmap.y_labels, charts.kpi_heatmap.values_pct);
        }

        // If no charts rendered at all
        if (container.children.length === 0) {
            container.innerHTML = '<div class="alert alert-info small"><i class="bi bi-info-circle me-2"></i>Nessun grafico disponibile nel dataset.</div>';
        }
    }

    /* ══════════════════════════════════════════════════
       SCHEMA EVALUATION (BATCH)
       ══════════════════════════════════════════════════ */

    evaluateSchema(): void {
        if (!this.selectedSection) { return; }
        const data = this.sectionData[this.selectedSection.id];
        if (!data || !data.schemaId || data.files.length === 0) { return; }

        this.schemaEvalLoading = true;
        this.schemaEvalResults = [];
        this.schemaEvalDone = false;

        const branchHint = data.branch
            ? (data.branch.title || data.branch.label || '')
            : this.selectedSection.label;

        this.transparencyService.evaluateBatch({
            branch_hint: branchHint,
            files: data.files.map(f => ({ url: f.url, title: f.title || f.path_text || '' }))
        }).pipe(
            catchError(() => {
                this.schemaEvalLoading = false;
                return of(null);
            })
        ).subscribe(res => {
            if (res?.results) {
                this.schemaEvalResults = res.results;
            }
            this.schemaEvalDone = true;
            this.schemaEvalLoading = false;
        });
    }

    getEligibleResults(): any[] {
        return this.schemaEvalResults.filter(r => r.eligible);
    }

    getNotEligibleResults(): any[] {
        return this.schemaEvalResults.filter(r => !r.eligible);
    }

    /* ══════════════════════════════════════════════════
       STRUCTURED DATA EXTRACTION
       ══════════════════════════════════════════════════ */

    extractData(url: string, title: string, schemaId: string): void {
        this.extractLoading = true;
        this.extractedData = null;

        const branchHint = this.selectedSection
            ? (this.sectionData[this.selectedSection.id]?.branch?.title
               || this.sectionData[this.selectedSection.id]?.branch?.label
               || this.selectedSection.label)
            : '';

        this.transparencyService.extractStructuredData({
            url, title: title || '', schema_id: schemaId,
            branch_hint: branchHint, pa_id: this.paCode
        }).pipe(
            catchError(() => { this.extractLoading = false; return of(null); })
        ).subscribe(res => {
            if (res) { this.extractedData = { ...res, docTitle: title }; }
            this.extractLoading = false;
        });
    }

    /* ══════════════════════════════════════════════════
       STRATEGIC ANALYSIS (AI-powered)
       ══════════════════════════════════════════════════ */

    runStrategicAnalysis(): void {
        if (!this.paCode || !this.rootURL) { return; }
        this.showStrategicReport = true;
        this.strategicLoading = true;
        this.strategicReport = '';
        this.strategicError = '';

        // Send the AT root URL to the analyze endpoint — the AI will read the
        // transparency homepage and produce a strategic report.
        this.transparencyService.analyzeDocument({ url: this.rootURL }).pipe(
            catchError(err => {
                const detail = err?.error?.detail || err?.error?.error || err?.message || 'Errore durante l\'analisi strategica';
                this.strategicError = detail;
                this.strategicLoading = false;
                return of(null);
            })
        ).subscribe(res => {
            if (res) {
                const model = this.displayModelName(res?.meta?.model || '');
                const modelLine = model ? '<div class="small text-muted mb-2"><i class="bi bi-cpu me-1"></i>Modello: <strong>' + model + '</strong> | Modalità: ' + (res.mode || 'direct') + '</div>' : '';
                this.strategicReport = modelLine + this.buildStrategicHtml(res);
            }
            this.strategicLoading = false;
        });
    }

    private buildStrategicHtml(res: any): string {
        let html = '';

        // Local coverage summary
        html += '<div class="card mb-3 border-0 bg-light">';
        html += '<div class="card-body">';
        html += '<h6 class="text-primary mb-2"><i class="bi bi-shield-check me-2"></i>Copertura Amministrazione Trasparente</h6>';
        html += '<div class="d-flex gap-3 mb-2 small">';
        html += '<span><strong>' + this.coveredCount + '</strong> / ' + this.totalSections + ' sezioni coperte</span>';
        html += '<span class="badge ' + (this.coveragePct >= 70 ? 'bg-success' : this.coveragePct >= 40 ? 'bg-warning text-dark' : 'bg-danger') + '">' + this.coveragePct + '%</span>';
        html += '<span>' + this.allFiles.length + ' documenti totali</span>';
        html += '</div>';

        // Per-section summary
        html += '<table class="table table-sm table-bordered mb-0" style="font-size:12px">';
        html += '<thead class="table-light"><tr><th>Sezione</th><th>Articolo</th><th>Documenti</th><th>Stato</th></tr></thead><tbody>';
        for (const sec of this.atSections) {
            const data = this.sectionData[sec.id];
            const count = data?.files?.length || 0;
            const hasBranch = !!data?.branch;
            const covered = count > 0 || hasBranch;
            const badge = covered
                ? '<span class="badge bg-success">Coperta</span>'
                : '<span class="badge bg-secondary">Mancante</span>';
            html += '<tr><td>' + sec.label + '</td><td>' + sec.articolo + '</td><td>' + count + '</td><td>' + badge + '</td></tr>';
        }
        html += '</tbody></table>';
        html += '</div></div>';

        // AI analysis
        const aiText = res.result || res.content || '';
        if (aiText) {
            html += '<div class="mt-3">';
            html += '<h6 class="text-primary mb-2"><i class="bi bi-lightbulb me-2"></i>Analisi AI della pagina Amministrazione Trasparente</h6>';
            html += this.parseMarkdown(aiText);
            html += '</div>';
        }

        return html;
    }

    closeStrategicReport(): void {
        this.showStrategicReport = false;
        this.strategicReport = '';
        this.strategicError = '';
    }

    /* ══════════════════════════════════════════════════
       DOWNLOAD
       ══════════════════════════════════════════════════ */

    downloadFile(url: string): void {
        const iframe = document.createElement('iframe');
        iframe.style.display = 'none';
        iframe.src = this.transparencyService.getDownloadUrl(url);
        document.body.appendChild(iframe);
        setTimeout(() => iframe.remove(), 60000);
    }

    /* ══════════════════════════════════════════════════
       NAVIGATION
       ══════════════════════════════════════════════════ */

    goBack(): void {
        this.router.navigate(['/transparency']);
    }

    /* ══════════════════════════════════════════════════
       UTILITY HELPERS
       ══════════════════════════════════════════════════ */

    displayModelName(v: string): string {
        const s = (v || '').trim();
        if (!s) { return 'N/A'; }
        if (s.includes(':')) { return 'Ollama (' + s.split(':')[0] + ')'; }
        if (s.includes('llama-3') || s.includes('mixtral') || s.includes('gemma')) { return 'Groq (' + s + ')'; }
        if (s.includes('gpt-')) { return 'OpenAI'; }
        if (s.includes('claude')) { return 'Anthropic'; }
        return s.includes('/') ? s.split('/').pop() || s : s;
    }

    displayModeName(v: string): string {
        const m: Record<string, string> = {
            'deterministic': 'Analisi diretta',
            'llm_raw': 'Analisi AI (testo)',
            'llm_partial': 'Analisi AI (parziale)',
        };
        return m[(v || '').trim()] || v || '';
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

    objectKeys(obj: any): string[] {
        return obj ? Object.keys(obj).filter(k => !k.startsWith('_')) : [];
    }
}
