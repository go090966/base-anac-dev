import { ComponentFixture, TestBed } from '@angular/core/testing';

import { UiUploadComponent } from './ui-upload.component';
import { ActivatedRoute } from '@angular/router';
import { I18nModule } from 'src/app/_shared/i18n/i18n.module';

describe('UiUploadComponent', () => {
  let component: UiUploadComponent;
  let fixture: ComponentFixture<UiUploadComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ UiUploadComponent ],
      providers: [
        {provide: ActivatedRoute,
          useValue: {
            snapshot: { params: { code: '000' } },
          },}
      ],
      imports: [I18nModule],
    })
    .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(UiUploadComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
