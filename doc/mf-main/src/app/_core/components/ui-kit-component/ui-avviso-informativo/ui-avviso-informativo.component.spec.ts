import { ComponentFixture, TestBed } from '@angular/core/testing';

import { UiAvvisoInformativoComponent } from './ui-avviso-informativo.component';
import { ActivatedRoute } from '@angular/router';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

describe('UiAvvisoInformativoComponent', () => {
  let component: UiAvvisoInformativoComponent;
  let fixture: ComponentFixture<UiAvvisoInformativoComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiAvvisoInformativoComponent ],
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
    fixture = TestBed.createComponent(UiAvvisoInformativoComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
