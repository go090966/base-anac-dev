import { ComponentFixture, TestBed } from '@angular/core/testing';

import { TranslateFakeLoader, TranslateLoader, TranslateModule, TranslateService } from '@ngx-translate/core';
import { AnacAvvisoInformativoComponent } from './anac-avviso-informativo.component';
import { CommonModule } from '@angular/common';
import { LocalizationService, LocalizationServiceConfig } from '@anacnpm/anac-lib-language';

describe('AnacAvvisoInformativoComponent', () => {
  let component: AnacAvvisoInformativoComponent;
  let fixture: ComponentFixture<AnacAvvisoInformativoComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [AnacAvvisoInformativoComponent],
      imports: [
        CommonModule,
        TranslateModule.forRoot({
          loader: {
            provide: TranslateLoader,
            useClass: TranslateFakeLoader
          }
        })
      ],
      providers: [
        LocalizationService,
        LocalizationServiceConfig
      ]
    })
      .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacAvvisoInformativoComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
