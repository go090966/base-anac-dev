import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AnacPageNotFoundComponent } from './anac-page-not-found.component';
import { RouterTestingModule } from '@angular/router/testing';

describe('AnacPageNotFoundComponent', () => {
  let component: AnacPageNotFoundComponent;
  let fixture: ComponentFixture<AnacPageNotFoundComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [RouterTestingModule],
      declarations: [ AnacPageNotFoundComponent ]
    })
    .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacPageNotFoundComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
