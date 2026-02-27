import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

import { ActivatedRoute } from '@angular/router';
import { UiGoUpButtonComponent } from './ui-go-up-button.component';

describe('UiGoUpButtonComponent', () => {
  let component: UiGoUpButtonComponent;
  let fixture: ComponentFixture<UiGoUpButtonComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiGoUpButtonComponent],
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
    fixture = TestBed.createComponent(UiGoUpButtonComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
