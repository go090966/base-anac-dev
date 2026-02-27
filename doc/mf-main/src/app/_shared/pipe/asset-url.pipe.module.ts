import { CommonModule } from '@angular/common';
import { HttpClientModule } from '@angular/common/http';
import { NgModule } from '@angular/core';
import { AssetUrlPipe } from './asset-url.pipe';



@NgModule({
  declarations: [
    AssetUrlPipe,
  ],
  imports: [
    CommonModule,
    HttpClientModule,
  ],
  exports: [
    AssetUrlPipe,
  ],

})
export class AssetUrlPipeModule { }
