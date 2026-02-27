

export class AnacOrdinamentoService {

  headers = new Map();
  setOrderInit(headers: any) {

    this.headers = new Map();
    if (headers?.length) {
      headers.forEach((h, i) => {
        if (h.def) {
          this.headers.set(h?.label, 'desc');
        } else {
          this.headers.set(h?.label, '');
        }
      });
    }
  }

  getOrder(h: any) {
    return this.headers.get(h?.label);
  }

  setOrder(h) {
    this.headers.forEach((value: string, key: string) => {
      if (key !== h?.label) {
        this.headers.set(key, '');
      }
      if (key === h?.label) {
        const prev = value;
        if (prev === 'asc') {
          this.headers.set(key, 'desc');
        }
        if (prev === 'desc') {
          this.headers.set(key, 'asc');
        } else {
          this.headers.set(key, 'desc');
        }
      }
    });
  }
}
