import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { ActivatedRoute } from '@angular/router';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

import { UiTornaIndietroComponent } from './ui-torna-indietro.component';

describe('UiTornaIndietroComponent', () => {
  let component: UiTornaIndietroComponent;
  let fixture: ComponentFixture<UiTornaIndietroComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiTornaIndietroComponent ],
      imports: [AnacLibUiKitModule, I18nModule],
      providers: [
        {
          provide: ActivatedRoute,
          useValue: {
            snapshot: { params: { code: '000' } },
          },
        }
      ]
    })
    .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiTornaIndietroComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
