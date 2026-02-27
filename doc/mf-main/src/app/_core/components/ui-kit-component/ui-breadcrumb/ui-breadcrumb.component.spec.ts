import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

import { UiBreadcrumbComponent } from './ui-breadcrumb.component';

describe('UiBreadcrumbComponent', () => {
  let component: UiBreadcrumbComponent;
  let fixture: ComponentFixture<UiBreadcrumbComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiBreadcrumbComponent],
      imports: [RouterTestingModule, AnacLibUiKitModule, I18nModule, LoggerTestingModule],
    }).compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiBreadcrumbComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
