import { ComponentFixture, TestBed } from '@angular/core/testing';

import { UiEsempioFormComponent } from './ui-esempio-form.component';
import { ActivatedRoute } from '@angular/router';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { RouterTestingModule } from '@angular/router/testing';

describe('UiEsempioFormComponent', () => {
  let component: UiEsempioFormComponent;
  let fixture: ComponentFixture<UiEsempioFormComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiEsempioFormComponent ],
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
    fixture = TestBed.createComponent(UiEsempioFormComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
