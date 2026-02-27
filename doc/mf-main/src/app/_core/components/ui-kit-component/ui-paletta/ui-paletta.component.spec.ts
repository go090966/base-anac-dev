import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

import { ActivatedRoute } from '@angular/router';
import { UiPalettaComponent } from './ui-paletta.component';

describe('UiPalettaComponent', () => {
  let component: UiPalettaComponent;
  let fixture: ComponentFixture<UiPalettaComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiPalettaComponent],
      imports: [AnacLibUiKitModule, I18nModule, LoggerTestingModule],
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
    fixture = TestBed.createComponent(UiPalettaComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
