import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { I18nModule } from './../../../_shared/i18n/i18n.module';

import { HttpClientTestingModule } from '@angular/common/http/testing';
import { ActivatedRoute } from '@angular/router';
import { RouterTestingModule } from '@angular/router/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { AnacDettaglioConfigurazioneComponent } from './anac-dettaglio-configurazione.component';
import { AnacAuthService } from 'src/app/_shared/_auth/anac-auth.service';

describe('DettaglioConfigurazioneComponent', () => {
  let component: AnacDettaglioConfigurazioneComponent;
  let fixture: ComponentFixture<AnacDettaglioConfigurazioneComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [AnacDettaglioConfigurazioneComponent],
      imports: [
        AnacLibUiKitModule,
        I18nModule,
        HttpClientTestingModule,
        RouterTestingModule,
        LoggerTestingModule,
      ],
      providers: [
        {
          provide: ActivatedRoute,
          useValue: {
            snapshot: { params: { code: '000' } },
          },
        },
      ],
    }).compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacDettaglioConfigurazioneComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
