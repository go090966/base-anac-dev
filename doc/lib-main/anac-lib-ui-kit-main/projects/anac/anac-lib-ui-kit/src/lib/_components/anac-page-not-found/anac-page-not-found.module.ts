import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacPageNotFoundComponent } from './anac-page-not-found/anac-page-not-found.component';



@NgModule({
    declarations: [
        AnacPageNotFoundComponent
    ],
    exports: [
        AnacPageNotFoundComponent
    ],
    imports: [
        CommonModule
    ]
})
export class AnacPageNotFoundModule { }
