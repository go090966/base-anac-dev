import { TestBed } from '@angular/core/testing';

import { AuthEventBusService } from './auth-event-bus.service';

describe('AuthEventBusService', () => {
  beforeEach(() => TestBed.configureTestingModule({}));

  it('should be created', () => {
    const service: AuthEventBusService = TestBed.get(AuthEventBusService);
    expect(service).toBeTruthy();
  });
});
