import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AnacCarouselComponent } from './anac-carousel.component';

describe('AnacCarouselComponent', () => {
  let component: AnacCarouselComponent;
  let fixture: ComponentFixture<AnacCarouselComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [AnacCarouselComponent]
    })
      .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacCarouselComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
