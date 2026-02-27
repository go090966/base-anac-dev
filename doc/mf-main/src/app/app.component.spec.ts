import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { HttpClientTestingModule } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { BrowserTestingModule } from '@angular/platform-browser/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { AppComponent } from './app.component';
import { ContentComponent } from './_core/components/content/content.component';
import { EmptyRouteComponent } from './_core/components/empty-route/empty-route.component';
import { I18nModule } from './_shared/i18n/i18n.module';

describe('AppComponent', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [
        RouterTestingModule,
        BrowserTestingModule,
        HttpClientTestingModule,
        AnacLibUiKitModule,
        I18nModule,
        LoggerTestingModule,
      ],
      declarations: [
        AppComponent,
        EmptyRouteComponent,
        ContentComponent,
      ],
    }).compileComponents();
  });

  it('should create the app', () => {
    const fixture = TestBed.createComponent(AppComponent);
    const app = fixture.componentInstance;
    expect(app).toBeTruthy();
  });
});
