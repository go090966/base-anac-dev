import { Component, OnInit, OnDestroy, ViewChild, ElementRef, NgZone } from '@angular/core';
import { ActivatedRoute, Router, NavigationEnd } from '@angular/router';
import { filter } from 'rxjs/operators';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { Subject, forkJoin, of } from 'rxjs';
import { takeUntil, catchError, switchMap } from 'rxjs/operators';
import { TransparencyService, TreeNode, TreeFile, RagSession } from '../../services/transparency.service';

interface ChatMessage {
    role: 'user' | 'assistant' | 'system';
    content: string;
    htmlContent?: SafeHtml;
    timestamp: Date;
    streaming?: boolean;
}

@Component({
    selector: 'dm-rag-chat',
    templateUrl: './rag-chat.component.html',
    styleUrls: ['./rag-chat.component.scss']
})
export class RagChatComponent implements OnInit, OnDestroy {

    /* ── PA context ──────────────────────────────── */
    paCode = '';
    paName = '';
    rootURL = '';

    /* ── Tree navigation ─────────────────────────── */
    treeNodes: TreeNode[] = [];
    allFiles: TreeFile[] = [];
    loadingTree = true;
    treeError = '';
    expandedNodes = new Set<string>();
    activeTreeNode: TreeNode | null = null;
    fileSearchQuery = '';

    /* ── File selection ──────────────────────────── */
    selectedFiles = new Map<string, TreeFile>();
    readonly RAG_MAX_DOCS = 3;

    /* ── Session ─────────────────────────────────── */
    sessionId = '';
    sessionCreated = false;
    creatingSession = false;
    validating = false;
    validationError = '';
    sources: any[] = [];

    /* ── Chat ────────────────────────────────────── */
    messages: ChatMessage[] = [];
    userInput = '';
    sending = false;

    /** Mostra le domande suggerite quando la sessione è attiva ma non c'è ancora conversazione */
    get showPresetQuestions(): boolean {
        return this.sessionCreated && !this.messages.some(m => m.role === 'user');
    }

    /** Domande preimpostate che danno risposte soddisfacenti con il RAG */
    readonly PRESET_QUESTIONS = [
        'Quali sono le voci principali di spesa e entrata e i relativi importi o percentuali?',
        'Quali programmi, obiettivi o missioni sono indicati nel documento?',
        'Quali scadenze, date critiche o impegni sono menzionati?',
        'Quali criticità, rischi o note di attenzione sono presenti nei documenti?',
    ];

    /* ── Internals ───────────────────────────────── */
    private abortController: AbortController | null = null;
    private destroy$ = new Subject<void>();

    @ViewChild('chatBody') chatBody!: ElementRef;
    @ViewChild('messageInput') messageInput!: ElementRef;

    constructor(
        private transparencyService: TransparencyService,
        private router: Router,
        private route: ActivatedRoute,
        private ngZone: NgZone,
        private sanitizer: DomSanitizer
    ) {}

    ngOnInit(): void {
        const ctx = JSON.parse(sessionStorage.getItem('pa_context') || '{}');
        this.paCode = ctx.code || '';
        this.paName = ctx.name || '';
        this.rootURL = ctx.rootURL || '';

        if (!this.paCode) {
            this.router.navigate(['/transparency']);
            return;
        }

        // Pre-created session (from transparency-search)
        this.route.queryParams.pipe(takeUntil(this.destroy$)).subscribe(params => {
            const s = params['session'];
            if (s && !this.sessionCreated) {
                this.sessionId = s;
                this.sessionCreated = true;
                this.loadSources();
                this.messages.push({
                    role: 'system',
                    content: `Sessione RAG pronta per ${this.paName || this.paCode}. Puoi fare domande sui documenti caricati.`,
                    timestamp: new Date()
                });
            }
        });

        // Ricarica tree quando si torna a rag-chat con una PA diversa (es. dopo "Cambia amministrazione")
        this.router.events.pipe(
            filter((e): e is NavigationEnd => e instanceof NavigationEnd),
            filter(e => e.urlAfterRedirects?.includes('rag-chat')),
            takeUntil(this.destroy$)
        ).subscribe(() => {
            const ctx = JSON.parse(sessionStorage.getItem('pa_context') || '{}');
            const newCode = ctx.code || '';
            const newName = ctx.name || '';
            const newRoot = ctx.rootURL || '';
            if (newCode && (newCode !== this.paCode || newRoot !== this.rootURL)) {
                this.paCode = newCode;
                this.paName = newName;
                this.rootURL = newRoot;
                this.loadTree();
            }
        });

        this.loadTree();
    }

