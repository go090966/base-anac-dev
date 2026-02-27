import { HttpInterceptorFn } from '@angular/common/http';
import { environment } from '@env/environment';

export const apiInterceptor: HttpInterceptorFn = (req, next) => {
  // Le chiamate che iniziano con /api vanno al backend
  if (req.url.startsWith('/api')) {
    return next(req);
  }
  return next(req);
};
