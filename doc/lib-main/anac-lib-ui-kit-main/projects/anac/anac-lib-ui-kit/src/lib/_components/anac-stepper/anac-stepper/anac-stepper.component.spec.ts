import { ComponentFixture, TestBed } from '@angular/core/testing';
import { AnacButtonModule } from '../../anac-button/anac-button.module';

import { AnacStepperComponent } from './anac-stepper.component';

describe('AnacStepperComponent', () => {
  let component: AnacStepperComponent;
  let fixture: ComponentFixture<AnacStepperComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [AnacButtonModule],
      declarations: [AnacStepperComponent]
    })
      .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacStepperComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
