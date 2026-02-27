import { Injectable } from '@angular/core';

@Injectable({
    providedIn: 'root'
})
export class AnacCookieService {

    static cookieAccettazione = 'cookieAccettazione';
    private cookie = false;

    setCookie(cookie: boolean) {
        this.cookie = cookie;
        localStorage.setItem(AnacCookieService.cookieAccettazione, (cookie ? 'true' : 'false'));
    }

    getCookie() {
        return this.cookie;
    }
}
