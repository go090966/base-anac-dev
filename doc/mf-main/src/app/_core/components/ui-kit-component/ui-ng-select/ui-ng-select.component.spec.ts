import { ComponentFixture, TestBed } from '@angular/core/testing';

import { UiNgSelectComponent } from './ui-ng-select.component';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';
import { ActivatedRoute } from '@angular/router';

describe('UiNgSelectComponent', () => {
  let component: UiNgSelectComponent;
  let fixture: ComponentFixture<UiNgSelectComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiNgSelectComponent ],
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
    fixture = TestBed.createComponent(UiNgSelectComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
