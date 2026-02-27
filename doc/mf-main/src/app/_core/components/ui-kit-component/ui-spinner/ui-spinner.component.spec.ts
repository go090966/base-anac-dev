import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { HttpClientTestingModule } from '@angular/common/http/testing';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';

import { ActivatedRoute } from '@angular/router';
import { UiSpinnerComponent } from './ui-spinner.component';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

describe('UiSpinnerComponent', () => {
  let component: UiSpinnerComponent;
  let fixture: ComponentFixture<UiSpinnerComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiSpinnerComponent],
      imports: [
        AnacLibUiKitModule,
        HttpClientTestingModule,
        LoggerTestingModule,
        I18nModule
      ],
      providers: [
        {
          provide: ActivatedRoute,
          useValue: {
            snapshot: { params: { code: '000' } },
          },
        }
      ]
    }).compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiSpinnerComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
