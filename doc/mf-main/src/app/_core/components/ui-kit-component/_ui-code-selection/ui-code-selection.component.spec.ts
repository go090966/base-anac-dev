import { LoggerTestingModule } from 'ngx-logger/testing';
import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

import { UiCodeSelectionComponent } from './ui-code-selection.component';

describe('UiCodeSelectionComponent', () => {
  let component: UiCodeSelectionComponent;
  let fixture: ComponentFixture<UiCodeSelectionComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiCodeSelectionComponent],
      imports: [AnacLibUiKitModule, I18nModule, LoggerTestingModule],
    }).compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiCodeSelectionComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
