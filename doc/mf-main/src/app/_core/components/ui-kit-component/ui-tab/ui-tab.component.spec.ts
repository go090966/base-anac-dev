import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';

import { ActivatedRoute } from '@angular/router';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { UiTabComponent } from './ui-tab.component';

describe('UiTabComponent', () => {
  let component: UiTabComponent;
  let fixture: ComponentFixture<UiTabComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiTabComponent],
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
    fixture = TestBed.createComponent(UiTabComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
