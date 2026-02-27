export enum CONSTANTS {
    MF_UUID = '@anac/document-manager',
    PATH_HOME = 'documenti',
    CODE_APP = 'DM',
    MF_KEYNAME = 'MFName',
    MF_VALUENAME = 'Document Manager',
}

export const CATEGORIE = [
    { value: 'DISPOSIZIONI_GENERALI', label: 'Disposizioni generali (Art. 10, 12)' },
    { value: 'ORGANIZZAZIONE', label: 'Organizzazione (Art. 13, 14)' },
    { value: 'CONSULENTI_COLLABORATORI', label: 'Consulenti e collaboratori (Art. 15)' },
    { value: 'PERSONALE', label: 'Personale (Art. 16-20)' },
    { value: 'BANDI_CONCORSO', label: 'Bandi di concorso (Art. 19)' },
    { value: 'PERFORMANCE', label: 'Performance (Art. 20)' },
    { value: 'ENTI_CONTROLLATI', label: 'Enti controllati (Art. 22)' },
    { value: 'ATTIVITA_PROCEDIMENTI', label: 'Attività e procedimenti (Art. 24, 35)' },
    { value: 'PROVVEDIMENTI', label: 'Provvedimenti (Art. 23)' },
    { value: 'BANDI_GARA_CONTRATTI', label: 'Bandi di gara e contratti (Art. 37)' },
    { value: 'SOVVENZIONI', label: 'Sovvenzioni, contributi, sussidi (Art. 26, 27)' },
    { value: 'BILANCI', label: 'Bilanci (Art. 29)' },
    { value: 'BENI_IMMOBILI', label: 'Beni immobili e gestione patrimonio (Art. 30)' },
    { value: 'ALTRI_CONTENUTI', label: 'Altri contenuti (Art. 10)' }
];

export const STATI = [
    { value: 'BOZZA', label: 'Bozza', classe: 'dm-badge-bozza' },
    { value: 'IN_REVISIONE', label: 'In Revisione', classe: 'dm-badge-revisione' },
    { value: 'PUBBLICATO', label: 'Pubblicato', classe: 'dm-badge-pubblicato' }
];