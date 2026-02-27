export class IamConfig {
    KEYCLOAK_URL: string;
    KEYCLOAK_REALM: string;
    KEYCLOAK_CLIENT_ID: string;

    constructor() {
        this.KEYCLOAK_URL = 'http://localhost:8080';
        this.KEYCLOAK_REALM = 'master';
        this.KEYCLOAK_CLIENT_ID = 'frontend';
    }
}
