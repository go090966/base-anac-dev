import { ComponentFixture, TestBed } from '@angular/core/testing';

import { UiInputNumericoComponent } from './ui-input-numerico.component';
import { ActivatedRoute } from '@angular/router';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

describe('UiInputNumericoComponent', () => {
  let component: UiInputNumericoComponent;
  let fixture: ComponentFixture<UiInputNumericoComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiInputNumericoComponent ],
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
    fixture = TestBed.createComponent(UiInputNumericoComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
