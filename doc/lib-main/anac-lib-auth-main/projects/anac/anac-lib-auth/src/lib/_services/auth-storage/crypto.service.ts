import { Injectable } from '@angular/core';
import * as CryptoJS from 'crypto-js';

@Injectable({
  providedIn: 'root'
})
export class CryptoService {

  constructor() { }
  cryptPass = 'IAMCryptoAnac2022sec!';


  encryptUsingAES256(request, config): string {
    if (config?.IAM?.TEST === true) {
      return request;
    }
    const result = CryptoJS.AES.encrypt(JSON.stringify(request), this.cryptPass)?.toString();
    return result;

  }
  decryptUsingAES256(encrypted, config): string {
    if (!encrypted) {
      return '';
    }
    if (config?.IAM?.TEST === true) {
      return encrypted;
    }
    const bytes = CryptoJS.AES.decrypt(encrypted, this.cryptPass);
    const decryptedData = JSON.parse(bytes?.toString(CryptoJS.enc.Utf8));
    return decryptedData;
  }
}
