
export class Config {
  test: boolean;
  logs: boolean;
  project: string;
  isProd: boolean;
  ambiente: string;
  logging: any;
  backendAPI: any;

  constructor() {
    this.test = false;
    this.logs = false;
    this.project = '';
    this.isProd = false;
    this.ambiente = '';
    this.logging = {};
    this.backendAPI = {};
  }
}
