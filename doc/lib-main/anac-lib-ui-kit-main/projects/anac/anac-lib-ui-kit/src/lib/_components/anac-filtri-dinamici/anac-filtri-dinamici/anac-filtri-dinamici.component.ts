import { Component, ElementRef, HostListener, Input, OnInit, ViewChild } from '@angular/core';
import { UtilityService } from '../../../_services/utility.service';

@Component({
  selector: 'lib-anac-filtri-dinamici',
  templateUrl: './anac-filtri-dinamici.component.html',
  styleUrls: ['./anac-filtri-dinamici.component.scss']
})
export class AnacFiltriDinamiciComponent implements OnInit {

  @Input() filtro;
  @Input() id = this.utilityService.randomNumber();

  hideFilter = false;
  @ViewChild('filterElement') filterElement!: ElementRef;
  @ViewChild('filterImage') filterImage!: ElementRef;

  constructor(
    private utilityService: UtilityService,
  ) {
    this.filterSection();
  }

  ngOnInit(): void {
    this.filtro = this.filtro ? this.filtro : 'Filtri';
  }

  @HostListener('window:resize', ['$event']) onResize(event: any) {
    this.filterSection();
  }

  filterSection() {
    const offset = window.innerWidth;
    if (offset >= 991 && this.hideFilter) {
      this.filterImage?.nativeElement?.classList?.remove('clickable');
      this.hideFilter = false;
      this.animation();
    } else {
      this.filterImage?.nativeElement?.classList?.add('clickable');
    }
  }

  animation() {

    const offset = window.innerWidth;
    if (offset >= 991) {
      this.hideFilter = false;
      this.filterElement?.nativeElement?.classList?.remove('hiddenSectionFilter');
      return;
    }

    if (this.hideFilter) {
      this.hideFilter = !this.hideFilter;
      this.filterElement?.nativeElement?.classList?.remove('hiddenSectionFilter');
    } else {
      this.hideFilter = !this.hideFilter;
      this.filterElement?.nativeElement?.classList?.add('hiddenSectionFilter');
    }
  }

}
