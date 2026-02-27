import { ComponentFixture, TestBed, waitForAsync } from '@angular/core/testing';

import { HttpClientTestingModule } from '@angular/common/http/testing';
import { RouterTestingModule } from '@angular/router/testing';
import { DynamicBreadcrumbComponent } from './dynamic-breadcrumb.component';

describe('DynamicBreadcrumbComponent', () => {
  let component: DynamicBreadcrumbComponent;
  let fixture: ComponentFixture<DynamicBreadcrumbComponent>;

  beforeEach(
    waitForAsync(() => {
      TestBed.configureTestingModule({
        declarations: [DynamicBreadcrumbComponent],
        imports: [HttpClientTestingModule, RouterTestingModule],
        providers: []
      }).compileComponents();
    })
  );

  beforeEach(() => {
    fixture = TestBed.createComponent(DynamicBreadcrumbComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
