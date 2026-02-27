import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

import { UiCookieComponent } from './ui-cookie.component';
import { ActivatedRoute } from '@angular/router';

describe('UiCookieComponent', () => {
  let component: UiCookieComponent;
  let fixture: ComponentFixture<UiCookieComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiCookieComponent],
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
    fixture = TestBed.createComponent(UiCookieComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
