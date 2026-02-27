
export class AnacOptionSidebar {
    fields: Array<SidebarField>;
}

export class SidebarField {
    fields: Array<SidebarField>;
    label: string;
    routerLink: string;
    queryParam: any;
    disabled: boolean;
}
