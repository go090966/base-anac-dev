import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';

import { ActivatedRoute } from '@angular/router';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { UiTooltipComponent } from './ui-tooltip.component';

describe('UiTooltipComponent', () => {
  let component: UiTooltipComponent;
  let fixture: ComponentFixture<UiTooltipComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiTooltipComponent],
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
    fixture = TestBed.createComponent(UiTooltipComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
