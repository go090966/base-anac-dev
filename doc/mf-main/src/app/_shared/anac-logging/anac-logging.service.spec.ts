import { TestBed } from '@angular/core/testing';
import { LoggerModule, NgxLoggerLevel } from 'ngx-logger';
import { LoggerTestingModule } from 'ngx-logger/testing';
import { AnacLoggingService } from './anac-logging.service';

describe('AnacLoggingService', () => {
  let service: AnacLoggingService;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports:[
        LoggerTestingModule,
        LoggerModule.forRoot({
          level: NgxLoggerLevel.DEBUG,
          disableConsoleLogging: false
        })
      ]
    });
    service = TestBed.inject(AnacLoggingService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
