export class AnacOptionTable {
    labelColumns!:
        Array<
            {
                id: string;
                label: string;
                order?: boolean;
                def?: boolean;
                idOrder?: string;
                popover?: string;
            }
        > | Array<AnacHeaderTh> | Array<string>;
    row?: Array<AnacRowTable>;
    pagination?: boolean;
    tableSize?: 'xs' | 'sm' | 'md' | 'lg' | 'xl';
    scrollable = true;
    actions?: boolean;
    borders?: boolean;
    colors?: 'headerDark' | 'tableDark' | 'headerLight' | 'alternate';
    language?: string;
}


export class AnacRowTable {
    values: Array<AnacColumn>;
    actions: Array<AnacTableAction>;
}

export class AnacColumn {
    value: string;
    type?: 'string' | 'number' | 'currency' | 'date' | null;
    tooltipLabel?: string;
    tooltipPlacement: 'left' | 'right' | 'top' | 'bottom';
}

export class AnacTableAction {
    label: string;
    action: any;
}

export class AnacHeaderTh {
    id!: string;
    label!: string;
    order?: boolean;
    def?: boolean;
}
