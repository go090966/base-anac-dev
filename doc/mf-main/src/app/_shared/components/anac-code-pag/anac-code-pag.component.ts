import { Component, Input } from '@angular/core';

@Component({
  selector: 'anac-code-pag',
  templateUrl: './anac-code-pag.component.html',
  styleUrls: ['./anac-code-pag.component.scss']
})
export class AnacCodePagComponent {
  @Input() codePage = '';
}
