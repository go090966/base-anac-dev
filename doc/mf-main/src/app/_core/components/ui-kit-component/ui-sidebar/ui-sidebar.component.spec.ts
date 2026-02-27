import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

import { UiSidebarComponent } from './ui-sidebar.component';

describe('UiSidebarComponent', () => {
  let component: UiSidebarComponent;
  let fixture: ComponentFixture<UiSidebarComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiSidebarComponent],
      imports: [AnacLibUiKitModule, I18nModule, RouterTestingModule, LoggerTestingModule],
    }).compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiSidebarComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
