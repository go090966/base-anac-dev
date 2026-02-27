import { User } from './user';

export class AuthData {
    id: string;
    authenticated: boolean;
    token: string;
    user = new User();
    roles = [];

}

