import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AnacTabComponent } from './anac-tab.component';

describe('AnacTabComponent', () => {
  let component: AnacTabComponent;
  let fixture: ComponentFixture<AnacTabComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [AnacTabComponent]
    })
      .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacTabComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
