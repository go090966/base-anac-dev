import { Component, Input, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';

@Component({
  selector: 'lib-anac-page-not-found',
  templateUrl: './anac-page-not-found.component.html',
  styleUrls: ['./anac-page-not-found.component.scss']
})
export class AnacPageNotFoundComponent implements OnInit {

  codePage = '';
  @Input() pageNotFound?: string;
  @Input() backToHomepage?: string;

  constructor(
    private activateRoute: ActivatedRoute,
    private router : Router
  ) { }

  ngOnInit(): void {
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = 'NF' + '.' + val?.code;
    });
  }

  goHome(){
    this.router.navigate(['/home']);
  }

}
