import {
  AfterViewInit, Component,
  EventEmitter,
  Input,
  OnInit,
  Output,
  ViewChild
} from '@angular/core';
import { NgbPagination } from '@ng-bootstrap/ng-bootstrap';
import { UtilityService } from '../../../_services/utility.service';
import { AnacOptionPagination } from '../model/anac-option-pagination';

@Component({
  selector: 'lib-anac-pagination',
  templateUrl: './anac-pagination.component.html',
  styleUrls: ['./anac-pagination.component.scss'],
})
export class AnacPaginationComponent implements OnInit, AfterViewInit {
  @ViewChild('pagination', { static: false }) pagination: NgbPagination;
  @Input() option = new AnacOptionPagination();
  @Output() pageChange = new EventEmitter<AnacOptionPagination>();
  @Input() id = this.utilityService.randomNumber();
  constructor(private utilityService: UtilityService) { }

  ngOnInit(): void {
    if (!this.option.numOfPageSize) {
      this.option.numOfPageSize = [5, 10, 20];
    }
    this.option.pageSize = this.option.numOfPageSize[0];
  }

  ngAfterViewInit(): void {
    const pageItem = document.getElementsByClassName('page-item disabled');
    if (pageItem && pageItem?.length > 0) {
      // tslint:disable-next-line:prefer-for-of
      for (let i = 0; i < pageItem?.length; i++) {
        const children = pageItem[i].children;
        if (children && children.length) {
          children[0].setAttribute('role', 'link');
        }
      }
    }
    const ngInputDiv = document.getElementsByClassName('ng-input');
    if (ngInputDiv && ngInputDiv?.length > 0) {
      // tslint:disable-next-line:prefer-for-of
      for (let i = 0; i < ngInputDiv?.length; i++) {
        ngInputDiv[i].setAttribute('aria-label', 'Campo di input');
      }
    }
  }

  changePageNumber(pagination) {
    this.option.page = pagination?.page;
    this.pageChange.emit(this.option);
  }

  changePageSize() {
    this.option.page = 1;
    this.pageChange.emit(this.option);
  }

  getNum(): string {
    const numPage = this.option.page;
    const size = this.option.pageSize;

    const firstV = (numPage - 1) * size + 1;
    const secondV = size * numPage;
    return firstV + ' - ' + secondV;
  }
}
