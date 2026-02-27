import { ComponentFixture, TestBed } from '@angular/core/testing';

import { UiFiltroDinamicoComponent } from './ui-filtro-dinamico.component';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { ActivatedRoute } from '@angular/router';

describe('UiFiltroDinamicoComponent', () => {
  let component: UiFiltroDinamicoComponent;
  let fixture: ComponentFixture<UiFiltroDinamicoComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiFiltroDinamicoComponent ],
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
    fixture = TestBed.createComponent(UiFiltroDinamicoComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
