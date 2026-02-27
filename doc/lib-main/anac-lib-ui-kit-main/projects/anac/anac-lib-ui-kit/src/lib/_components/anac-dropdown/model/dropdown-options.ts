import { ActionOptions } from './action-options';
export class DropdownOptions {
    button?: boolean;
    dotsMenu?: boolean;
    color?: 'primary' | 'secondary' | 'danger';
    droptype?: 'up' | 'right' | 'left';  // di default down
    azioni?: Array<ActionOptions>;
    fw?: boolean;
}
