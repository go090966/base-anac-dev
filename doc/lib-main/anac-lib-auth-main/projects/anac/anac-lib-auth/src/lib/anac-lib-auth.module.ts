import { CommonModule } from '@angular/common';
import { NgModule } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CookieService } from 'ngx-cookie-service';
import { AuthGuard } from './_services/guard/anac-auth-service.guard';

@NgModule({
  declarations: [],
  imports: [
    CommonModule,
    FormsModule
  ],
  exports: [

  ],
  providers: [
    AuthGuard,
    CookieService,
  ]
})
export class AnacLibAuthModule {
}
