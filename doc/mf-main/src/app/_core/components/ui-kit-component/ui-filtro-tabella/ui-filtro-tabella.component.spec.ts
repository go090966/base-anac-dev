import { NgSelectModule } from '@ng-select/ng-select';
import { FormsModule } from '@angular/forms';
import { ComponentFixture, TestBed } from '@angular/core/testing';

import { UiFiltroTabellaComponent } from './ui-filtro-tabella.component';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { ActivatedRoute } from '@angular/router';
import { RouterTestingModule } from '@angular/router/testing';

describe('UiFiltroTabellaComponent', () => {
  let component: UiFiltroTabellaComponent;
  let fixture: ComponentFixture<UiFiltroTabellaComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiFiltroTabellaComponent ],
      imports: [I18nModule, FormsModule,NgSelectModule, RouterTestingModule],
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
    fixture = TestBed.createComponent(UiFiltroTabellaComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
