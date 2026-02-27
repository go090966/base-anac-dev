import { ComponentFixture, TestBed } from '@angular/core/testing';

import { AnacFiltriDinamiciComponent } from './anac-filtri-dinamici.component';

describe('AnacFiltriDinamiciComponent', () => {
  let component: AnacFiltriDinamiciComponent;
  let fixture: ComponentFixture<AnacFiltriDinamiciComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [ AnacFiltriDinamiciComponent ]
    })
    .compileComponents();
  });

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacFiltriDinamiciComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
