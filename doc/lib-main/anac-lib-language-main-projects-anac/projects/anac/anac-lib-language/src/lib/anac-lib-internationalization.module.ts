import {
    APP_INITIALIZER,
    LOCALE_ID,
    ModuleWithProviders,
    NgModule
} from '@angular/core';
import { CommonModule } from '@angular/common';
import { LocalizationServiceConfig } from './_services/anac-localization-config.service';
import { TranslateModule } from '@ngx-translate/core';
import { HttpClientModule } from '@angular/common/http';
import { LocalizationService } from './_services/anac-localization.service';

@NgModule({
    declarations: [],
    imports: [CommonModule, HttpClientModule, TranslateModule.forChild()],
    exports: [TranslateModule]
})
export class AnacLibInternationalizationModule {
    public static forRoot(
        config: any
    ): ModuleWithProviders<AnacLibInternationalizationModule> {
        return {
            ngModule: AnacLibInternationalizationModule,
            providers: [
                {
                    provide: APP_INITIALIZER,
                    useFactory: initLocalizationService,
                    deps: [LocalizationService],
                    multi: true
                },
                LocalizationService,
                { provide: LOCALE_ID, useValue: config.locale_id }, // using the initial value
                { provide: LocalizationServiceConfig, useValue: config }
            ]
        };
    }
}

/**
 * Initialize the localization service.
 */
export function initLocalizationService(service: LocalizationService) {
    return () => service.initService();
}
