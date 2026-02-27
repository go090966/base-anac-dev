import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AnacTabFieldsComponent } from './anac-tab-fields.component';

describe('AnacTabFieldsComponent', () => {
  let component: AnacTabFieldsComponent;
  let fixture: ComponentFixture<AnacTabFieldsComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [AnacTabFieldsComponent]
    })
      .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacTabFieldsComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
