import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { CONSTANTS } from './shared/constants';
import { DocumentoListComponent } from './components/documento-list/documento-list.component';
import { DocumentoFormComponent } from './components/documento-form/documento-form.component';
import { DocumentoDetailComponent } from './components/documento-detail/documento-detail.component';
import { ExternalDocumentListComponent } from './components/external-document-list/external-document-list.component';
import { ExternalDocumentDetailComponent } from './components/external-document-detail/external-document-detail.component';
import { ExternalDocumentEditComponent } from './components/external-document-edit/external-document-edit.component';
import { TransparencySearchComponent } from './components/transparency-search/transparency-search.component';
import { TransparencyStructureComponent } from './components/transparency-structure/transparency-structure.component';
import { RagChatComponent } from './components/rag-chat/rag-chat.component';
import { AnalysisComponent } from './components/analysis/analysis.component';
import { RiskIndicatorsComponent } from './components/risk-indicators/risk-indicators.component';
import { GdeltNewsMonitoringComponent } from './components/gdelt-news-monitoring/gdelt-news-monitoring.component';

const routes: Routes = [
    /* ── GDELT News Intelligence ── */
    {
        path: 'news-monitoring',
        component: GdeltNewsMonitoringComponent,
        data: { breadcrumb: 'Monitoraggio Mediatico' }
    },
    /* ── Trasparenza PA (integrazione pt-scraper-bfs) ── */
    {
        path: 'transparency',
        component: TransparencySearchComponent,
        data: { breadcrumb: 'Trasparenza PA' }
    },
    {
        path: 'trasparenza',
        component: TransparencyStructureComponent,
        data: { breadcrumb: 'Verifica Conformità AT' }
    },
    {
        path: 'rag-chat',
        component: RagChatComponent,
        data: { breadcrumb: 'RAG Chat' }
    },
    {
        path: 'analysis',
        component: AnalysisComponent,
        data: { breadcrumb: 'Analisi' }
    },
    /* ── Documenti interni (CRUD originale) ── */
    {
        path: CONSTANTS.PATH_HOME,
        component: DocumentoListComponent,
        data: { breadcrumb: 'Documenti' }
    },
    {
        path: `${CONSTANTS.PATH_HOME}/nuovo`,
        component: DocumentoFormComponent,
        data: { breadcrumb: 'Nuovo Documento' }
    },
    {
        path: `${CONSTANTS.PATH_HOME}/modifica/:id`,
        component: DocumentoFormComponent,
        data: { breadcrumb: 'Modifica Documento' }
    },
    {
        path: `${CONSTANTS.PATH_HOME}/dettaglio/:id`,
        component: DocumentoDetailComponent,
        data: { breadcrumb: 'Dettaglio Documento' }
    },
    /* ── Elasticsearch browser ── */
    {
        path: 'external-documents',
        component: ExternalDocumentListComponent,
        data: { breadcrumb: 'Ricerca Documenti ES' }
    },
    {
        path: 'external-documents/:id/detail',
        component: ExternalDocumentDetailComponent,
        data: { breadcrumb: 'Dettaglio Documento Esterno' }
    },
    {
        path: 'external-documents/:id/edit',
        component: ExternalDocumentEditComponent,
        data: { breadcrumb: 'Modifica Documento Esterno' }
    },
    /* ── Indicatori di rischio (Elysia) ── */
    {
        path: 'indicatori-rischio',
        component: RiskIndicatorsComponent,
        data: { breadcrumb: 'Indicatori di Rischio' }
    },
    /* ── Default: landing page è Trasparenza ── */
    {
        path: '',
        redirectTo: 'transparency',
        pathMatch: 'full'
    }
];

@NgModule({
    imports: [RouterModule.forRoot(routes)],
    exports: [RouterModule]
})
export class AppRoutingModule { }
