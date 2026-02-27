import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { registerLocaleData } from '@angular/common';
import localeIt from '@angular/common/locales/it';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { UiTableComponent } from './ui-table.component';
registerLocaleData(localeIt, 'it');
describe('UiTableComponent', () => {
  let component: UiTableComponent;
  let fixture: ComponentFixture<UiTableComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiTableComponent],
      imports: [RouterTestingModule, AnacLibUiKitModule, I18nModule, LoggerTestingModule],
    }).compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiTableComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