    ngOnDestroy(): void {
        this.abortStream();
        this.destroy$.next();
        this.destroy$.complete();
    }

    /* ════════════════════════════════════════════════
       TREE NAVIGATION (identico a Trasparenza PA)
       ════════════════════════════════════════════════ */

    /** Carica tree e file con lo stesso flusso di Trasparenza PA:
     *  1) Risolvi rootURL via getTransparencyUrl
     *  2) getStructure(paCode, rootURL, false)
     *  3) getFiles(paCode, rootURL, undefined, 20000)
     */
    private loadTree(): void {
        if (!this.paCode) { return; }
        this.loadingTree = true;
        this.treeError = '';
        this.transparencyService.getTransparencyUrl(this.paCode).pipe(
            catchError(() => of({ url: '', transparency_url: '' })),
            switchMap(res => {
                this.rootURL = res?.url || res?.transparency_url || this.rootURL || '';
                if (this.rootURL) {
                    const ctx = JSON.parse(sessionStorage.getItem('pa_context') || '{}');
                    ctx.rootURL = this.rootURL;
                    sessionStorage.setItem('pa_context', JSON.stringify(ctx));
                }
                return forkJoin([
                    this.transparencyService.getStructure(this.paCode, this.rootURL, false).pipe(
                        catchError(() => {
                            this.treeError = 'Struttura non disponibile. Avviare un crawl.';
                            return of([]);
                        })
                    ),
                    this.transparencyService.getFiles(this.paCode, this.rootURL, undefined, 20000).pipe(catchError(() => of([])))
                ]);
            }),
            takeUntil(this.destroy$)
        ).subscribe(([tree, files]) => {
            this.treeNodes = tree || [];
            this.allFiles = files || [];
            this.treeNodes.forEach(n => this.expandedNodes.add(this.nodeKey(n)));
            this.loadingTree = false;
        });
    }

    nodeKey(node: TreeNode): string {
        return node.key || node.url || node.label || node.title || '';
    }

    hasChildren(node: TreeNode): boolean {
        return !!(node.children && node.children.length > 0);
    }

    /** Nodo selezionato: cartella attiva o file PDF selezionato per RAG */
    isSelected(node: TreeNode): boolean {
        return this.activeTreeNode === node || this.isNodeFileSelected(node);
    }

