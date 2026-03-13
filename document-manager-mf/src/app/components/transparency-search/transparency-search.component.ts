import { Component, OnInit, OnDestroy, ViewChild, ElementRef, AfterViewInit } from '@angular/core';
import { Router } from '@angular/router';
import { DomSanitizer, SafeResourceUrl } from '@angular/platform-browser';
import { Subject, of, interval } from 'rxjs';
import { debounceTime, distinctUntilChanged, takeUntil, switchMap, catchError } from 'rxjs/operators';
import {
    TransparencyService,
    Administration,
    TreeNode,
    TreeFile,
    FeatureFlags
} from '../../services/transparency.service';
import { AdministrationStateService } from '../../services/administration-state.service';

declare var L: any;

/* ── Bilancio keyword detection ──────────────────────── */
const BILANCIO_KEYWORDS = ['bilancio', 'consuntivo', 'preventivo', 'rendiconto'];
const SCHEMA_CANDIDATE_EXTS = ['pdf', 'docx', 'xls', 'xlsx', 'csv', 'json', 'txt'];

@Component({
    selector: 'dm-transparency-search',
    templateUrl: './transparency-search.component.html',
    styleUrls: ['./transparency-search.component.scss']
})
export class TransparencySearchComponent implements OnInit, OnDestroy, AfterViewInit {

    /* ── Search ────────────────────────────────────── */
    searchQuery = '';
    searchResults: Administration[] = [];
    allPAs: Administration[] = [];
    showResults = false;
    searching = false;
    loadingPAs = false;

    /* ── Selected PA ───────────────────────────────── */
    selectedPA: Administration | null = null;
    paCode = '';
    rootURL = '';

    /* ── Tree ──────────────────────────────────────── */
    treeData: TreeNode[] = [];
    expandedNodes = new Set<string>();
    selectedNodeKey = '';
    loadingTree = false;
    treeError = '';
    treeUpdated = false;

    /* ── Files ─────────────────────────────────────── */
    files: TreeFile[] = [];
    allFiles: TreeFile[] = [];
    showFileList = false;
    loadingFiles = false;
    selectedFiles = new Set<string>();
    selectAllChecked = false;

    /* ── Preview ───────────────────────────────────── */
    previewUrl = '';
    safePreviewUrl: SafeResourceUrl | null = null;
    previewTitle = '';
    showMap = true;

    /* ── Selected node for metadata ────────────────── */
    selectedNode: TreeNode | null = null;

    /* ── Crawl ─────────────────────────────────────── */
    crawling = false;
    crawlMessage = '';
    showCrawlConfirm = false;

    /* ── Sync ──────────────────────────────────────── */
    syncStatus = 'idle';
    syncLabel = 'Verifica...';

    /* ── AI Modal ──────────────────────────────────── */
    showAiModal = false;
    aiLoading = false;
    aiContent = '';
    aiModel = '';

    /* ── RAG Offcanvas ─────────────────────────────── */
    showRagPanel = false;
    ragLoading = false;
    ragSections: any[] = [];
    ragInvalid: any[] = [];
    ragFileCount = 0;
    ragModel = '';

    /* ── RAG Chat Validation ────────────────────────── */
    ragChatValidating = false;
    showRagValidationPopup = false;
    ragValidationResults: any[] = [];
    ragValidationAllOk = false;
    ragValidationError = '';
    readonly RAG_CHAT_MAX_DOCS = 3;

    /* ── Schema Eval ───────────────────────────────── */
    showSchemaPanel = false;
    schemaResults: any[] = [];
    schemaLoading = false;
    extractError = '';

    /* ── Bilancio ──────────────────────────────────── */
    showBilancioPanel = false;
    bilancioLoading = false;
    bilancioResult: any = null;

    /* ── "Come funziona" ───────────────────────────── */
    showHowItWorks = false;

    /* ── Incongruence banner ───────────────────────── */
    showIncongruence = false;
    incongruenceText = '';

    /* ── Nav ───────────────────────────────────────── */
    navTrasparenzaEnabled = false;

    /* ── Features ──────────────────────────────────── */
    features: FeatureFlags = {};
    ragEnabled = true;

    /* ── Map ───────────────────────────────────────── */
    private map: any = null;
    private currentMarker: any = null;

    /* ── PA Tree/Files Cache ───────────────────────── */
    private paCache = new Map<string, {
        tree: TreeNode[];
        allFiles: TreeFile[];
        rootURL: string;
        ts: number;
    }>();
    private readonly CACHE_TTL = 5 * 60 * 1000; // 5 minutes

    /* ── Misc ──────────────────────────────────────── */
    private destroy$ = new Subject<void>();
    private searchSubject = new Subject<string>();
    private syncInterval: any;

    @ViewChild('searchInput') searchInput!: ElementRef;

    constructor(
        private transparencyService: TransparencyService,
        private router: Router,
        private sanitizer: DomSanitizer,
        private administrationStateService: AdministrationStateService
    ) { }

    /* ══════════════════════════════════════════════════
       LIFECYCLE
       ══════════════════════════════════════════════════ */

