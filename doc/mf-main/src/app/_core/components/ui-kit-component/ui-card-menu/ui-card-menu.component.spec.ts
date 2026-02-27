import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';

import { UiCardMenuComponent } from './ui-card-menu.component';

describe('UiCardMenuComponent', () => {
  let component: UiCardMenuComponent;
  let fixture: ComponentFixture<UiCardMenuComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiCardMenuComponent ],
      imports: [AnacLibUiKitModule, RouterTestingModule, I18nModule, LoggerTestingModule],
    })
    .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiCardMenuComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
