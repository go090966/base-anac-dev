import { LocalizationService, LocalizationServiceConfig } from '@anacnpm/anac-lib-language';
import { HttpClientTestingModule } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { TranslateService } from '@ngx-translate/core';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { I18nModule } from '../i18n/i18n.module';
import { AnacAuthService } from './anac-auth.service';

describe('AnacAuthService', () => {
  let service: AnacAuthService;

  beforeEach(() => {
    TestBed.configureTestingModule({

      providers: [LocalizationService, LocalizationServiceConfig, TranslateService],
      imports: [
        HttpClientTestingModule,
        RouterTestingModule,
        LoggerTestingModule,
        I18nModule,
      ],

    });
    service = TestBed.inject(AnacAuthService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
