import { NgModule, LOCALE_ID } from '@angular/core';
import { BrowserModule } from '@angular/platform-browser';
import { HttpClientModule, HttpClient, HTTP_INTERCEPTORS } from '@angular/common/http';
import { ReactiveFormsModule, FormsModule } from '@angular/forms';
import { APP_BASE_HREF, CommonModule, registerLocaleData } from '@angular/common';
import localeIt from '@angular/common/locales/it';

// ngx-translate (predisposto per integrazione futura con ANAC i18n)
import { TranslateModule, TranslateLoader } from '@ngx-translate/core';
import { TranslateHttpLoader } from '@ngx-translate/http-loader';

import { AppRoutingModule } from './app-routing.module';
import { AppComponent } from './app.component';

import { ErrorInterceptor } from './core/interceptors/error.interceptor';

// Componenti originali
import { DocumentoListComponent } from './components/documento-list/documento-list.component';
import { DocumentoFormComponent } from './components/documento-form/documento-form.component';
import { DocumentoDetailComponent } from './components/documento-detail/documento-detail.component';
import { ExternalDocumentListComponent } from './components/external-document-list/external-document-list.component';
import { ExternalDocumentDetailComponent } from './components/external-document-detail/external-document-detail.component';
import { ExternalDocumentEditComponent } from './components/external-document-edit/external-document-edit.component';
import { IndexSelectorComponent } from './components/index-selector/index-selector.component';

// Integrazione Trasparenza (pt-scraper-bfs)
import { TransparencySearchComponent } from './components/transparency-search/transparency-search.component';
import { TransparencyStructureComponent } from './components/transparency-structure/transparency-structure.component';
import { RagChatComponent } from './components/rag-chat/rag-chat.component';
import { AnalysisComponent } from './components/analysis/analysis.component';
import { RiskIndicatorsComponent } from './components/risk-indicators/risk-indicators.component';

// GDELT News Intelligence
import { GdeltNewsMonitoringComponent } from './components/gdelt-news-monitoring/gdelt-news-monitoring.component';

registerLocaleData(localeIt, 'it');

export function HttpLoaderFactory(http: HttpClient) {
    return new TranslateHttpLoader(http, './assets/i18n/', '.json');
}

@NgModule({
    declarations: [
        AppComponent,
        // Originali
        DocumentoListComponent,
        DocumentoFormComponent,
        DocumentoDetailComponent,
        ExternalDocumentListComponent,
        ExternalDocumentDetailComponent,
        ExternalDocumentEditComponent,
        IndexSelectorComponent,
        // Integrazione Trasparenza
        TransparencySearchComponent,
        TransparencyStructureComponent,
        RagChatComponent,
        AnalysisComponent,
        RiskIndicatorsComponent,
        // GDELT News Intelligence
        GdeltNewsMonitoringComponent
    ],
    imports: [
        BrowserModule,
        CommonModule,
        AppRoutingModule,
        HttpClientModule,
        ReactiveFormsModule,
        FormsModule,
        TranslateModule.forRoot({
            defaultLanguage: 'it',
            loader: {
                provide: TranslateLoader,
                useFactory: HttpLoaderFactory,
                deps: [HttpClient]
            }
        })
    ],
    providers: [
        { provide: APP_BASE_HREF, useValue: '/' },
        { provide: LOCALE_ID, useValue: 'it' },
        { provide: HTTP_INTERCEPTORS, useClass: ErrorInterceptor, multi: true }
    ],
    bootstrap: [AppComponent]
})
export class AppModule { }
