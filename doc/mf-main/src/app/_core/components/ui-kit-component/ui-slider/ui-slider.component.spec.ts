import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';

import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { UiSliderComponent } from './ui-slider.component';

describe('UiSliderComponent', () => {
  let component: UiSliderComponent;
  let fixture: ComponentFixture<UiSliderComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiSliderComponent],
      imports: [AnacLibUiKitModule, RouterTestingModule, I18nModule, LoggerTestingModule],
    }).compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiSliderComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
