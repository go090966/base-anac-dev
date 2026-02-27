import { HttpClientTestingModule } from '@angular/common/http/testing';
import { ComponentFixture, TestBed, waitForAsync } from '@angular/core/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { AnacSidebarComponent } from './anac-sidebar.component';

describe('AnacSidebarComponent', () => {
  let component: AnacSidebarComponent;
  let fixture: ComponentFixture<AnacSidebarComponent>;


  beforeEach(
    waitForAsync(() => {
      TestBed.configureTestingModule({
        declarations: [AnacSidebarComponent],
        imports: [HttpClientTestingModule, RouterTestingModule],
        providers: []
      }).compileComponents();
    })
  );

  beforeEach(() => {
    fixture = TestBed.createComponent(AnacSidebarComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