    ngOnInit(): void {
        this.transparencyService.getFeatures().pipe(
            catchError(() => of({}))
        ).subscribe((f: any) => {
            this.features = f;
            this.ragEnabled = f?.rag_enabled !== false;
        });

        this.searchSubject.pipe(
            debounceTime(300),
            distinctUntilChanged(),
            takeUntil(this.destroy$),
            switchMap(q => {
                if (!q || q.length < 2) {
                    this.searchResults = [];
                    this.showResults = false;
                    this.searching = false;
                    return of([]);
                }
                this.searching = true;
                this.showResults = true;
                return this.transparencyService.searchAdministrations(q, 50).pipe(
                    catchError(() => of([]))
                );
            })
        ).subscribe(results => {
            this.searchResults = results;
            this.showResults = results.length > 0 || this.searching;
            this.searching = false;
        });

        this.checkSyncStatus();
        this.syncInterval = setInterval(() => this.checkSyncStatus(), 10000);
    }

    ngAfterViewInit(): void { }

    ngOnDestroy(): void {
        this.destroy$.next();
        this.destroy$.complete();
        if (this.map) { this.map.remove(); this.map = null; }
        if (this.syncInterval) { clearInterval(this.syncInterval); }
    }

    /* ══════════════════════════════════════════════════
       SYNC STATUS
       ══════════════════════════════════════════════════ */

    checkSyncStatus(): void {
        this.transparencyService.getSyncStatus().pipe(
            catchError(() => of({ status: 'idle' }))
        ).subscribe((res: any) => {
            this.syncStatus = res?.status || 'idle';
            switch (this.syncStatus) {
                case 'synced': this.syncLabel = 'Sincronizzato'; break;
                case 'updating': this.syncLabel = 'Aggiornamento...'; break;
                case 'error': this.syncLabel = 'Errore sync'; break;
                default: this.syncLabel = 'In attesa'; break;
            }
        });
    }

    triggerSync(): void {
        this.syncLabel = 'Sincronizzazione...';
        this.syncStatus = 'updating';
        this.transparencyService.triggerSync().pipe(
            catchError(() => of(null))
        ).subscribe(() => {
            let polls = 0;
            const poller = setInterval(() => {
                polls++;
                if (polls > 20) { clearInterval(poller); return; }
                this.checkSyncStatus();
            }, 1000);
        });
    }

    getSyncBadgeClass(): string {
        switch (this.syncStatus) {
            case 'synced': return 'bg-success';
            case 'updating': return 'bg-warning text-dark';
            case 'error': return 'bg-danger';
            default: return 'bg-info';
        }
    }

    /* ══════════════════════════════════════════════════
       SEARCH
       ══════════════════════════════════════════════════ */

    onSearchInput(): void {
        this.searchSubject.next(this.searchQuery);
    }

    selectPA(pa: Administration): void {
        // If pa came from /api/pas it has no cf/city/etc. — enrich it first
        if (!pa.cf) {
            this.transparencyService.searchAdministrations(pa.name).pipe(
                catchError(() => of([]))
            ).subscribe(results => {
                const match = results.find(r =>
                    r.code === pa.code || r.name.toLowerCase() === pa.name.toLowerCase()
                );
                const enriched: Administration = match ? { ...pa, ...match } : pa;
                this.administrationStateService.setAdministration(enriched);
                this.selectedPA = enriched;
            });
        } else {
            this.administrationStateService.setAdministration(pa);
        }
        this.selectedPA = pa;
        this.paCode = pa.code;
        this.searchQuery = pa.name;
        this.showResults = false;
        this.showMap = true;
        this.previewUrl = '';
        this.safePreviewUrl = null;
        this.showFileList = false;
        this.files = [];
        this.selectedNode = null;
        this.navTrasparenzaEnabled = false;

        sessionStorage.setItem('pa_context', JSON.stringify({
            code: pa.code, name: pa.name, rootURL: pa.transparency_url || '', ts: Date.now()
        }));

        setTimeout(() => {
            this.initMap();
            this.geocodePA(pa);
        }, 200);

        // Check cache before making HTTP requests
        const cached = this.paCache.get(pa.code);
        if (cached && (Date.now() - cached.ts) < this.CACHE_TTL) {
            this.rootURL = cached.rootURL;
            this.treeData = cached.tree;
            this.allFiles = cached.allFiles;
            this.loadingTree = false;
            this.navTrasparenzaEnabled = this.treeData.length > 0;
            return;
        }

        this.discoverAndLoad();
    }

    clearSearch(): void {
        this.administrationStateService.clearSelection();
        this.searchQuery = '';
        this.selectedPA = null;
        this.paCode = '';
        this.rootURL = '';
        this.treeData = [];
        this.files = [];
        this.allFiles = [];
        this.previewUrl = '';
        this.safePreviewUrl = null;
        this.showFileList = false;
        this.showMap = true;
        this.selectedNode = null;
        this.navTrasparenzaEnabled = false;
        this.treeUpdated = false;
        this.showIncongruence = false;
        if (this.map) { this.map.remove(); this.map = null; }
        // Reset search — user must type again to search
        this.searchQuery = '';
        this.searchResults = [];
        this.showResults = false;
    }

