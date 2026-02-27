import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

import { ActivatedRoute } from '@angular/router';
import { UiPopoverComponent } from './ui-popover.component';

describe('UiPopoverComponent', () => {
  let component: UiPopoverComponent;
  let fixture: ComponentFixture<UiPopoverComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiPopoverComponent],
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
    fixture = TestBed.createComponent(UiPopoverComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
