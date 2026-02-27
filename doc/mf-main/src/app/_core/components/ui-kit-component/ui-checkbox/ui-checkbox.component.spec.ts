import { ComponentFixture, TestBed } from '@angular/core/testing';

import { UiCheckboxComponent } from './ui-checkbox.component';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { ActivatedRoute } from '@angular/router';

describe('UiCheckboxComponent', () => {
  let component: UiCheckboxComponent;
  let fixture: ComponentFixture<UiCheckboxComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiCheckboxComponent ],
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
    fixture = TestBed.createComponent(UiCheckboxComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