    hideResults(): void {
        // Don't hide results if showing initial full list (empty query, no selected PA)
        if (!this.searchQuery && !this.selectedPA && this.searchResults.length > 0) {
            return;
        }
        setTimeout(() => this.showResults = false, 200);
    }

    getDisplayResults(): Administration[] {
        const MAX_DISPLAY = 100;
        return this.searchResults.slice(0, MAX_DISPLAY);
    }

    get hasMoreResults(): boolean {
        return this.searchResults.length > 100;
    }

    /* ══════════════════════════════════════════════════
       MAP (Leaflet)
       ══════════════════════════════════════════════════ */

    private initMap(): void {
        if (this.map) { this.map.invalidateSize(); return; }
        try {
            if (typeof L === 'undefined') { console.warn('Leaflet not loaded'); return; }
            const el = document.getElementById('leaflet-map');
            if (!el) { return; }
            this.map = L.map('leaflet-map', { zoomControl: true }).setView([41.8719, 12.5674], 6);

            // 3 tile providers with fallback (matching original)
            const osmLayer = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '&copy; OpenStreetMap',
                errorTileUrl: ''
            });
            osmLayer.on('tileerror', () => {
                try {
                    this.map.removeLayer(osmLayer);
                    L.tileLayer('https://{s}.tile.openstreetmap.fr/osmfr/{z}/{x}/{y}.png', {
                        attribution: '&copy; OSM France'
                    }).addTo(this.map);
                } catch (e) { }
            });
            osmLayer.addTo(this.map);

