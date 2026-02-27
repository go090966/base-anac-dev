import { Component, OnDestroy, OnInit } from '@angular/core';
import { Subscription } from 'rxjs';
import { LoaderState } from '../model/loader';
import { LoaderService } from '../service/loader.service';

@Component({
  selector: 'anac-app-loader',
  templateUrl: './anac-loader.component.html',
  styleUrls: ['./anac-loader.component.scss']
})
export class AnacLoaderComponent implements OnInit, OnDestroy {

  show = false;
  private subscription: Subscription;
  constructor(private loaderService: LoaderService) { }

  ngOnInit() {
    this.subscription = this.loaderService.loaderState
      .subscribe((state: LoaderState) => {
        this.show = state.show;
      });
  }

  ngOnDestroy() {
    this.subscription?.unsubscribe();
  }

}
