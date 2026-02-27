import { Component, ElementRef, Input, AfterViewInit } from '@angular/core';

@Component({
  selector: 'lib-anac-tab-fields',
  templateUrl: './anac-tab-fields.component.html',
  styleUrls: ['./anac-tab-fields.component.scss']
})
export class AnacTabFieldsComponent implements AfterViewInit {

  @Input() id: string;
  @Input() active?: boolean;

  constructor(
    private el: ElementRef
  ) {
  }
  ngAfterViewInit(): void {
    const element = this.el.nativeElement;
    element.id = 'content_' + this.id;
    element.classList.add('tab-pane');
    element.classList.add('fade');
    element.classList.add('p-3');
    if (this.active) {
      element.classList.add('active');
      element.classList.add('show');
    }
    element.setAttribute('aria-labelledby', 'content_' + this.id);
    element.setAttribute('role', 'tabpanel');
  }


}
