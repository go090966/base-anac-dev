import { ComponentFixture, TestBed } from '@angular/core/testing';
import { NgbModule } from '@ng-bootstrap/ng-bootstrap';

import { AnacPopoverInfoComponent } from './anac-popover-info.component';

describe('AnacPopoverInfoComponent', () => {
  let component: AnacPopoverInfoComponent;
  let fixture: ComponentFixture<AnacPopoverInfoComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [NgbModule],
      declarations: [AnacPopoverInfoComponent]
    })
      .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacPopoverInfoComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
