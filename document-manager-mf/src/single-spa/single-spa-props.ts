import { BehaviorSubject } from 'rxjs';
import { AppProps } from 'single-spa';

export const singleSpaPropsSubject = new BehaviorSubject<AppProps>({} as AppProps);