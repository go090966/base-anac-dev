import { LoggerTestingModule } from 'ngx-logger/testing';
import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { FormsModule } from '@angular/forms';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

import { UiFormComponent } from './ui-form.component';
import { ActivatedRoute } from '@angular/router';
import { RouterTestingModule } from '@angular/router/testing';

describe('UiFormComponent', () => {
  let component: UiFormComponent;
  let fixture: ComponentFixture<UiFormComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiFormComponent],
      imports: [AnacLibUiKitModule, FormsModule, I18nModule, LoggerTestingModule, RouterTestingModule],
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
    fixture = TestBed.createComponent(UiFormComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
