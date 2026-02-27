export class AnacCardOptions {
    functionCard?: any;
    infoRoute?: string;
    background?: 'primary' | 'secondary';
    date?: string;
    category?: string;
    signature?: string;
    tag?: string;
    iconLink?: string;
    iconName?: string;
    readMoreLabel?: string;
    footerTag?: [FooterTag];
    footerTarget?: [FooterTarget];
}

export class FooterTag{
    tagType?: string; // Anticorruzione(AC) Contratti pubblici(CP) Trasparenza(TS)
    tagName?: string;
    image?: string;
}

export class FooterTarget{
    targetType?: 'CIT' | 'IMP' | 'PA'; // Ciattdino(CIT) Impresa(IMP) Pubblica Amministrazione(PA)
    targetName?: string;
}
