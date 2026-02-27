import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';

import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { UiChipComponent } from './ui-chip.component';

describe('UiChipComponent', () => {
  let component: UiChipComponent;
  let fixture: ComponentFixture<UiChipComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiChipComponent],
      imports: [AnacLibUiKitModule, RouterTestingModule, I18nModule, LoggerTestingModule],
    }).compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiChipComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
