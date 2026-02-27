/**
 * trasparenza.js — Struttura Amministrazione Trasparente
 *
 * Pagina attivata SOLO dopo che la home ha crawlato una PA.
 * Legge pa_context da sessionStorage (code, name, rootURL)
 * e carica dati REALI dalle API:
 *   - /api/pa/{id}/structure  → albero crawlato
 *   - /api/pa/{id}/files      → documenti per sezione
 *   - /api/publishing/schemas → schemi ANAC disponibili
 *   - /api/publishing/evaluate-batch → valutazione schema su file
 *   - /api/publishing/extract → estrazione dati strutturati
 *
 * Nessun dato mock — tutto proviene da Elasticsearch o dai servizi.
 */
document.addEventListener('DOMContentLoaded', function() {

    // ── Bilancio analysis state ──
    var bilancioInFlight = false;

    // ── DOM refs ──
    var atTreeContainer = document.getElementById('at-tree-container');
    var detailTitle     = document.getElementById('detail-title');
    var detailArticle   = document.getElementById('detail-article');
    var detailBadges    = document.getElementById('detail-badges');
    var detailBody      = document.getElementById('detail-body');
    var variantTabs     = document.getElementById('variant-tabs');
    var paSearchInput   = document.getElementById('pa-search');
    var searchResults   = document.getElementById('search-results');
    var paBadge         = document.getElementById('pa-badge');
    var paBadgeName     = document.getElementById('pa-badge-name');
    var paBadgeClear    = document.getElementById('pa-badge-clear');

    // ── State ──
    var currentPaCode   = null;
    var currentPaName   = null;
    var currentRootURL  = null;
    var crawledTree     = null;
    var allFiles        = [];
    var anacSchemas     = [];
    var selectedSection = null;

    // ── AT Sections: d.lgs. 33/2013 ──
    var AT_SECTIONS = [
        { id: 'disposizioni-generali', label: 'Disposizioni generali',              articolo: 'Art. 12',    schemaKey: null },
        { id: 'organizzazione',        label: 'Organizzazione',                     articolo: 'Art. 13',    schemaKey: 'art13' },
        { id: 'consulenti',            label: 'Consulenti e collaboratori',          articolo: 'Art. 15',    schemaKey: null },
        { id: 'personale',             label: 'Personale',                           articolo: 'Art. 16-17', schemaKey: null },
        { id: 'bandi-concorso',        label: 'Bandi di concorso',                  articolo: 'Art. 19',    schemaKey: null },
        { id: 'performance',           label: 'Performance',                        articolo: 'Art. 20',    schemaKey: null },
        { id: 'enti-controllati',      label: 'Enti controllati',                   articolo: 'Art. 22',    schemaKey: null },
        { id: 'attivita-procedimenti', label: "Attivit\u00e0 e procedimenti",       articolo: 'Art. 24',    schemaKey: null },
        { id: 'provvedimenti',         label: 'Provvedimenti',                      articolo: 'Art. 23',    schemaKey: null },
        { id: 'bandi-gara',           label: 'Bandi di gara e contratti',           articolo: 'Art. 37',    schemaKey: null },
        { id: 'sovvenzioni',           label: 'Sovvenzioni e contributi',           articolo: 'Art. 26-27', schemaKey: null },
        { id: 'bilanci',              label: 'Bilanci',                             articolo: 'Art. 29',    schemaKey: null },
        { id: 'pagamenti',            label: "Pagamenti dell\u0027amministrazione", articolo: 'Art. 4-bis', schemaKey: 'art4-bis' },
        { id: 'controlli-rilievi',    label: "Controlli e rilievi sull\u0027amm.",  articolo: 'Art. 31',    schemaKey: 'art31' },
    ];

    // Keywords to match crawled tree branches to AT sections
    var SECTION_MATCH_KEYWORDS = {
        'disposizioni-generali': ['disposizioni generali', 'programma triennale', 'piano triennale'],
        'organizzazione':        ['organizzazione', 'organi di indirizzo', 'organigramma', 'articolazione degli uffici', 'organi politico'],
        'consulenti':            ['consulenti', 'collaboratori', 'incarichi di collaborazione'],
        'personale':             ['personale', 'dotazione organica', 'costo del personale', 'tassi di assenza', 'incarichi conferiti', 'contrattazione'],
        'bandi-concorso':        ['bandi di concorso', 'concorsi', 'selezioni'],
        'performance':           ['performance', 'piano della performance', 'relazione sulla performance', 'valutazione'],
        'enti-controllati':      ['enti controllati', 'enti vigilati', "societ\u00e0 partecipate", 'enti di diritto privato'],
        'attivita-procedimenti': ["attivit\u00e0 e procedimenti", 'procedimenti', 'dati aggregati', 'tipologie di procedimento'],
        'provvedimenti':         ['provvedimenti', 'provvedimenti dirigenti', 'provvedimenti organi'],
        'bandi-gara':           ['bandi di gara', 'contratti', 'gare', 'avvisi'],
        'sovvenzioni':           ['sovvenzioni', 'contributi', 'sussidi', 'vantaggi economici', "criteri e modalit\u00e0"],
        'bilanci':              ['bilanci', 'bilancio preventivo', 'bilancio consuntivo', 'piano degli indicatori'],
        'pagamenti':            ['pagamenti', 'iban', 'pagamenti informatici', "indicatore di tempestivit\u00e0"],
        'controlli-rilievi':    ['controlli e rilievi', 'oiv', 'organismo indipendente', 'organi di revisione', 'corte dei conti', 'rilievi'],
    };

    // ── Utilities ──
    function escapeHtml(v) {
        return String(v == null ? '' : v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    }

    function badge(status, text, icon) {
        var cls = status === 'ok' ? 'bg-success' : status === 'warn' ? 'bg-warning text-dark' : status === 'bad' ? 'bg-danger' : status === 'primary' ? 'bg-primary' : 'bg-secondary';
        var ic = icon ? '<i class="bi ' + icon + ' me-1"></i>' : '';
        return '<span class="badge ' + cls + ' me-1 mb-1">' + ic + escapeHtml(text) + '</span>';
    }

    function fileExtFromURL(raw) {
        var m = String(raw || '').toLowerCase().match(/\.([a-z0-9]{1,8})(?:$|[?#\/])/);
        return m ? m[1] : '';
    }

    function docTypeBadge(url) {
        var ext = fileExtFromURL(url);
        if (ext === 'pdf') return badge('bad', 'PDF', 'bi-filetype-pdf');
        if (['xls','xlsx','csv'].indexOf(ext) !== -1) return badge('ok', ext.toUpperCase(), 'bi-file-earmark-spreadsheet');
        if (['doc','docx'].indexOf(ext) !== -1) return badge('info', ext.toUpperCase(), 'bi-file-earmark-word');
        if (ext) return badge('info', ext.toUpperCase(), 'bi-file-earmark');
        return badge('info', 'LINK', 'bi-link-45deg');
    }

    // ── Read PA context from sessionStorage ──
    function loadPAContext() {
        try {
            var ctx = JSON.parse(sessionStorage.getItem('pa_context') || 'null');
            if (ctx && ctx.code && ctx.rootURL) {
                currentPaCode = ctx.code;
                currentPaName = ctx.name || ctx.code;
                currentRootURL = ctx.rootURL;
                return true;
            }
        } catch (_) {}
        return false;
    }

    // ── Show "no PA" state ──
    function showNoPAState() {
        atTreeContainer.innerHTML =
            '<div class="tw-p-6 tw-text-center tw-text-gray-400">' +
            '<i class="bi bi-shield-lock tw-text-[40px] tw-mb-3 tw-opacity-40 d-block"></i>' +
            '<p class="tw-text-[14px] tw-text-[#999999] tw-mb-2">Nessuna PA selezionata.</p>' +
            '<p class="tw-text-[12px] tw-text-[#bbbbbb]">Torna alla <a href="/" class="text-primary">pagina principale</a>, seleziona un\'amministrazione e attendi il caricamento della struttura.</p>' +
            '</div>';
        detailBody.innerHTML = '';
        detailTitle.textContent = 'Struttura non disponibile';
        detailArticle.textContent = '';
        detailBadges.innerHTML = '';
        updateStats(0, 0);
    }

    // ── Stats bar ──
    function updateStats(covered, total) {
        var uncovered = total - covered;
        var pct = total > 0 ? Math.round((covered / total) * 100) : 0;
        var el;
        el = document.getElementById('stat-covered');   if (el) el.textContent = covered;
        el = document.getElementById('stat-uncovered');  if (el) el.textContent = uncovered;
        el = document.getElementById('stat-pct');        if (el) el.textContent = pct + '%';
        el = document.getElementById('stat-bar');        if (el) el.style.width = pct + '%';
    }

    // ── Load all data from real APIs ──
    async function loadAllData() {
        atTreeContainer.innerHTML =
            '<div class="tw-p-6 tw-text-center">' +
            '<div class="spinner-border text-primary mb-3" role="status"></div>' +
            '<p class="tw-text-[13px] tw-text-[#666666]">Caricamento struttura per <strong>' + escapeHtml(currentPaName) + '</strong>...</p>' +
            '</div>';
        detailBody.innerHTML =
            '<div class="tw-text-center tw-py-12 tw-text-gray-400">' +
            '<div class="spinner-border text-primary mb-3" role="status"></div>' +
            '<p class="tw-text-[14px]">Caricamento dati...</p>' +
            '</div>';

        if (paBadgeName) paBadgeName.textContent = currentPaName;
        if (paBadge) paBadge.classList.remove('d-none');

        try {
            var apiResults = await Promise.allSettled([
                fetch('/api/pa/' + currentPaCode + '/structure?url=' + encodeURIComponent(currentRootURL))
                    .then(function(r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }),
                fetch('/api/pa/' + currentPaCode + '/files?url=' + encodeURIComponent(currentRootURL) + '&limit=20000')
                    .then(function(r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }),
                fetch('/api/publishing/schemas')
                    .then(function(r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
            ]);

            if (apiResults[0].status === 'fulfilled') {
                crawledTree = apiResults[0].value;
            } else {
                console.warn('Tree load failed:', apiResults[0].reason);
                crawledTree = null;
            }

            if (apiResults[1].status === 'fulfilled') {
                var fdata = apiResults[1].value;
                allFiles = fdata.files || fdata.data || (Array.isArray(fdata) ? fdata : []);
            } else {
                console.warn('Files load failed:', apiResults[1].reason);
                allFiles = [];
            }

            if (apiResults[2].status === 'fulfilled') {
                anacSchemas = apiResults[2].value.schemas || [];
            } else {
                console.warn('Schemas load failed:', apiResults[2].reason);
                anacSchemas = [];
            }

            mapFilesToSections();
            renderATTree();

            detailBody.innerHTML =
                '<div class="tw-text-center tw-text-gray-400 tw-py-12">' +
                '<i data-lucide="list-tree" class="tw-w-16 tw-h-16 tw-mx-auto tw-mb-3 tw-opacity-40"></i>' +
                '<p class="tw-text-[14px] tw-text-[#999999]">Seleziona una sezione dall\'albero per visualizzarne i dettagli.</p>' +
                '<p class="tw-text-[12px] tw-text-[#bbbbbb]">' + allFiles.length + ' documenti trovati in Elasticsearch per <strong>' + escapeHtml(currentPaName) + '</strong></p>' +
                '</div>';
            if (window.lucide) lucide.createIcons();

        } catch (err) {
            console.error('loadAllData failed:', err);
            atTreeContainer.innerHTML = '<div class="tw-p-4 text-danger"><i class="bi bi-exclamation-triangle me-2"></i>Errore: ' + escapeHtml(err.message) + '</div>';
        }
    }

    // ── Map files to AT sections ──
    var sectionData = {};

    function mapFilesToSections() {
        AT_SECTIONS.forEach(function(sec) {
            sectionData[sec.id] = { files: [], branch: null, schemaId: null };
        });

        AT_SECTIONS.forEach(function(sec) {
            if (sec.schemaKey) {
                var schema = anacSchemas.find(function(s) {
                    return (s.key || s.id || '').toLowerCase().indexOf(sec.schemaKey) !== -1;
                });
                if (schema) sectionData[sec.id].schemaId = schema.id || schema.key;
            }
        });

        allFiles.forEach(function(file) {
            var searchText = [
                file.path_text || '',
                file.path_labeled || '',
                file.title || '',
                (file.meta && file.meta.anchor_text) || ''
            ].join(' ').toLowerCase();

            for (var i = 0; i < AT_SECTIONS.length; i++) {
                var sec = AT_SECTIONS[i];
                var keywords = SECTION_MATCH_KEYWORDS[sec.id] || [];
                var matched = keywords.some(function(kw) { return searchText.indexOf(kw) !== -1; });
                if (matched) {
                    sectionData[sec.id].files.push(file);
                    break;
                }
            }
        });

        if (crawledTree) {
            var firstLevel = Array.isArray(crawledTree)
                ? crawledTree
                : (crawledTree.children || [crawledTree]);

            AT_SECTIONS.forEach(function(sec) {
                sectionData[sec.id].branch = findMatchingBranch(firstLevel, SECTION_MATCH_KEYWORDS[sec.id] || []);
            });
        }

        var covered = AT_SECTIONS.filter(function(s) {
            return sectionData[s.id].files.length > 0 || sectionData[s.id].branch;
        }).length;
        updateStats(covered, AT_SECTIONS.length);
    }

    function findMatchingBranch(nodes, keywords) {
        if (!nodes || !keywords.length) return null;
        var arr = Array.isArray(nodes) ? nodes : [nodes];
        var i, j, k, title;
        for (i = 0; i < arr.length; i++) {
            title = (arr[i].title || arr[i].text || '').toLowerCase().trim();
            if (keywords.some(function(kw) { return title.indexOf(kw) !== -1; })) return arr[i];
        }
        for (j = 0; j < arr.length; j++) {
            if (arr[j].children) {
                for (k = 0; k < arr[j].children.length; k++) {
                    var t = (arr[j].children[k].title || arr[j].children[k].text || '').toLowerCase().trim();
                    if (keywords.some(function(kw) { return t.indexOf(kw) !== -1; })) return arr[j].children[k];
                }
            }
        }
        return null;
    }

    // ── Render AT Tree ──
    function renderATTree() {
        atTreeContainer.innerHTML = '';
        var ul = document.createElement('ul');
        ul.className = 'list-unstyled mb-0';

        AT_SECTIONS.forEach(function(sec) {
            var li = document.createElement('li');
            var data = sectionData[sec.id] || {};
            var fileCount = (data.files || []).length;
            var hasBranch = !!data.branch;
            var hasContent = fileCount > 0 || hasBranch;
            var hasSchema = !!sec.schemaKey && !!data.schemaId;
            var isSelected = selectedSection && selectedSection.id === sec.id;

            var row = document.createElement('div');
            row.className = 'tw-flex tw-items-center tw-gap-2 tw-px-3 tw-py-2.5 tw-cursor-pointer tw-border-b tw-border-[#F0F0F0] tw-transition-colors ' +
                (isSelected ? 'tw-bg-[#E8F4F8] tw-border-l-[3px] tw-border-l-[#0066CC]' : 'hover:tw-bg-[#FAFAFA]');

            var dot = document.createElement('span');
            dot.className = hasContent
                ? 'tw-w-2.5 tw-h-2.5 tw-rounded-full tw-flex-shrink-0 ' + (hasSchema ? 'tw-bg-green-500' : 'tw-bg-blue-400')
                : 'tw-w-2.5 tw-h-2.5 tw-rounded-full tw-bg-gray-300 tw-flex-shrink-0';
            dot.title = hasSchema ? 'Schema ANAC + documenti' : hasContent ? 'Documenti trovati' : 'Nessun contenuto';
            row.appendChild(dot);

            var content = document.createElement('div');
            content.className = 'tw-flex-1 tw-min-w-0';
            content.innerHTML =
                '<div class="tw-text-[13px] tw-font-semibold tw-text-[#333333] tw-truncate">' + escapeHtml(sec.label) + '</div>' +
                '<div class="tw-text-[11px] tw-text-[#999999]">' + escapeHtml(sec.articolo) + (fileCount > 0 ? ' &middot; ' + fileCount + ' doc' : '') + '</div>';
            row.appendChild(content);

            if (hasSchema) {
                var icon = document.createElement('i');
                icon.className = 'bi bi-file-earmark-code tw-text-[#0066CC] tw-text-[14px] tw-flex-shrink-0';
                icon.title = 'Schema ANAC disponibile';
                row.appendChild(icon);
            }
            if (fileCount > 0) {
                var countEl = document.createElement('span');
                countEl.className = 'badge bg-light text-dark border tw-text-[10px]';
                countEl.textContent = fileCount;
                row.appendChild(countEl);
            }

            row.addEventListener('click', (function(s) { return function() { selectSection(s); }; })(sec));
            li.appendChild(row);
            ul.appendChild(li);
        });

        atTreeContainer.appendChild(ul);
    }

    // ── Section selection ──
    function selectSection(sec) {
        selectedSection = sec;
        renderATTree();

        detailTitle.textContent = sec.label;
        detailArticle.textContent = sec.articolo;

        var data = sectionData[sec.id] || {};
        var hasSchema = !!sec.schemaKey && !!data.schemaId;
        var fileCount = (data.files || []).length;

        detailBadges.innerHTML = '';
        if (hasSchema) detailBadges.innerHTML += badge('ok', 'Schema ANAC', 'bi-check-circle');
        if (fileCount > 0) detailBadges.innerHTML += badge('primary', fileCount + ' documenti', 'bi-files');
        if (!fileCount && !data.branch) detailBadges.innerHTML += badge('info', 'Nessun contenuto', 'bi-dash-circle');

        renderSectionDetail(sec, data);
    }

    // ── Section detail rendering ──
    function renderSectionDetail(sec, data) {
        variantTabs.classList.add('d-none');
        var files = data.files || [];
        var html = '';

        if (files.length === 0 && !data.branch) {
            html =
                '<div class="tw-py-8 tw-text-center">' +
                '<i class="bi bi-folder-x tw-text-[40px] tw-text-gray-300 d-block tw-mb-3"></i>' +
                '<p class="tw-text-[14px] tw-text-[#666666] tw-mb-1">Nessun contenuto trovato per questa sezione.</p>' +
                '<p class="tw-text-[12px] tw-text-[#999999]">La PA potrebbe non pubblicare dati oppure i dati non sono stati rilevati dal crawling.</p>' +
                '</div>';
            detailBody.innerHTML = html;
            return;
        }

        if (sec.schemaKey && data.schemaId && files.length > 0) {
            html +=
                '<div class="card mb-3 border-0 shadow-sm" id="schema-eval-card">' +
                '<div class="card-header bg-light border-0 d-flex justify-content-between align-items-center">' +
                '<span><i class="bi bi-file-earmark-code me-2 text-primary"></i><strong>Valutazione Schema ANAC (' + escapeHtml(sec.articolo) + ')</strong></span>' +
                '<button class="btn btn-sm btn-outline-primary" id="btn-evaluate-schema" data-schema="' + escapeHtml(data.schemaId) + '">' +
                '<i class="bi bi-lightning me-1"></i>Valuta documenti</button>' +
                '</div>' +
                '<div class="card-body" id="schema-eval-body">' +
                '<p class="tw-text-[13px] tw-text-[#666666] mb-0">Premi "Valuta documenti" per identificare quali file sono compatibili con lo schema e richiedere l\'estrazione dei dati strutturati.</p>' +
                '</div></div>';
        }

        if (files.length > 0) html += renderFilesTable(files, sec, data);
        if (data.branch) html += renderBranchTree(data.branch);

        detailBody.innerHTML = html;

        var evalBtn = document.getElementById('btn-evaluate-schema');
        if (evalBtn) evalBtn.addEventListener('click', function() { evaluateSchema(sec, data); });

        detailBody.querySelectorAll('.btn-extract').forEach(function(btn) {
            btn.addEventListener('click', function() {
                extractDocument(btn.dataset.url, btn.dataset.title, btn.dataset.schema, sec, btn);
            });
        });

        detailBody.querySelectorAll('.btn-ai').forEach(function(btn) {
            btn.addEventListener('click', function(e) {
                e.stopPropagation();
                analyzeDocument(btn.dataset.url);
            });
        });

        detailBody.querySelectorAll('.btn-bilancio').forEach(function(btn) {
            btn.addEventListener('click', function(e) {
                e.stopPropagation();
                runBilancioAnalysis(btn.dataset.url, btn.dataset.title);
            });
        });

        detailBody.querySelectorAll('.btn-download').forEach(function(btn) {
            btn.addEventListener('click', function(e) {
                e.stopPropagation();
                downloadFile(btn.dataset.url, btn);
            });
        });
    }

    // ── Bilancio detection (mirrors isBilancioNode from app.js) ──
    function isBilancioFile(f) {
        var url = String(f.url || '').toLowerCase();
        var title = String(f.title || f.path_text || '').toLowerCase();
        var pathText = String(f.path_text || f.path_labeled || '').toLowerCase();
        var hay = title + ' ' + pathText + ' ' + url;
        var extOk = /\.(pdf|xls|xlsx|csv)\b/i.test(url);
        var kw = hay.indexOf('bilancio') >= 0 || hay.indexOf('consuntivo') >= 0 || hay.indexOf('preventivo') >= 0;
        return extOk && kw;
    }

    // ── Display model name helper ──
    function displayModelName(v) {
        var s = String(v || '').trim();
        if (!s) return '';
        return s.indexOf('/') >= 0 ? s.split('/').pop() : s;
    }

    // ── AI Analyze Document (Sintesi Veloce) ──
    async function analyzeDocument(url) {
        var modalEl = document.getElementById('aiModal');
        if (!modalEl) return;
        var modal = new bootstrap.Modal(modalEl);
        modal.show();
        var loading = document.getElementById('aiLoading');
        var content = document.getElementById('aiContent');
        if (loading) loading.classList.remove('d-none');
        if (content) content.innerHTML = '';
        try {
            var res = await fetch('/api/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url: url })
            });
            var ct = (res.headers.get('content-type') || '').toLowerCase();
            var raw = await res.text();
            var data = null;
            if (ct.indexOf('application/json') >= 0) {
                try { data = raw ? JSON.parse(raw) : null; } catch (e) { throw new Error('Risposta non valida dal server (' + res.status + ')'); }
            }
            if (!res.ok) {
                var msg = data && (data.error || data.details) ? (data.error || data.details) : (raw || 'HTTP Error: ' + res.status);
                throw new Error(String(msg));
            }
            if (!data || !data.result) throw new Error('Risposta vuota dal server');
            var model = data && data.meta && data.meta.model ? displayModelName(data.meta.model) : '';
            var line = model ? '<div class="small text-muted mb-2">Modello: ' + escapeHtml(model) + '</div>' : '';
            if (content) content.innerHTML = line + parseMarkdown(data.result);
        } catch (err) {
            if (content) content.innerHTML = '<div class="alert alert-danger"><i class="bi bi-exclamation-triangle-fill me-2"></i><strong>Errore durante l\'analisi:</strong><br>' + escapeHtml(err.message) + '</div>';
        } finally {
            if (loading) loading.classList.add('d-none');
        }
    }

    // ── Download via iframe (same as main page) ──
    function downloadFile(url, btnEl) {
        var originalHtml = btnEl.innerHTML;
        btnEl.innerHTML = '<span class="spinner-border spinner-border-sm" role="status"></span>';
        btnEl.disabled = true;
        var downloadUrl = '/api/download?url=' + encodeURIComponent(url);
        var tempFrame = document.createElement('iframe');
        tempFrame.style.display = 'none';
        tempFrame.src = downloadUrl;
        document.body.appendChild(tempFrame);
        setTimeout(function() {
            btnEl.innerHTML = originalHtml;
            btnEl.disabled = false;
            setTimeout(function() { document.body.removeChild(tempFrame); }, 60000);
        }, 2000);
    }

    // ── Bilancio Dataset Analysis ──
    async function runBilancioAnalysis(url, title) {
        if (bilancioInFlight) return;
        bilancioInFlight = true;
        var offcanvasEl = document.getElementById('bilancioOffcanvas');
        if (!offcanvasEl) return;
        var offcanvas = new bootstrap.Offcanvas(offcanvasEl);
        offcanvas.show();
        var loading = document.getElementById('bilancioLoading');
        var contentEl = document.getElementById('bilancioContent');
        var accordion = document.getElementById('bilancioAccordion');
        if (loading) loading.classList.remove('d-none');
        if (contentEl) contentEl.classList.add('d-none');
        if (accordion) accordion.innerHTML = '';
        try {
            var res = await fetch('/api/bilanci/analysis/dataset', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url: url, title: title || '', pa_id: String(currentPaCode || '') })
            });
            var data = await res.json().catch(function() { return {}; });
            if (!res.ok) {
                var msg = data && data.detail ? String(data.detail) : 'Errore analisi bilancio';
                if (accordion) accordion.innerHTML = '<div class="alert alert-danger"><i class="bi bi-exclamation-triangle me-2"></i>' + escapeHtml(msg) + '</div>';
                return;
            }
            var meta = data && data.meta ? data.meta : {};
            var modelName = meta.model ? displayModelName(meta.model) : '';
            var metaLine = modelName ? 'Modello: ' + modelName : '';

            // Non-success status: show raw/AI output + JSON
            if (data && data.status && String(data.status) !== 'success') {
                var rawResult = typeof data.raw_result === 'string' ? data.raw_result : '';
                var datasetMaybe = data.dataset;
                var technicalLabel = 'Output grezzo';
                var technicalText = rawResult ? rawResult : (function() { try { return JSON.stringify(data, null, 2); } catch (_) { return String(data); } })();
                if (datasetMaybe) {
                    technicalLabel = 'Dataset (JSON)';
                    technicalText = (function() { try { return JSON.stringify(datasetMaybe, null, 2); } catch (_) { return String(datasetMaybe); } })();
                }
                var summaryHtml = rawResult ? parseMarkdown(rawResult) : '<div class="text-muted small">Risposta AI non disponibile.</div>';
                if (accordion) {
                    accordion.innerHTML =
                        '<div class="row g-2">' +
                        '<div class="col-12 col-lg-6"><div class="card shadow-sm h-100">' +
                        '<div class="card-header bg-white d-flex align-items-center justify-content-between">' +
                        '<div class="fw-semibold"><i class="bi bi-chat-square-text me-2 text-primary"></i>Risposta AI</div>' +
                        (metaLine ? '<div class="small text-muted">' + escapeHtml(metaLine) + '</div>' : '') +
                        '</div><div class="card-body custom-scrollbar" style="height: 56vh; overflow: auto;">' + summaryHtml + '</div></div></div>' +
                        '<div class="col-12 col-lg-6"><div class="card shadow-sm h-100">' +
                        '<div class="card-header bg-white d-flex align-items-center justify-content-between">' +
                        '<div class="fw-semibold"><i class="bi bi-braces me-2 text-primary"></i>' + escapeHtml(technicalLabel) + '</div>' +
                        '<button class="btn btn-sm btn-outline-secondary" id="copyBilancioBtn"><i class="bi bi-clipboard me-1"></i>Copia</button>' +
                        '</div><div class="card-body custom-scrollbar" style="height: 56vh; overflow: auto;">' +
                        '<pre class="mb-0" style="white-space: pre-wrap;"><code id="bilancioJsonCode">' + escapeHtml(technicalText) + '</code></pre>' +
                        '</div></div></div></div>';
                    var copyBtn = document.getElementById('copyBilancioBtn');
                    if (copyBtn) copyBtn.addEventListener('click', function() {
                        var raw = (document.getElementById('bilancioJsonCode') || {}).textContent || '';
                        if (navigator.clipboard) navigator.clipboard.writeText(raw).catch(function() {});
                    });
                }
                return;
            }

            // Success: show dataset JSON + charts placeholder
            var dataset = data.dataset;
            var pretty = (function() { try { return JSON.stringify(dataset, null, 2); } catch (_) { return String(dataset); } })();
            if (accordion) {
                accordion.innerHTML =
                    '<div class="row g-2">' +
                    '<div class="col-12"><div class="card shadow-sm">' +
                    '<div class="card-header bg-white d-flex align-items-center justify-content-between">' +
                    '<div class="fw-semibold"><i class="bi bi-graph-up-arrow me-2 text-primary"></i>Risultati Analisi Bilancio</div>' +
                    (metaLine ? '<div class="small text-muted">' + escapeHtml(metaLine) + '</div>' : '') +
                    '</div><div class="card-body custom-scrollbar" style="max-height: 70vh; overflow: auto;">' +
                    '<div id="bilancioChartsArea"></div>' +
                    '<details class="mt-3"><summary class="tw-text-[12px] tw-text-[#666666] tw-cursor-pointer"><i class="bi bi-braces me-1"></i>Dataset JSON</summary>' +
                    '<pre class="mt-2 mb-0" style="white-space: pre-wrap; max-height: 400px; overflow: auto;"><code>' + escapeHtml(pretty) + '</code></pre></details>' +
                    '</div></div></div></div>';
            }
        } catch (err) {
            if (accordion) accordion.innerHTML = '<div class="alert alert-danger"><i class="bi bi-exclamation-triangle me-2"></i>' + escapeHtml(err.message) + '</div>';
        } finally {
            bilancioInFlight = false;
            if (loading) loading.classList.add('d-none');
            if (contentEl) contentEl.classList.remove('d-none');
        }
    }

    // ── File list table ──
    function renderFilesTable(files, sec, data) {
        var hasSchema = sec.schemaKey && data.schemaId;
        var rows = files.map(function(f) {
            var title = f.title || f.path_text || f.url;
            var pathText = f.path_text || f.path_labeled || '';
            var bilancio = isBilancioFile(f);
            return '<tr>' +
                '<td class="text-truncate" style="max-width: 300px;" title="' + escapeHtml(title) + '"><i class="bi bi-file-earmark-text me-2 text-primary"></i>' + escapeHtml(title) + '</td>' +
                '<td class="text-truncate tw-text-[11px] text-muted" style="max-width: 250px;" title="' + escapeHtml(pathText) + '">' + escapeHtml(pathText) + '</td>' +
                '<td>' + docTypeBadge(f.url) + '</td>' +
                '<td class="text-end text-nowrap">' +
                (hasSchema ? '<button class="btn btn-sm btn-outline-warning me-1 btn-extract" data-url="' + escapeHtml(f.url) + '" data-title="' + escapeHtml(title) + '" data-schema="' + escapeHtml(data.schemaId) + '" title="Estrai dati strutturati"><i class="bi bi-stars"></i></button>' : '') +
                (bilancio ? '<button class="btn btn-sm btn-outline-info me-1 btn-bilancio" data-url="' + escapeHtml(f.url) + '" data-title="' + escapeHtml(title) + '" title="Analisi Bilancio"><i class="bi bi-bar-chart-line"></i></button>' : '') +
                '<button class="btn btn-sm btn-outline-secondary me-1 btn-ai" data-url="' + escapeHtml(f.url) + '" title="Sintesi Veloce"><i class="bi bi-lightbulb"></i></button>' +
                '<button class="btn btn-sm btn-primary btn-download" data-url="' + escapeHtml(f.url) + '" title="Scarica"><i class="bi bi-download"></i></button>' +
                '</td></tr>';
        }).join('');

        return '<div class="card border-0 shadow-sm mb-3">' +
            '<div class="card-header bg-light border-0"><i class="bi bi-files me-2 text-primary"></i><strong>Documenti pubblicati (' + files.length + ')</strong></div>' +
            '<div class="card-body p-0"><div class="table-responsive">' +
            '<table class="table table-hover mb-0 align-middle tw-text-[13px]">' +
            '<thead class="table-light"><tr><th>Documento</th><th>Percorso AT</th><th>Tipo</th><th class="text-end" style="width: 220px;">Azioni</th></tr></thead>' +
            '<tbody>' + rows + '</tbody></table></div></div></div>';
    }

    // ── Crawled branch sub-tree ──
    function renderBranchTree(branch) {
        var childNodes = branch.children || [];
        if (childNodes.length === 0) return '';
        var rows = '';
        function walk(node, depth) {
            var indent = depth * 20;
            var isFile = node.type === 'file' || node.node_kind === 'file' || (!node.children || node.children.length === 0);
            var icon = isFile ? 'bi-file-earmark-text text-secondary' : 'bi-folder2-open text-warning';
            var title = node.title || node.text || '(senza titolo)';
            rows += '<tr><td style="padding-left: ' + (indent + 12) + 'px;"><i class="bi ' + icon + ' me-2"></i>' + escapeHtml(title) + '</td>' +
                '<td>' + (isFile && node.url ? docTypeBadge(node.url) : '') + '</td>' +
                '<td class="text-end">' + (isFile && node.url ? '<a href="' + escapeHtml(node.url) + '" target="_blank" class="btn btn-sm btn-outline-primary"><i class="bi bi-box-arrow-up-right"></i></a>' : '') + '</td></tr>';
            if (node.children) node.children.forEach(function(ch) { walk(ch, depth + 1); });
        }
        childNodes.forEach(function(ch) { walk(ch, 0); });
        return '<div class="card border-0 shadow-sm mb-3">' +
            '<div class="card-header bg-light border-0"><i class="bi bi-diagram-3 me-2 text-warning"></i>' +
            '<strong>Sotto-albero dal crawl: ' + escapeHtml(branch.title || branch.text || '') + '</strong></div>' +
            '<div class="card-body p-0"><div class="table-responsive" style="max-height: 400px; overflow-y: auto;">' +
            '<table class="table table-sm table-hover mb-0 align-middle tw-text-[12px]">' +
            '<thead class="table-light"><tr><th>Elemento</th><th style="width: 80px;">Tipo</th><th style="width: 60px;" class="text-end">Link</th></tr></thead>' +
            '<tbody>' + rows + '</tbody></table></div></div></div>';
    }

    // ── Schema evaluation (batch) ──
    async function evaluateSchema(sec, data) {
        var evalBody = document.getElementById('schema-eval-body');
        var evalBtn = document.getElementById('btn-evaluate-schema');
        if (!evalBody || !evalBtn) return;

        evalBtn.disabled = true;
        evalBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>Valutazione...';
        evalBody.innerHTML =
            '<div class="tw-text-center tw-py-3">' +
            '<div class="spinner-border text-primary spinner-border-sm me-2"></div>' +
            '<span class="tw-text-[13px] tw-text-[#666666]">Valutazione di ' + data.files.length + ' documenti contro lo schema ANAC...</span></div>';

        try {
            var branchHint = data.branch ? (data.branch.title || data.branch.text || '') : sec.label;
            var payload = {
                branch_hint: branchHint,
                files: data.files.map(function(f) { return { url: f.url, title: f.title || f.path_text || '' }; })
            };

            var resp = await fetch('/api/publishing/evaluate-batch', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            if (!resp.ok) throw new Error('HTTP ' + resp.status);
            var result = await resp.json();
            var evalResults = result.results || [];

            var eligible = evalResults.filter(function(r) { return r.eligible; });
            var notEligible = evalResults.filter(function(r) { return !r.eligible; });

            var html = '<p class="tw-text-[13px] tw-mb-3">' +
                badge('ok', eligible.length + ' compatibili', 'bi-check-circle') +
                badge('info', notEligible.length + ' non compatibili', 'bi-dash-circle') + '</p>';

            if (eligible.length > 0) {
                html += '<div class="table-responsive"><table class="table table-sm table-hover mb-0 align-middle tw-text-[12px]">' +
                    '<thead class="table-light"><tr><th>File</th><th>Schema</th><th>Score</th><th class="text-end">Estrai</th></tr></thead><tbody>';
                eligible.forEach(function(r) {
                    var best = r.best || {};
                    var matchFile = data.files.find(function(f) { return f.url === r.url; });
                    var title = matchFile ? matchFile.title : r.url;
                    html += '<tr><td class="text-truncate" style="max-width: 250px;" title="' + escapeHtml(r.url) + '">' + escapeHtml(title) + '</td>' +
                        '<td>' + badge('primary', best.schema_id || '?', 'bi-file-earmark-code') + '</td>' +
                        '<td><span class="badge ' + (best.score >= 70 ? 'bg-success' : best.score >= 40 ? 'bg-warning text-dark' : 'bg-secondary') + '">' + (best.score || 0) + '/100</span></td>' +
                        '<td class="text-end"><button class="btn btn-sm btn-warning btn-extract-eval" data-url="' + escapeHtml(r.url) + '" data-title="' + escapeHtml(title) + '" data-schema="' + escapeHtml(best.schema_id || data.schemaId) + '">' +
                        '<i class="bi bi-stars me-1"></i>Estrai</button></td></tr>';
                });
                html += '</tbody></table></div>';
            }

            evalBody.innerHTML = html;
            evalBtn.innerHTML = '<i class="bi bi-check-circle me-1"></i>Valutazione completata';
            evalBtn.classList.remove('btn-outline-primary');
            evalBtn.classList.add('btn-outline-success');

            evalBody.querySelectorAll('.btn-extract-eval').forEach(function(btn) {
                btn.addEventListener('click', function() {
                    extractDocument(btn.dataset.url, btn.dataset.title, btn.dataset.schema, sec, btn);
                });
            });

        } catch (err) {
            evalBody.innerHTML = '<div class="alert alert-danger mb-0"><i class="bi bi-exclamation-triangle me-2"></i>' + escapeHtml(err.message) + '</div>';
            evalBtn.disabled = false;
            evalBtn.innerHTML = '<i class="bi bi-lightning me-1"></i>Riprova';
        }
    }

    // ── Extract structured data ──
    async function extractDocument(url, title, schemaId, sec, triggerBtn) {
        if (triggerBtn) {
            triggerBtn.disabled = true;
            triggerBtn.innerHTML = '<span class="spinner-border spinner-border-sm"></span>';
        }
        try {
            var branchHint = sectionData[sec.id] && sectionData[sec.id].branch
                ? (sectionData[sec.id].branch.title || sectionData[sec.id].branch.text || '')
                : sec.label;

            var resp = await fetch('/api/publishing/extract', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url: url, title: title || '', schema_id: schemaId, branch_hint: branchHint, pa_id: currentPaCode })
            });
            if (!resp.ok) {
                var errData = {};
                try { errData = await resp.json(); } catch(_) {}
                throw new Error(errData.detail || errData.error || 'HTTP ' + resp.status);
            }
            var result = await resp.json();
            showExtractedData(result, title, sec);
        } catch (err) {
            alert('Errore estrazione: ' + err.message);
            if (triggerBtn) { triggerBtn.disabled = false; triggerBtn.innerHTML = '<i class="bi bi-stars"></i>'; }
        }
    }

    // ── Show extracted structured data ──
    function showExtractedData(result, docTitle, sec) {
        var data = result.data || {};
        var report = result.report || '';
        var completeness = result.completeness || {};

        var html =
            '<div class="card border-0 shadow-sm mb-3 border-start border-warning border-3">' +
            '<div class="card-header bg-warning bg-opacity-10 border-0 d-flex justify-content-between align-items-center">' +
            '<span><i class="bi bi-stars me-2 text-warning"></i><strong>Dati Estratti: ' + escapeHtml(docTitle) + '</strong></span><span>';
        if (completeness.pct !== undefined) {
            html += '<span class="badge ' + (completeness.pct >= 70 ? 'bg-success' : completeness.pct >= 40 ? 'bg-warning text-dark' : 'bg-danger') + '">Completezza: ' + completeness.pct + '%</span>';
        }
        if (completeness.filled !== undefined) {
            html += '<span class="badge bg-light text-dark border ms-1">' + completeness.filled + '/' + completeness.total + ' campi</span>';
        }
        html += '</span></div><div class="card-body">';
        html += renderExtractedObject(data, 0);
        if (report) {
            html += '<details class="mt-3"><summary class="tw-text-[12px] tw-text-[#666666] tw-cursor-pointer"><i class="bi bi-journal-text me-1"></i>Report di estrazione</summary>' +
                '<div class="tw-mt-2 tw-p-3 tw-bg-gray-50 tw-rounded tw-text-[12px]">' + parseMarkdown(report) + '</div></details>';
        }
        html += '</div></div>';
        detailBody.insertAdjacentHTML('afterbegin', html);
    }

    function renderExtractedObject(obj, depth) {
        if (obj === null || obj === undefined) return '<span class="text-muted">&mdash;</span>';
        if (typeof obj !== 'object') return '<span>' + escapeHtml(String(obj)) + '</span>';
        if (Array.isArray(obj)) {
            if (obj.length === 0) return '<span class="text-muted">(vuoto)</span>';
            if (typeof obj[0] === 'object' && obj[0] !== null && !Array.isArray(obj[0])) {
                var keys = [];
                obj.forEach(function(item) { Object.keys(item).forEach(function(k) { if (keys.indexOf(k) === -1) keys.push(k); }); });
                return '<div class="table-responsive"><table class="table table-sm table-bordered mb-2 tw-text-[12px]">' +
                    '<thead class="table-light"><tr>' + keys.map(function(k) { return '<th>' + escapeHtml(k) + '</th>'; }).join('') + '</tr></thead>' +
                    '<tbody>' + obj.map(function(item) {
                        return '<tr>' + keys.map(function(k) { return '<td>' + renderExtractedObject(item[k], depth + 1) + '</td>'; }).join('') + '</tr>';
                    }).join('') + '</tbody></table></div>';
            }
            return '<ul class="mb-0 ps-3">' + obj.map(function(v) { return '<li>' + renderExtractedObject(v, depth + 1) + '</li>'; }).join('') + '</ul>';
        }
        var entries = Object.keys(obj).filter(function(k) { return !k.startsWith('_'); }).map(function(k) { return [k, obj[k]]; });
        if (entries.length === 0) return '<span class="text-muted">(vuoto)</span>';
        return '<div class="' + (depth > 0 ? 'ms-2 ps-2 border-start' : '') + '">' +
            entries.map(function(pair) {
                var k = pair[0], v = pair[1];
                var isComplex = typeof v === 'object' && v !== null;
                return '<div class="tw-mb-2"><span class="tw-text-[12px] tw-font-bold tw-text-[#003366]">' + escapeHtml(k) + '</span>' +
                    (isComplex ? '<div class="tw-mt-1">' + renderExtractedObject(v, depth + 1) + '</div>' : ': ' + renderExtractedObject(v, depth + 1)) + '</div>';
            }).join('') + '</div>';
    }

    function parseMarkdown(text) {
        if (!text) return '';
        return text
            .replace(/^### (.*$)/gim, '<h6 class="mt-2 text-secondary">$1</h6>')
            .replace(/^## (.*$)/gim, '<h5 class="mt-3 text-primary">$1</h5>')
            .replace(/\*\*(.*?)\*\*/gim, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/gim, '<em>$1</em>')
            .replace(/^- (.*$)/gim, '<li class="mb-1">$1</li>')
            .replace(/\n/gim, '<br>');
    }

    // ── PA Search ──
    var debounceTimer;

    if (paSearchInput) {
        paSearchInput.addEventListener('input', function(e) {
            var query = e.target.value;
            clearTimeout(debounceTimer);
            if (query.length < 2) { searchResults.classList.add('d-none'); return; }
            debounceTimer = setTimeout(function() {
                fetch('/api/administrations?q=' + encodeURIComponent(query) + '&limit=10')
                    .then(function(r) { return r.json(); })
                    .then(function(resData) {
                        searchResults.innerHTML = '';
                        if (!resData.data || resData.data.length === 0) { searchResults.classList.add('d-none'); return; }
                        resData.data.forEach(function(admin) {
                            var item = document.createElement('a');
                            item.href = '#';
                            item.className = 'list-group-item list-group-item-action';
                            item.innerHTML =
                                '<div class="d-flex justify-content-between"><h6 class="mb-1 tw-text-[13px]">' + escapeHtml(admin.name) + '</h6><small class="text-muted">' + escapeHtml(admin.region || '') + '</small></div>' +
                                '<small class="text-muted">' + escapeHtml(admin.type || '') + ' - ' + escapeHtml(admin.city || '') + '</small>';
                            item.onclick = function(ev) { ev.preventDefault(); selectPA(admin); };
                            searchResults.appendChild(item);
                        });
                        searchResults.classList.remove('d-none');
                    })
                    .catch(function(err) { console.error('Search failed', err); });
            }, 300);
        });
    }

    function selectPA(admin) {
        if (searchResults) searchResults.classList.add('d-none');
        if (paSearchInput) paSearchInput.value = '';
        currentPaCode = admin.code;
        currentPaName = admin.name;
        fetch('/api/pa/' + admin.code + '/transparency-url')
            .then(function(r) { return r.json(); })
            .then(function(resData) {
                currentRootURL = resData.url;
                sessionStorage.setItem('pa_context', JSON.stringify({ code: currentPaCode, name: currentPaName, rootURL: currentRootURL, ts: Date.now() }));
                loadAllData();
            })
            .catch(function() {
                currentRootURL = (admin.website || '').replace(/\/$/, '') + '/amministrazione-trasparente';
                sessionStorage.setItem('pa_context', JSON.stringify({ code: currentPaCode, name: currentPaName, rootURL: currentRootURL, ts: Date.now() }));
                loadAllData();
            });
    }

    if (paBadgeClear) {
        paBadgeClear.addEventListener('click', function() {
            currentPaCode = null;
            currentPaName = null;
            currentRootURL = null;
            crawledTree = null;
            allFiles = [];
            sessionStorage.removeItem('pa_context');
            if (paBadge) paBadge.classList.add('d-none');
            if (paSearchInput) paSearchInput.value = '';
            selectedSection = null;
            showNoPAState();
        });
    }

    // ── Init ──
    if (loadPAContext()) {
        loadAllData();
    } else {
        showNoPAState();
    }
});
