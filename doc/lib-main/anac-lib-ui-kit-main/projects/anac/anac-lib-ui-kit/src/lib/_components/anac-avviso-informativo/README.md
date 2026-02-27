# Avviso informativo

Componente avviso informativo che consente la visualizzazione di un avviso e cliccando sulla 'x' e' possibile minimizzare l'avviso lasciando visibile in questo modo solo l'icona.
Dopo la minimizzazione, l'icona sarà cliccabile per consentire all'utente di visualizzare l'avviso nella sua dimensione originaria.

## Utilizzo

    <lib-anac-avviso-informativo [titoloAlert]="titolo" [avvisoInformativo]="avvisoInformativo" ></lib-anac-avviso-informativo>

## Implementazione

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verra' generato randomicamente

    @Input() avvisoInformativo?: AvvisoInformativoModel --> campo opzionale che contiene tutti i dettagli dell'avviso; 

    @Input() titoloAlert?: string; --> testo visualizzato sull'alert, utile per la traduzione, e se non impostato e' 'Avviso Informativo';

    AvvisoInformativoModel { 
      disabilita?: boolean;  --> (campo opzionale) True se si vuole disabilitare la visualizzazione dell'avviso;
      dataInizio?: string;   --> (campo opzionale) data inizio dell'avviso mostrata sotto il titoloAlert;
      dataFine?: string;     --> (campo opzionale) data fine dell'avviso utile per disabilitare l'avviso quando la si supera;
      titolo?: string;       --> (campo opzionale) titolo dell'avviso;
      testo?: string;        --> (campo opzionale) testo dell'avviso;
      lingua?: string;       --> (campo opzionale) lingua utilizzata per la visualizzazione della data, se non assegnata, viene impostata in italiano; 
    }

