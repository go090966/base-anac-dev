import { Injectable, Optional, SkipSelf } from '@angular/core';
import { TranslateService } from '@ngx-translate/core';
import { LocalizationServiceConfig } from './anac-localization-config.service';

/**
 * Class representing the translation service.
 */
@Injectable()
export class LocalizationService {
    // tslint:disable-next-line:variable-name
    private _localeId = ''; // default
    private defaultLang = 'en-EN';

    constructor(
        @Optional() @SkipSelf() private singleton: LocalizationService,
        private config: LocalizationServiceConfig,
        private translateService: TranslateService

    ) {
        if (this.singleton) {
            throw new Error(
                'LocalizationService is already provided by the root module'
            );
        }
        this._localeId = this.config.locale_id;
    }

    /**
     * Initialize the service.
     */
    public initService(): Promise<void> {
        let localeLang = localStorage.getItem('language');
        if (!localeLang) {
            // tslint:disable-next-line:no-console
            console.warn('[LocalizationService] LANG Default not set!');
            localeLang = this._localeId;
            // tslint:disable-next-line:no-console
            console.warn('[LocalizationService] LANG USE Default: ', localeLang);
        }

        this.config.locale_id = localeLang;
        this._localeId = this.config.locale_id;
        return this.useLanguage(this._localeId);
    }

    /**
     * change the selected language
     */
    public useLanguage(lang: string): Promise<void> {
        this.translateService.setDefaultLang(lang);
        return this.translateService
            .use(lang)
            .toPromise()
            .catch(() => {
                console.error('LocalizationService.init failed');
                return this.useLanguage(this.defaultLang);
            });
    }

    /**
     * Gets the instant translated value of a key (or an array of keys).
     */
    public translate(key: string | string[], interpolateParams?: object): string {
        return this.translateService.instant(key, interpolateParams) as string;
    }

    public setLanguage(lang: string) {
        localStorage.setItem('language', lang);
        this.initService();
    }

    public getLang() {
        return this._localeId;
    }

}
