import { ComponentFixture, TestBed } from '@angular/core/testing';
import { NgbModule } from '@ng-bootstrap/ng-bootstrap';
import { AnacPaginationModule } from '../../anac-pagination/anac-pagination.module';

import { TranslateFakeLoader, TranslateLoader, TranslateModule, TranslateService } from '@ngx-translate/core';
import { AnacTableComponent } from './anac-table.component';
import { CommonModule } from '@angular/common';
import { LocalizationService, LocalizationServiceConfig } from '@anacnpm/anac-lib-language';

describe('AnacTableComponent', () => {
  let component: AnacTableComponent;
  let fixture: ComponentFixture<AnacTableComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [
        AnacPaginationModule,
        NgbModule,
        CommonModule,
        TranslateModule.forRoot({
          loader: {
            provide: TranslateLoader,
            useClass: TranslateFakeLoader
          }
        })
      ],
      declarations: [AnacTableComponent],
      providers: [
        LocalizationService,
        LocalizationServiceConfig
      ]
    })
      .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacTableComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
