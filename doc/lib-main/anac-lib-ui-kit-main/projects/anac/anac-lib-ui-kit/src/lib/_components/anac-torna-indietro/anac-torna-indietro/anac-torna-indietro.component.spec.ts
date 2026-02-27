import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AnacTornaIndietroComponent } from './anac-torna-indietro.component';

describe('AnacTornaIndietroComponent', () => {
  let component: AnacTornaIndietroComponent;
  let fixture: ComponentFixture<AnacTornaIndietroComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ AnacTornaIndietroComponent ]
    })
    .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacTornaIndietroComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
