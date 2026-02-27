import { ComponentFixture, TestBed } from '@angular/core/testing';

import { UiEsempioTabellaComponent } from './ui-esempio-tabella.component';
import { ActivatedRoute } from '@angular/router';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { RouterTestingModule } from '@angular/router/testing';

describe('UiEsempioTabellaComponent', () => {
  let component: UiEsempioTabellaComponent;
  let fixture: ComponentFixture<UiEsempioTabellaComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiEsempioTabellaComponent ],
      imports: [I18nModule, RouterTestingModule],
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
    fixture = TestBed.createComponent(UiEsempioTabellaComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
