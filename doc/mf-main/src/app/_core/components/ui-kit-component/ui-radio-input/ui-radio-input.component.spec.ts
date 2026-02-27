import { ComponentFixture, TestBed } from '@angular/core/testing';

import { UiRadioInputComponent } from './ui-radio-input.component';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { ActivatedRoute } from '@angular/router';

describe('UiRadioInputComponent', () => {
  let component: UiRadioInputComponent;
  let fixture: ComponentFixture<UiRadioInputComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiRadioInputComponent ],
      imports: [I18nModule],
      providers: [
        {provide: ActivatedRoute,
          useValue: {
            snapshot: { params: { code: '000' } },
          },}
      ]
    })
    .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiRadioInputComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
