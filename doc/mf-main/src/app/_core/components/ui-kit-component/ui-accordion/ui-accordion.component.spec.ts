import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AnacLibUiKitModule } from '@anacnpm/anac-lib-ui-kit';
import { ActivatedRoute } from '@angular/router';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { UiAccordionComponent } from './ui-accordion.component';

describe('UiAccordionComponent', () => {
  let component: UiAccordionComponent;
  let fixture: ComponentFixture<UiAccordionComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [UiAccordionComponent],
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
    fixture = TestBed.createComponent(UiAccordionComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
