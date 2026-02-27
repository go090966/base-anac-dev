import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AnacAvatarComponent } from './anac-avatar.component';

describe('AnacAvatarComponent', () => {
  let component: AnacAvatarComponent;
  let fixture: ComponentFixture<AnacAvatarComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [AnacAvatarComponent]
    })
      .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacAvatarComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