    displayTitle(node: TreeNode): string {
        if (!node) { return '(senza titolo)'; }
        const t = (node.label || node.title || '').trim();
        if (t && t !== '-' && t !== '\u2013' && t !== '\u2014') {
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

    toggleNode(node: TreeNode, event?: Event): void {
        if (event) { event.stopPropagation(); }
        this.toggleExpand(node);
    }

    toggleExpand(node: TreeNode): void {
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

    /** Check if a node is a folder (has children or type 'page') */
    isFolder(node: TreeNode): boolean {
        return !!(node.children && node.children.length > 0) || node.type === 'page';
    }

    /** Check if a node is a leaf file (not a folder, has a URL with a file extension) */
    isLeafFile(node: TreeNode): boolean {
        if (this.isFolder(node)) { return false; }
        return /\.(pdf|docx?|xlsx?|csv|xml|zip|rar|7z|p7m|odt|ods|rtf|txt|png|jpe?g)(?:[\/?#]|$)/i.test(node.url || '');
    }

    /** Check if a leaf-file node is a selectable PDF */
    isNodePdf(node: TreeNode): boolean {
        return /\.pdf/i.test(node.url || '');
    }

    /** Check if a tree node's file is currently selected */
    isNodeFileSelected(node: TreeNode): boolean {
        return !!(node.url && this.selectedFiles.has(node.url));
    }

    /** Returns the icon class for a tree node (matching Trasparenza PA) */
    getNodeIcon(node: TreeNode): string {
        if (this.isFolder(node)) {
            return this.isExpanded(node) ? 'bi-folder2-open text-warning' : 'bi-folder2 text-warning';
        }
        const url = node.url || node.title || '';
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

    /** Toggle file selection directly from a tree node (for PDF leaf nodes) */
    toggleNodeFileSelect(node: TreeNode, event?: Event): void {
        if (event) { event.stopPropagation(); }
        if (this.sessionCreated || !node.url) { return; }
        if (!this.isNodePdf(node)) { return; }

        if (this.selectedFiles.has(node.url)) {
            this.selectedFiles.delete(node.url);
        } else {
            if (this.selectedFiles.size >= this.RAG_MAX_DOCS) { return; }
            // Create TreeFile from TreeNode
            this.selectedFiles.set(node.url, {
                url: node.url,
                name: node.label || node.title || node.url,
                title: node.title || node.label,
                type: node.type,
                meta: node.meta,
                path_text: (node as any).path_text,
                path_labeled: (node as any).path_labeled
            });
        }
    }

    selectTreeNode(node: TreeNode): void {
        // Leaf file node: toggle PDF selection, ignore non-PDFs
        if (this.isLeafFile(node)) {
            if (this.isNodePdf(node)) {
                this.toggleNodeFileSelect(node);
            }
            return;
        }

        // Folder / page node: set as active filter + auto-expand
        this.activeTreeNode = this.activeTreeNode === node ? null : node;
        if (this.activeTreeNode) {
            this.expandedNodes.add(this.nodeKey(node));
        }
        this.fileSearchQuery = '';
    }

    clearTreeFilter(): void {
        this.activeTreeNode = null;
        this.fileSearchQuery = '';
    }

    /** Recursively collect files from a tree node and all descendants.
     *  Files are children with type='file', OR entries in node.files[]. */
    private collectNodeFiles(node: TreeNode): TreeFile[] {
        const result: TreeFile[] = [];
        // This node itself is a file (type='file' with a URL)
        if (node.type === 'file' && node.url) {
            result.push({
                url: node.url,
                name: node.label || node.title || node.url,
                title: node.title || node.label,
                type: node.type,
                meta: node.meta,
                path_text: (node as any).path_text || (node.meta && (node.meta as any).path_text) || '',
                path_labeled: (node as any).path_labeled || (node.meta && (node.meta as any).path_labeled) || ''
            });
        }
        // Also check node.files array (some API variants)
        if (node.files && node.files.length) {
            result.push(...node.files);
        }
        // Recurse into children
        if (node.children) {
            for (const child of node.children) {
                result.push(...this.collectNodeFiles(child));
            }
        }
        return result;
    }

    /** Count document files for a tree node (for badge) */
    getNodeFileCount(node: TreeNode): number {
        // Use node.files recursively
        const nodeFiles = this.collectNodeFiles(node);
        if (nodeFiles.length > 0) {
            const docExts = /\.(pdf|doc|docx|xls|xlsx|csv|odt|ods|rtf|p7m)/i;
            return nodeFiles.filter(f => docExts.test(f.url || f.name || '')).length;
        }
        // Fallback: heuristic matching from allFiles
        const nodeUrl = (node.url || '').replace(/\/$/, '');
        const nodeLabel = (node.label || node.title || '').toLowerCase();
        const docExts = /\.(pdf|doc|docx|xls|xlsx|csv|odt|ods|rtf|p7m)/i;
        return this.allFiles.filter(f => {
            if (!docExts.test(f.url || f.name || '')) { return false; }
            if (nodeUrl && (f.url || '').includes(nodeUrl)) { return true; }
            const path = ((f.path_labeled || '') + ' ' + (f.path_text || '') + ' ' + (f.url || '')).toLowerCase();
            return nodeLabel.length > 3 && path.includes(nodeLabel);
        }).length;
    }

    /* ════════════════════════════════════════════════
       FILE LIST
       ════════════════════════════════════════════════ */

    /** All document files (PDFs, Office, etc.) — deduplicated by URL */
    get documentFiles(): TreeFile[] {
        const docExts = /\.(pdf|doc|docx|xls|xlsx|csv|odt|ods|rtf|p7m)/i;
        const seen = new Set<string>();
        return this.allFiles.filter(f => {
            if (!docExts.test(f.url || f.name || '')) { return false; }
            const key = (f.url || '').split('?')[0].split('#')[0];  // normalize URL
            if (seen.has(key)) { return false; }
            seen.add(key);
            return true;
        });
    }

    /** Filtered file list based on tree selection and search query */
    get filteredFiles(): TreeFile[] {
        let files: TreeFile[];

        if (this.activeTreeNode) {
            const docExts = /\.(pdf|doc|docx|xls|xlsx|csv|odt|ods|rtf|p7m)/i;
            // 1) Try node.files recursively
            const nodeFiles = this.collectNodeFiles(this.activeTreeNode);
            const nodeDocFiles = nodeFiles.filter(f => docExts.test(f.url || f.name || ''));

            if (nodeDocFiles.length > 0) {
                const seen = new Set<string>();
                files = [];
                for (const f of nodeDocFiles) {
                    const key = (f.url || '').split('?')[0].split('#')[0];
                    if (!seen.has(key)) { seen.add(key); files.push(f); }
                }
            } else {
                // 2) Heuristic: match by URL path and label
                const nodeUrl = (this.activeTreeNode.url || '').replace(/\/$/, '');
                const nodeLabel = (this.activeTreeNode.label || this.activeTreeNode.title || '').toLowerCase();
                // Build list of URL path segments from the node URL
                const nodeUrlParts = nodeUrl ? nodeUrl.replace(/^https?:\/\/[^\/]+/, '').split('/').filter(s => s.length > 2) : [];

                files = this.documentFiles.filter(f => {
                    const fileUrl = (f.url || '').toLowerCase();
                    const filePath = ((f.path_labeled || '') + ' ' + (f.path_text || '') + ' ' + fileUrl).toLowerCase();

                    // Exact URL containment
                    if (nodeUrl && fileUrl.includes(nodeUrl.toLowerCase())) { return true; }

                    // URL path segment matching (at least one meaningful segment matches)
                    if (nodeUrlParts.length > 0) {
                        const matchingParts = nodeUrlParts.filter(part => fileUrl.includes(part.toLowerCase()));
                        if (matchingParts.length >= Math.max(1, Math.ceil(nodeUrlParts.length * 0.5))) { return true; }
                    }

                    // Label matching in file path/name
                    if (nodeLabel.length > 3 && filePath.includes(nodeLabel)) { return true; }

                    return false;
                });
                // NO fallback to ALL documents — if no match, show empty
            }
        } else {
            // No active node: show ALL document files
            files = this.documentFiles;
        }

        // Text search
        if (this.fileSearchQuery.trim()) {
            const q = this.fileSearchQuery.trim().toLowerCase();
            files = files.filter(f => {
                const text = ((f.name || '') + ' ' + (f.title || '') + ' ' + (f.url || '') + ' ' + (f.path_labeled || '')).toLowerCase();
                return text.includes(q);
            });
        }

        return files;
    }

    isPdf(file: TreeFile): boolean {
        return /\.pdf/i.test(file.url || file.name || '');
    }

    isFileSelected(file: TreeFile): boolean {
        return this.selectedFiles.has(file.url);
    }

    toggleFileSelect(file: TreeFile): void {
        if (this.sessionCreated) { return; }
        if (this.selectedFiles.has(file.url)) {
            this.selectedFiles.delete(file.url);
        } else {
            if (!this.isPdf(file)) { return; }
            if (this.selectedFiles.size >= this.RAG_MAX_DOCS) { return; }
            this.selectedFiles.set(file.url, file);
        }
    }

    get selectedFileList(): TreeFile[] {
        return Array.from(this.selectedFiles.values());
    }

    removeSelectedFile(file: TreeFile): void {
        this.selectedFiles.delete(file.url);
    }

    get canStartRag(): boolean {
        return this.selectedFiles.size > 0 && !this.sessionCreated && !this.creatingSession && !this.validating;
    }

    /* ════════════════════════════════════════════════
       FILE ICON HELPER
       ════════════════════════════════════════════════ */

    getFileIcon(file: TreeFile): string {
        const url = file.name || file.url || '';
        const m = url.match(/\.(pdf|docx?|xlsx?|csv|xml|zip|rar|7z|p7m|odt|ods|rtf|txt)(?:[\/?#]|$)/i);
        const ext = m ? m[1].toLowerCase() : '';
        switch (ext) {
            case 'pdf': return 'bi-file-earmark-pdf text-danger';
            case 'doc': case 'docx': return 'bi-file-earmark-word text-primary';
            case 'xls': case 'xlsx': case 'csv': return 'bi-file-earmark-excel text-success';
            case 'xml': return 'bi-file-earmark-code text-info';
            case 'p7m': return 'bi-file-earmark-lock text-secondary';
            case 'odt': case 'ods': return 'bi-file-earmark-richtext text-primary';
            case 'rtf': case 'txt': return 'bi-file-earmark-text text-secondary';
            default: return 'bi-file-earmark text-muted';
        }
    }

    /* ════════════════════════════════════════════════
       RAG SESSION CREATION
       ════════════════════════════════════════════════ */

    startRagSession(): void {
        if (!this.canStartRag) { return; }

        const docs = this.selectedFileList.map(f => ({
            url: f.url,
            title: f.name || f.title || f.url,
            doc_type: 'PDF',
            tags: [],
            date: ''
        }));

        this.validating = true;
        this.validationError = '';

        // Step 1: Validate documents
        this.transparencyService.validateRagDocuments({ documents: docs }).pipe(
            catchError(err => {
                const isTimeout = err?.name === 'TimeoutError' || err?.message?.includes('Timeout');
                this.validationError = isTimeout
                    ? 'Timeout: la validazione dei documenti ha richiesto troppo tempo. Riprova.'
                    : (err?.error?.detail || err?.message || 'Errore durante la validazione dei documenti');
                this.validating = false;
                return of(null);
            }),
            takeUntil(this.destroy$)
        ).subscribe(res => {
            if (!res) { return; }
            if (!res.all_ok) {
                const invalid = (res.results || []).filter((r: any) => !r.ok).map((r: any) => r.title || r.url).join(', ');
                this.validationError = `Documenti non validi: ${invalid || 'verifica la selezione'}`;
                this.validating = false;
                return;
            }
            // Step 2: Create session
            this.createSessionFromDocs(docs);
        });
    }

    private createSessionFromDocs(docs: any[]): void {
        this.creatingSession = true;
        this.transparencyService.createRagSession({
            pa_id: this.paCode, root_url: this.rootURL, documents: docs
        }).pipe(
            catchError(err => {
                const isTimeout = err?.name === 'TimeoutError' || err?.message?.includes('Timeout');
                this.validationError = isTimeout
                    ? 'Timeout: la creazione della sessione ha richiesto troppo tempo. Riprova con meno documenti.'
                    : (err?.error?.detail || err?.message || 'Errore nella creazione della sessione');
                this.creatingSession = false;
                this.validating = false;
                return of(null);
            }),
            takeUntil(this.destroy$)
        ).subscribe(res => {
            this.creatingSession = false;
            this.validating = false;
            if (res?.session_id) {
                this.sessionId = res.session_id;
                this.sessionCreated = true;
                this.loadSources();
                this.messages.push({
                    role: 'system',
                    content: `Sessione RAG creata con ${docs.length} documento/i per ${this.paName || this.paCode}. Puoi fare domande sui documenti caricati.`,
                    timestamp: new Date()
                });
            }
        });
    }

    private loadSources(): void {
        this.transparencyService.getRagSources(this.sessionId).pipe(
            catchError(() => of({ sources: [] }))
        ).subscribe(res => {
            this.sources = this.deduplicateSources(res?.sources || []);
        });
    }

    /** Deduplicate sources by URL */
    private deduplicateSources(sources: any[]): any[] {
        const seen = new Set<string>();
        return (sources || []).filter(s => {
            const key = (s.doc_url || s.url || s.name || JSON.stringify(s)).toLowerCase().trim();
            if (seen.has(key)) { return false; }
            seen.add(key);
            return true;
        });
    }

    /* ════════════════════════════════════════════════
       CHAT — Send message (POST + ReadableStream SSE)
       ════════════════════════════════════════════════ */

    /** Invia una domanda preimpostata (usata dai pulsanti suggeriti) */
    sendSuggestion(question: string): void {
        if (!question?.trim() || this.sending || !this.sessionId) { return; }
        this.userInput = '';
        this.sendMessageWithText(question.trim());
    }

    sendMessage(): void {
        const text = this.userInput.trim();
        if (!text || this.sending || !this.sessionId) { return; }
        this.userInput = '';
        this.sendMessageWithText(text);
    }

    private sendMessageWithText(text: string): void {
        this.messages.push({ role: 'user', content: text, timestamp: new Date() });
        this.sending = true;

        const assistantMsg: ChatMessage = { role: 'assistant', content: '', timestamp: new Date(), streaming: true };
        this.messages.push(assistantMsg);
        this.scrollToBottom();

        this.abortStream();
        const url = this.transparencyService.getRagChatStreamUrl(this.sessionId);
        this.abortController = new AbortController();
        this.streamChat(url, text, assistantMsg);
    }

    private async streamChat(url: string, message: string, assistantMsg: ChatMessage): Promise<void> {
        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message }),
                signal: this.abortController?.signal
            });
            if (!response.ok) { throw new Error(`HTTP ${response.status}: ${response.statusText}`); }
            const reader = response.body?.getReader();
            if (!reader) { throw new Error('ReadableStream not supported'); }

            const decoder = new TextDecoder();
            let buffer = '';
            let currentEvent = '';

            while (true) {
                const { value, done } = await reader.read();
                if (done) { break; }
                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n');
                buffer = lines.pop() || '';
                for (const line of lines) {
                    const trimmed = line.trim();
                    if (trimmed.startsWith('event:')) {
                        currentEvent = trimmed.substring(6).trim();
                    } else if (trimmed.startsWith('data:')) {
                        this.handleSSEData(currentEvent, trimmed.substring(5).trim(), assistantMsg);
                    }
                    if (trimmed === '') { currentEvent = ''; }
                }
            }

            this.ngZone.run(() => {
                assistantMsg.streaming = false;
                if (!assistantMsg.content) { assistantMsg.content = 'Nessuna risposta dal servizio RAG.'; }
                this.renderMarkdown(assistantMsg);
                this.sending = false;
                this.scrollToBottom();
            });
        } catch (err: any) {
            if (err.name === 'AbortError') { return; }
            console.error('RAG chat stream error:', err);
            this.ngZone.run(() => {
                assistantMsg.streaming = false;
                if (!assistantMsg.content) { assistantMsg.content = 'Errore nella comunicazione con il servizio RAG.'; }
                this.renderMarkdown(assistantMsg);
                this.sending = false;
                this.scrollToBottom();
            });
        }
    }

    private handleSSEData(eventType: string, dataStr: string, assistantMsg: ChatMessage): void {
        try {
            const json = JSON.parse(dataStr);
            if (eventType === 'token' && json.t != null) {
                this.ngZone.run(() => { assistantMsg.content += json.t; this.renderMarkdown(assistantMsg); this.scrollToBottom(); });
            } else if (eventType === 'done') {
                this.ngZone.run(() => { assistantMsg.streaming = false; this.renderMarkdown(assistantMsg); this.sending = false; this.scrollToBottom(); });
            } else if (eventType === 'sources' && Array.isArray(json)) {
                this.ngZone.run(() => { this.sources = this.deduplicateSources(json); });
            } else if (eventType === 'meta') {
                // Meta event — ignored
            } else if (eventType === 'error') {
                this.ngZone.run(() => {
                    assistantMsg.streaming = false;
                    assistantMsg.content += '\n\n⚠️ Errore: ' + (json.error || 'errore sconosciuto');
                    this.sending = false;
                });
            } else if (!eventType) {
                if (json.t != null) {
                    this.ngZone.run(() => { assistantMsg.content += json.t; this.renderMarkdown(assistantMsg); this.scrollToBottom(); });
                } else if (json.token != null) {
                    this.ngZone.run(() => { assistantMsg.content += json.token; this.renderMarkdown(assistantMsg); this.scrollToBottom(); });
                }
            }
        } catch {
            // Only handle [DONE] signal; ignore unparseable data to avoid corrupting content
            if (dataStr === '[DONE]') {
                this.ngZone.run(() => {
                    assistantMsg.streaming = false;
                    this.renderMarkdown(assistantMsg);
                    this.sending = false;
                });
            }
        }
    }

    onKeyDown(event: KeyboardEvent): void {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            this.sendMessage();
        }
    }

    private abortStream(): void {
        if (this.abortController) {
            this.abortController.abort();
            this.abortController = null;
        }
    }

    private scrollToBottom(): void {
        setTimeout(() => {
            if (this.chatBody?.nativeElement) {
                this.chatBody.nativeElement.scrollTop = this.chatBody.nativeElement.scrollHeight;
            }
        }, 50);
    }

    /* ── Markdown → HTML ─────────────────────────── */

    private simpleMarkdownToHtml(md: string): string {
        if (!md) { return ''; }
        let html = md;

        // Escape HTML entities (but preserve existing tags we generate)
        html = html.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

        // Code blocks (```...```)
        html = html.replace(/```([\s\S]*?)```/g, '<pre class="md-code-block"><code>$1</code></pre>');
        // Inline code (`...`)
        html = html.replace(/`([^`]+)`/g, '<code class="md-inline-code">$1</code>');

        // Headings ## → h4, ### → h5
        html = html.replace(/^### (.+)$/gm, '<h5 class="md-heading">$1</h5>');
        html = html.replace(/^## (.+)$/gm, '<h4 class="md-heading">$1</h4>');
        html = html.replace(/^# (.+)$/gm, '<h4 class="md-heading">$1</h4>');

        // Bold **text** and __text__
        html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
        html = html.replace(/__(.+?)__/g, '<strong>$1</strong>');
        // Italic *text* and _text_
        html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');
        html = html.replace(/_(.+?)_/g, '<em>$1</em>');

        // Citations [n] → superscript
        html = html.replace(/\[(\d+)\]/g, '<sup class="md-citation">[$1]</sup>');

        // Unordered list items (- item or * item)
        html = html.replace(/^[\-\*] (.+)$/gm, '<li>$1</li>');
        // Wrap consecutive <li> in <ul>
        html = html.replace(/((?:<li>.*<\/li>\n?)+)/g, '<ul class="md-list">$1</ul>');

        // Ordered list items (1. item)
        html = html.replace(/^\d+\. (.+)$/gm, '<li>$1</li>');
        // Wrap consecutive <li> not inside <ul> in <ol>
        html = html.replace(/(<ul class="md-list">)/g, '%%UL_START%%');
        html = html.replace(/(<\/ul>)/g, '%%UL_END%%');
        html = html.replace(/((?:<li>.*<\/li>\n?)+)/g, '<ol class="md-list">$1</ol>');
        html = html.replace(/%%UL_START%%/g, '<ul class="md-list">');
        html = html.replace(/%%UL_END%%/g, '</ul>');

        // Horizontal rule
        html = html.replace(/^---$/gm, '<hr>');

        // Newlines → <br> (but not inside <pre>, <ul>, <ol>)
        html = html.replace(/\n/g, '<br>');
        // Clean up excessive <br> after block elements
        html = html.replace(/(<\/(h[45]|ul|ol|pre|li|hr)>)<br>/g, '$1');
        html = html.replace(/<br>(<(h[45]|ul|ol|pre|hr))/g, '$1');

        return html;
    }

    private renderMarkdown(msg: ChatMessage): void {
        if (msg.content) {
            msg.htmlContent = this.sanitizer.bypassSecurityTrustHtml(
                this.simpleMarkdownToHtml(msg.content)
            );
        }
    }

    /* ── Navigation ──────────────────────────────── */

    goBack(): void {
        this.router.navigate(['/transparency']);
    }

    /** Cambia amministrazione: torna a Trasparenza PA per selezionarne un'altra */
    changeAdministration(): void {
        this.router.navigate(['/transparency']);
    }

    /* ── Azioni tree (come Trasparenza PA) ───────────────── */

    downloadFile(url: string): void {
        const iframe = document.createElement('iframe');
        iframe.style.display = 'none';
        iframe.src = this.transparencyService.getDownloadUrl(url);
        document.body.appendChild(iframe);
        setTimeout(() => iframe.remove(), 60000);
    }

    showAiModal = false;
    aiLoading = false;
    aiContent = '';
    aiModel = '';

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
            }),
            takeUntil(this.destroy$)
        ).subscribe(res => {
            if (res) {
                const model = this.displayModelName(res?.meta?.model || '');
                const modelLine = model ? '<div class="small text-muted mb-2">Modello: ' + model + '</div>' : '';
                this.aiContent = modelLine + this.simpleMarkdownToHtml(res.result || res.content || JSON.stringify(res));
                this.aiModel = model;
            }
            this.aiLoading = false;
        });
    }

    closeAiModal(): void { this.showAiModal = false; this.aiContent = ''; }

    displayModelName(v: string): string {
        const s = (v || '').trim();
        if (!s) { return 'N/A'; }
        if (s.includes(':')) { return 'Ollama (' + s.split(':')[0] + ')'; }
        if (s.includes('llama-3') || s.includes('mixtral') || s.includes('gemma')) { return 'Groq (' + s + ')'; }
        if (s.includes('gpt-')) { return 'OpenAI'; }
        return s;
    }
}