            setTimeout(() => this.map && this.map.invalidateSize(), 200);
            setTimeout(() => this.map && this.map.invalidateSize(), 1000);
            setTimeout(() => this.map && this.map.invalidateSize(), 3000);
        } catch (e) { console.warn('Map init failed', e); }
    }

    private geocodePA(pa: Administration): void {
        if (!this.map || typeof L === 'undefined') { return; }
        const query = [pa.address, pa.city, pa.region, 'Italy'].filter(Boolean).join(', ');
        fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(query)}`)
            .then(r => r.json())
            .then(data => {
                if (data && data.length > 0) {
                    const lat = parseFloat(data[0].lat);
                    const lon = parseFloat(data[0].lon);
                    if (this.currentMarker) { this.map.removeLayer(this.currentMarker); }
                    this.currentMarker = L.marker([lat, lon]).addTo(this.map);
                    this.currentMarker.bindPopup(`<b>${pa.name}</b><br>${pa.address || pa.city || ''}`).openPopup();
                    this.map.setView([lat, lon], 13);
                }
            })
            .catch(() => { });
    }

    showMapView(): void {
        this.showMap = true;
        this.showFileList = false;
        this.previewUrl = '';
        this.safePreviewUrl = null;
        this.previewTitle = 'Mappa';
        setTimeout(() => this.map && this.map.invalidateSize(), 100);
    }

    /* ══════════════════════════════════════════════════
       STRUCTURE / TREE
       ══════════════════════════════════════════════════ */

    private discoverAndLoad(): void {
        if (!this.paCode) { return; }
        this.loadingTree = true;
        this.treeError = '';
        this.transparencyService.getTransparencyUrl(this.paCode).pipe(
            catchError(() => of({ url: '' }))
        ).subscribe(res => {
            this.rootURL = res?.url || res?.transparency_url || '';
            if (!this.rootURL && this.selectedPA?.website) {
                const w = this.selectedPA.website;
                const base = w.startsWith('http') ? w : `https://${w}`;
                this.rootURL = base.replace(/\/$/, '') + '/amministrazione-trasparente';
            }
            if (this.rootURL) {
                const ctx = JSON.parse(sessionStorage.getItem('pa_context') || '{}');
                ctx.rootURL = this.rootURL;
                sessionStorage.setItem('pa_context', JSON.stringify(ctx));
            }
            this.loadStructure(false);
            this.loadAllFiles();
        });
    }

    private loadStructure(forceFresh: boolean): void {
        this.loadingTree = true;
        this.treeError = '';
        this.transparencyService.getStructure(this.paCode, this.rootURL, forceFresh).pipe(
            catchError(() => {
                this.treeError = 'Struttura non disponibile. Avviare un crawl.';
                this.loadingTree = false;
                return of([]);
            })
        ).subscribe(tree => {
            this.treeData = tree || [];
            this.loadingTree = false;
            this.navTrasparenzaEnabled = this.treeData.length > 0;
            if (this.treeUpdated) {
                setTimeout(() => this.treeUpdated = false, 6500);
            }
            this.updatePaCache();
        });
    }

    loadAllFiles(): void {
        this.loadingFiles = true;
        this.transparencyService.getFiles(this.paCode, this.rootURL, undefined, 20000).pipe(
            catchError(() => of([]))
        ).subscribe(files => {
            this.allFiles = files || [];
            this.loadingFiles = false;
            this.updatePaCache();
        });
    }

    /** Update the in-memory cache for the current PA */
    private updatePaCache(): void {
        if (!this.paCode) { return; }
        this.paCache.set(this.paCode, {
            tree: this.treeData,
            allFiles: this.allFiles,
            rootURL: this.rootURL,
            ts: Date.now()
        });
    }

    refreshTree(): void {
        this.treeError = '';
        this.loadStructure(false);
        this.loadAllFiles();
    }

    /* ── Tree interactions ────────────────────────── */

    toggleNode(node: TreeNode, event?: Event): void {
        if (event) { event.stopPropagation(); }
        const key = this.nodeKey(node);
        if (this.expandedNodes.has(key)) {
            this.expandedNodes.delete(key);
        } else {
            this.expandedNodes.add(key);
        }
    }

    isExpanded(node: TreeNode): boolean {
        return this.expandedNodes.has(this.nodeKey(node));
    }

    selectNode(node: TreeNode): void {
        this.selectedNodeKey = this.nodeKey(node);
        this.selectedNode = node;
        this.previewTitle = this.displayTitle(node);
        this.showIncongruence = false;

        // Build branch hint for schema eval
        const collectedFiles = this.collectFiles(node);

        if (collectedFiles.length > 0) {
            this.files = collectedFiles;
            this.showFileList = true;
            this.showMap = false;
            this.previewUrl = '';
            this.safePreviewUrl = null;
            this.selectedFiles.clear();
            this.selectAllChecked = false;

            // Incongruence detection
            this.detectIncongruence(node);
        } else if (node.url) {
            this.previewUrl = node.url;
            this.safePreviewUrl = this.sanitizer.bypassSecurityTrustResourceUrl(node.url);
            this.showFileList = false;
            this.showMap = false;
        } else {
            this.files = [];
            this.showFileList = false;
            this.previewUrl = '';
            this.safePreviewUrl = null;
            this.showMap = true;
            setTimeout(() => this.map && this.map.invalidateSize(), 100);
        }

        // Auto-expand
        if (this.hasChildren(node)) {
            const key = this.nodeKey(node);
            if (!this.expandedNodes.has(key)) { this.expandedNodes.add(key); }
        }
    }

    private detectIncongruence(node: TreeNode): void {
        const title = this.displayTitle(node).toLowerCase();
        // Only warn when the title references external site URLs (not the PA's own domain)
        const hasExternalUrl = /https?:\/\//.test(title) && !title.includes(this.paCode?.replace('_', '.') || '');
        const hasPianoIndicatori = title.includes('piano degli indicatori');
        // Avoid false positives: skip if title contains the PA's own domain (e.g. anticorruzione.it for ANAC)
        if (hasPianoIndicatori || (hasExternalUrl && this.collectFiles(node).length === 0)) {
            this.showIncongruence = true;
            this.incongruenceText = `La sezione "${this.displayTitle(node)}" potrebbe avere incongruenze tra struttura e documenti.`;
        }
    }

    dismissIncongruence(): void { this.showIncongruence = false; }

    private collectFiles(node: TreeNode): TreeFile[] {
        const files: TreeFile[] = [];
        if (node.type === 'file' && node.url) {
            files.push({
                url: node.url,
                name: node.label || node.title || node.url,
                type: node.type,
                meta: node.meta,
                title: node.title,
                path_text: (node as any).path_text,
                path_labeled: (node as any).path_labeled
            });
        }
        if (node.children) {
            for (const child of node.children) {
                files.push(...this.collectFiles(child));
            }
        }
        return files;
    }

    isSelected(node: TreeNode): boolean {
        return this.selectedNodeKey === this.nodeKey(node);
    }

    hasChildren(node: TreeNode): boolean {
        return !!(node.children && node.children.length > 0);
    }

    isFolder(node: TreeNode): boolean {
        return node.type === 'page' || this.hasChildren(node);
    }

    /** Restituisce la classe Bootstrap Icons per il nodo del treeview, 
     *  differenziando per tipo di file come nell'app originale */
    getNodeIcon(node: TreeNode): string {
        if (this.isFolder(node)) {
            return this.isExpanded(node) ? 'bi-folder2-open text-warning' : 'bi-folder2 text-warning';
        }
        const url = node.url || node.title || '';
        const m = url.match(/\.(pdf|docx?|xlsx?|csv|xml|zip|rar|7z|p7m|odt|ods|odp|rtf|txt|png|jpe?g|gif|svg)(?:[\/?#]|$)/i);
        const ext = m ? m[1].toLowerCase() : '';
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

    nodeKey(node: TreeNode): string {
        return node.key || node.url || node.label || node.title || '';
    }

    displayTitle(node: TreeNode): string {
        if (!node) { return '(senza titolo)'; }
        const t = (node.label || node.title || '').trim();
        if (t && t !== '-' && t !== '\u2013' && t !== '\u2014') {
            // Skip generic navigation titles
            const lower = t.toLowerCase();
            const generic = ['navigazione', 'menu', 'home', 'vai al contenuto', 'skip to content', 'cerca'];
            if (!generic.includes(lower)) { return t; }
        }
        if (node.meta) {
            const mt = (node.meta.page_title || node.meta.title || '').toString().trim();
            if (mt) { return mt; }
        }
        if (node.url) {
            try {
                const u = new URL(node.url);
                const parts = u.pathname.split('/').filter(Boolean);
                if (parts.length > 0) {
                    let last = decodeURIComponent(parts[parts.length - 1]);
                    last = last.replace(/[-_]+/g, ' ').trim();
                    if (last) { return last.charAt(0).toUpperCase() + last.slice(1); }
                }
            } catch (e) { }
        }
        return '(senza titolo)';
    }

    /* ══════════════════════════════════════════════════
       FILE LIST & SELECTION
       ══════════════════════════════════════════════════ */

    showAllFiles(): void {
        this.files = [...this.allFiles];
        this.showFileList = true;
        this.showMap = false;
        this.previewUrl = '';
        this.safePreviewUrl = null;
        this.previewTitle = `Tutti i documenti (${this.allFiles.length})`;
        this.selectedFiles.clear();
        this.selectAllChecked = false;
    }

    toggleSelectAll(): void {
        this.selectAllChecked = !this.selectAllChecked;
        if (this.selectAllChecked) {
            this.files.forEach(f => this.selectedFiles.add(f.url));
        } else {
            this.selectedFiles.clear();
        }
    }

    toggleFileSelection(file: TreeFile, event?: Event): void {
        if (event) { event.stopPropagation(); }
        if (this.selectedFiles.has(file.url)) {
            this.selectedFiles.delete(file.url);
        } else {
            this.selectedFiles.add(file.url);
        }
        this.selectAllChecked = this.selectedFiles.size === this.files.length;
    }

    isFileSelected(file: TreeFile): boolean {
        return this.selectedFiles.has(file.url);
    }

    getSelectedCount(): number {
        return this.selectedFiles.size;
    }

    getSelectedPDFs(): TreeFile[] {
        return this.files.filter(f => this.selectedFiles.has(f.url) && this.getFileExt(f) === 'pdf');
    }

    /* ══════════════════════════════════════════════════
       PREVIEW
       ══════════════════════════════════════════════════ */

    openPreview(url: string, title?: string): void {
        this.previewUrl = url;
        this.safePreviewUrl = this.sanitizer.bypassSecurityTrustResourceUrl(url);
        this.previewTitle = title || url;
        this.showMap = false;
        this.showFileList = false;
    }

    downloadFile(url: string): void {
        // Hidden iframe download like the original
        const iframe = document.createElement('iframe');
        iframe.style.display = 'none';
        iframe.src = this.transparencyService.getDownloadUrl(url);
        document.body.appendChild(iframe);
        setTimeout(() => iframe.remove(), 60000);
    }

    /* ══════════════════════════════════════════════════
       AI SINGLE DOCUMENT ANALYSIS
       ══════════════════════════════════════════════════ */

    displayModelName(v: string): string {
        const s = (v || '').trim();
        if (!s) { return 'N/A'; }
        // Ollama local models contain ':' (e.g. llama3.2:latest)
        if (s.includes(':')) { return 'Ollama (' + s.split(':')[0] + ')'; }
        // Groq cloud models: llama-3.3-70b-versatile, mixtral-*, gemma-*
        if (s.includes('llama-3') || s.includes('mixtral') || s.includes('gemma')) {
            return 'Groq (' + s + ')';
        }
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

    analyzeDocument(url: string): void {
        this.showAiModal = true;
        this.aiLoading = true;
        this.aiContent = '';
        this.aiModel = '';
        this.transparencyService.analyzeDocument({ url }).pipe(
            catchError(err => {
                const detail = err?.error?.detail || err?.error?.error || err?.error?.message || err?.message || 'errore sconosciuto';
                this.aiContent = '<div class="alert alert-danger"><i class="bi bi-exclamation-triangle me-2"></i><strong>Errore durante l\'analisi:</strong><br>' + detail + '</div>';
                this.aiLoading = false;
                return of(null);
            })
        ).subscribe(res => {
            if (res) {
                const model = this.displayModelName(res?.meta?.model || '');
                const modelLine = model ? '<div class="small text-muted mb-2">Modello: ' + model + '</div>' : '';
                this.aiContent = modelLine + this.renderMarkdown(res.result || res.content || JSON.stringify(res));
                this.aiModel = model;
            }
            this.aiLoading = false;
        });
    }

    closeAiModal(): void { this.showAiModal = false; this.aiContent = ''; }

    /* ══════════════════════════════════════════════════
       RAG MULTI-PDF ANALYSIS
       ══════════════════════════════════════════════════ */

    startRAGAnalysis(): void {
        const pdfs = this.getSelectedPDFs();
        if (pdfs.length === 0) { return; }
        const maxFiles = pdfs.slice(0, 15);
        this.showRagPanel = true;
        this.ragLoading = true;
        this.ragSections = [];
        this.ragInvalid = [];
        this.ragFileCount = maxFiles.length;
        this.ragModel = '';
        this.transparencyService.ragAnalyzePdf({
            files: maxFiles.map(f => ({ link: f.url, text: f.name || f.title || f.url }))
        }).pipe(
            catchError(err => {
                const detail = err?.error?.detail || err?.error?.error || err?.error?.message || err?.message || 'Errore';
                this.ragSections = [{ id: 'error', icon: 'bi-exclamation-triangle', title: 'Errore', content: detail }];
                this.ragLoading = false;
                return of(null);
            })
        ).subscribe(res => {
            if (res) {
                this.ragSections = res.sections || [];
                this.ragInvalid = res.invalid || [];
                this.ragModel = this.displayModelName(res?.meta?.model || '');
            }
            this.ragLoading = false;
        });
    }

    closeRagPanel(): void {
        this.showRagPanel = false;
        this.ragLoading = false;
        this.ragSections = [];
        this.ragInvalid = [];
    }

    openRagChat(): void {
        const pdfs = this.getSelectedPDFs();
        if (pdfs.length === 0) { return; }
        if (pdfs.length > this.RAG_CHAT_MAX_DOCS) {
            this.ragValidationResults = [];
            this.ragValidationAllOk = false;
            this.ragValidationError = `Hai selezionato ${pdfs.length} documenti. Il massimo consentito per la Chat RAG è ${this.RAG_CHAT_MAX_DOCS}. Deseleziona alcuni documenti e riprova.`;
            this.showRagValidationPopup = true;
            return;
        }
        const docs = pdfs.map(f => ({
            url: f.url, title: f.name || f.title || f.url,
            doc_type: this.getFileExtLabel(f), tags: [], date: ''
        }));

        // Step 1: Validate documents can be fully loaded
        this.ragChatValidating = true;
        this.ragValidationError = '';
        this.ragValidationResults = [];
        this.transparencyService.validateRagDocuments({ documents: docs }).pipe(
            catchError(err => {
                const detail = err?.error?.detail || err?.message || 'Errore durante la validazione';
                this.ragValidationError = detail;
                this.ragValidationResults = [];
                this.ragValidationAllOk = false;
                this.showRagValidationPopup = true;
                this.ragChatValidating = false;
                return of(null);
            })
        ).subscribe(res => {
            if (!res) { return; }
            this.ragValidationResults = res.results || [];
            this.ragValidationAllOk = !!res.all_ok;
            this.ragChatValidating = false;

            if (!res.all_ok) {
                // Some documents failed - show popup
                this.ragValidationError = '';
                this.showRagValidationPopup = true;
                return;
            }

            // All OK - proceed to create session
            this.createRagSessionAndOpen(docs);
        });
    }

    private createRagSessionAndOpen(docs: any[]): void {
        this.ragChatValidating = true;
        this.transparencyService.createRagSession({
            pa_id: this.paCode, root_url: this.rootURL, documents: docs
        }).pipe(
            catchError(err => {
                const detail = err?.error?.detail || err?.message || 'Errore nella creazione della sessione';
                this.ragValidationError = detail;
                this.showRagValidationPopup = true;
                this.ragChatValidating = false;
                return of(null);
            })
        ).subscribe(res => {
            this.ragChatValidating = false;
            if (res?.session_id) {
                localStorage.setItem(`RAG_SELECTED_DOCS_${res.session_id}`, JSON.stringify(docs));
                this.router.navigate(['/rag-chat'], {
                    queryParams: { session: res.session_id }
                });
            }
        });
    }

    closeRagValidationPopup(): void {
        this.showRagValidationPopup = false;
        this.ragValidationResults = [];
        this.ragValidationError = '';
    }

    /* ══════════════════════════════════════════════════
       SCHEMA EVALUATION
       ══════════════════════════════════════════════════ */

    evaluateFileSchema(file: TreeFile): void {
        this.showSchemaPanel = true;
        this.schemaLoading = true;
        this.schemaResults = [];
        this.transparencyService.evaluateBatch({
            branch_hint: this.previewTitle,
            files: [{ url: file.url, title: file.name || file.title || '' }]
        }).pipe(
            catchError(err => {
                const detail = err?.error?.detail || err?.error?.error || err?.message || 'Errore durante la valutazione dello schema';
                this.schemaResults = [{ error: detail }];
                this.schemaLoading = false;
                return of(null);
            })
        ).subscribe(res => {
            if (res?.results) { this.schemaResults = res.results; }
            this.schemaLoading = false;
        });
    }

    closeSchemaPanel(): void {
        this.showSchemaPanel = false;
        this.schemaLoading = false;
        this.schemaResults = [];
    }

    extractStructuredData(file: TreeFile, schemaId: string): void {
        this.schemaLoading = true;
        this.extractError = '';
        this.transparencyService.extractStructuredData({
            url: file.url, title: file.name || '', schema_id: schemaId,
            branch_hint: this.previewTitle, pa_id: this.paCode
        }).pipe(
            catchError(err => {
                const detail = err?.error?.detail || err?.error?.error || err?.message || 'Errore durante l\'estrazione';
                const isTimeout = err?.name === 'TimeoutError' || (typeof detail === 'string' && detail.includes('Timeout'));
                this.extractError = isTimeout
                    ? 'Timeout: l\'estrazione ha richiesto troppo tempo. Riprovare più tardi.'
                    : (typeof detail === 'string' ? detail : JSON.stringify(detail));
                this.schemaLoading = false;
                return of(null);
            })
        ).subscribe(res => {
            if (res) {
                this.schemaResults = [{ extracted: res, source: file, eligible: true }];
                this.extractError = '';
            }
            this.schemaLoading = false;
        });
    }

    /* ══════════════════════════════════════════════════
       BILANCIO ANALYSIS
       ══════════════════════════════════════════════════ */

    isBilancioCandidate(file: TreeFile): boolean {
        const text = ((file.name || '') + (file.url || '') + (file.title || '')).toLowerCase();
        return BILANCIO_KEYWORDS.some(kw => text.includes(kw));
    }

    runBilancioAnalysis(file: TreeFile): void {
        this.showBilancioPanel = true;
        this.bilancioLoading = true;
        this.bilancioResult = null;
        this.transparencyService.getBilanciDataset({
            url: file.url, title: file.name || file.title || '', pa_id: this.paCode
        }).pipe(
            catchError(err => {
                const detail = err?.error?.detail || err?.error?.error || err?.error?.message || err?.message || 'Errore durante l\'analisi del bilancio';
                this.bilancioResult = { error: detail };
                this.bilancioLoading = false;
                return of(null);
            })
        ).subscribe(res => {
            if (res) {
                this.bilancioResult = res;
            }
            this.bilancioLoading = false;
        });
    }

    closeBilancioPanel(): void {
        this.showBilancioPanel = false;
        this.bilancioResult = null;
        this.bilancioLoading = false;
    }

    getChartEntries(): any[] {
        if (!this.bilancioResult?.dataset?.charts) { return []; }
        return Object.entries(this.bilancioResult.dataset.charts).map(([key, raw]: [string, any]) => {
            const v: any = { ...raw };
            // Normalize labels: x_labels -> labels
            if (!v.labels && v.x_labels) { v.labels = v.x_labels; }
            // Normalize simple data: values_pct -> data
            if (!v.data && v.values_pct) {
                // For heatmap values_pct is a 2D array, keep as-is
                if (Array.isArray(v.values_pct) && v.values_pct.length > 0 && !Array.isArray(v.values_pct[0])) {
                    v.data = v.values_pct;
                }
            }
            // Normalize series -> datasets (series is a flat array of numbers for single-series charts)
            if (!v.datasets && v.series) {
                if (Array.isArray(v.series) && v.series.length > 0 && typeof v.series[0] === 'number') {
                    v.data = v.series;
                } else if (Array.isArray(v.series)) {
                    v.datasets = v.series;
                }
            }
            // Friendly chart title
            const titles: Record<string, string> = {
                spesa_macro_common_size: 'Composizione della spesa (%)',
                entrate_macro_common_size: 'Composizione delle entrate (%)',
                corrente_vs_capitale_common_size: 'Spesa corrente vs conto capitale (%)',
                personale_quote: 'Incidenza spesa personale (%)',
                rigidita_spesa: 'Rigidità della spesa (%)',
                saldo_corrente: 'Saldo corrente (%)',
                onere_finanziario: 'Onere finanziario (%)',
                kpi_heatmap: 'Indicatori chiave (KPI)'
            };
            return { key, title: titles[key] || key, value: v };
        });
    }

    /* ══════════════════════════════════════════════════
       CRAWL
       ══════════════════════════════════════════════════ */

    confirmCrawl(): void { this.showCrawlConfirm = true; }
    cancelCrawl(): void { this.showCrawlConfirm = false; }

    startCrawl(): void {
        this.showCrawlConfirm = false;
        this.crawling = true;
        this.crawlMessage = 'Crawl in corso\u2026 Operazione può richiedere 1-3 minuti.';
        this.transparencyService.triggerCrawl(this.paCode, { url: this.rootURL }).pipe(
            catchError(err => {
                this.crawlMessage = 'Errore crawl: ' + (err?.error?.detail || err?.error?.error || err?.error?.message || err?.message || 'errore sconosciuto');
                this.crawling = false;
                return of(null);
            })
        ).subscribe(res => {
            if (res) {
                const stats = res.stats || {};
                this.crawlMessage = `Crawl completato! ${stats.visited_pages || 0} pagine visitate, ${stats.indexed_nodes || 0} nodi indicizzati.`;
                this.treeUpdated = true;
                this.loadStructure(true);
                this.loadAllFiles();
            }
            this.crawling = false;
        });
    }

    /* ══════════════════════════════════════════════════
       EXPORT
       ══════════════════════════════════════════════════ */

    showExportDropdown = false;

    toggleExportDropdown(): void { this.showExportDropdown = !this.showExportDropdown; }

    exportCSV(): void {
        this.showExportDropdown = false;
        window.open(this.transparencyService.getExportUrl(this.paCode, 'csv'), '_blank');
    }

    exportZIP(): void {
        this.showExportDropdown = false;
        window.open(this.transparencyService.getExportUrl(this.paCode, 'zip'), '_blank');
    }

    /* ══════════════════════════════════════════════════
       NAVIGATION
       ══════════════════════════════════════════════════ */

    goToTransparenza(): void {
        if (this.paCode) { this.router.navigate(['/trasparenza']); }
    }

    toggleHowItWorks(): void { this.showHowItWorks = !this.showHowItWorks; }

    /* ══════════════════════════════════════════════════
       METADATA HELPERS
       ══════════════════════════════════════════════════ */

    getMetaTitle(node: TreeNode): string {
        if (!node?.meta) { return ''; }
        return node.meta.page_title || node.meta.title || this.displayTitle(node);
    }

    getMetaDescription(node: TreeNode): string {
        return node?.meta?.anchor_text || '';
    }

    getMetaAuthor(node: TreeNode): string {
        return node?.meta?.author || '';
    }

    getMetaDate(node: TreeNode): string {
        if (!node?.meta) { return ''; }
        return node.meta.last_modified || node.meta.http_last_modified || node.meta.creation_date || '';
    }

    getMetaContentType(node: TreeNode): string {
        if (!node?.meta) { return ''; }
        return node.meta.http_content_type || node.meta.content_type || '';
    }

    getMetaSize(node: TreeNode): string {
        if (!node?.meta) { return ''; }
        const n = Number(node.meta.http_content_length || node.meta.content_length || 0);
        if (!n || n <= 0) { return ''; }
        const units = ['B', 'KB', 'MB', 'GB'];
        let i = 0; let x = n;
        while (x >= 1024 && i < units.length - 1) { x /= 1024; i++; }
        return i === 0 ? `${Math.round(x)} ${units[i]}` : `${x.toFixed(1)} ${units[i]}`;
    }

    /* ══════════════════════════════════════════════════
       PA INFO HELPERS
       ══════════════════════════════════════════════════ */

    getPAAddress(): string {
        if (!this.selectedPA) { return 'N/A'; }
        const parts: string[] = [];
        if (this.selectedPA.address) { parts.push(this.selectedPA.address); }
        const city = [this.selectedPA.cap, this.selectedPA.city, this.selectedPA.province].filter(Boolean).join(' ');
        if (city) { parts.push(city); }
        if (this.selectedPA.region) { parts.push(this.selectedPA.region); }
        return parts.join(' \u2014 ') || 'N/A';
    }

    getPAWebsite(): string {
        if (!this.selectedPA?.website) { return ''; }
        const w = this.selectedPA.website;
        return w.startsWith('http') ? w : `https://${w}`;
    }

    /* ══════════════════════════════════════════════════
       FILE HELPERS
       ══════════════════════════════════════════════════ */

    getFileIcon(file: TreeFile): string {
        const ext = this.getFileExt(file);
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

    getFileExt(file: TreeFile): string {
        const url = file.name || file.url || '';
        const m = url.match(/\.(pdf|docx?|xlsx?|csv|xml|zip|rar|7z|p7m|odt|ods|odp|rtf|txt|png|jpe?g|gif|svg)(?:[\/?#]|$)/i);
        return m ? m[1].toLowerCase() : '';
    }

    getFileExtLabel(file: TreeFile): string {
        return this.getFileExt(file).toUpperCase() || 'FILE';
    }

    getFileTypeBadgeClass(file: TreeFile): string {
        const ext = this.getFileExt(file);
        switch (ext) {
            case 'pdf': return 'bg-danger';
            case 'xls': case 'xlsx': case 'csv': return 'bg-success';
            case 'doc': case 'docx': return 'bg-info';
            default: return 'bg-secondary';
        }
    }

    isSchemaCandidate(file: TreeFile): boolean {
        const ext = this.getFileExt(file);
        return SCHEMA_CANDIDATE_EXTS.includes(ext);
    }

    /* ══════════════════════════════════════════════════
       EXPORT FILE LIST (LOCAL CSV)
       ══════════════════════════════════════════════════ */

    exportFileListCSV(): void {
        if (!this.allFiles.length) { return; }
        const csv = 'Nome,URL,Tipo\n' + this.allFiles.map(f =>
            `"${f.name || ''}","${f.url || ''}","${f.type || ''}"`
        ).join('\n');
        const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = `${this.paCode}_files.csv`;
        a.click();
    }

    /* ══════════════════════════════════════════════════
       MARKDOWN RENDERER (matching original)
       ══════════════════════════════════════════════════ */

    renderMarkdown(text: string): string {
        if (!text) { return ''; }
        return text
            .replace(/^### (.+)$/gm, '<h5 class="text-secondary">$1</h5>')
            .replace(/^## (.+)$/gm, '<h4 class="text-primary border-bottom pb-1">$1</h4>')
            .replace(/^# (.+)$/gm, '<h3>$1</h3>')
            .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.+?)\*/g, '<em>$1</em>')
            .replace(/^- (.+)$/gm, '<li>$1</li>')
            .replace(/\n/g, '<br>');
    }
}
