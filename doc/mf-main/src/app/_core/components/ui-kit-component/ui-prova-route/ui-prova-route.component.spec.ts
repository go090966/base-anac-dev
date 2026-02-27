import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

import { UiProvaRouteComponent } from './ui-prova-route.component';

describe('ProvaRouteComponent', () => {
  let component: UiProvaRouteComponent;
  let fixture: ComponentFixture<UiProvaRouteComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiProvaRouteComponent],
      imports: [RouterTestingModule, AnacLibUiKitModule, I18nModule, LoggerTestingModule],
    }).compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiProvaRouteComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
