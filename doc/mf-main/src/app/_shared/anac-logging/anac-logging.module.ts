import { CommonModule } from '@angular/common';
import { NgModule } from '@angular/core';
import { LoggerModule, NgxLoggerLevel, TOKEN_LOGGER_RULES_SERVICE, TOKEN_LOGGER_SERVER_SERVICE } from 'ngx-logger';
import { AnacLoggingCustomService } from './anac-logging-custom.service';
import { AnacRulesCustomisedService } from './anac-logging-rules.service';


@NgModule({
  declarations: [],
  imports: [
    CommonModule,
    LoggerModule.forRoot({
      level: NgxLoggerLevel.DEBUG,
      disableConsoleLogging: false,
    },
      {
        serverProvider: {
          provide: TOKEN_LOGGER_SERVER_SERVICE, useClass: AnacLoggingCustomService,
        },
        ruleProvider: {
          provide: TOKEN_LOGGER_RULES_SERVICE, useClass: AnacRulesCustomisedService,
        }
      })
  ], exports: [
    LoggerModule
  ]
})
export class AnacLoggingModule { }
