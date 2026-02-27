export enum AnacFormioConstants {

    DATA_FORMAT = 'DD/MM/YYYY',

}

export enum AnacFormioErrorCode {
    INVALID_DATA_FORM = '-2001'
}

export class AnacFormIOError {
    static erroriFormIO = new Map([
        [AnacFormioErrorCode.INVALID_DATA_FORM, 'Il form selezionato risulta avere una data di validità scaduta.'],
    ]);
}
