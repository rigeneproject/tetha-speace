# Valutazione della revisione esterna

La revisione si riferiva alla versione pubblicata fino alla fase 22. La fase 23 esisteva già all’avvio di WSNE-24. Le osservazioni sono state verificate rispetto alla versione pertinente. L’allegato originale resta fuori dall’archivio.

## Riscontri quantitativi

Il programma [verifica_allegato.py](verifica_allegato.py) legge i [cicli di WSNE-22](../SPEACE-WSNE-22/cicli.csv) e raggruppa le misure per seme, ambiente e strategia. Su 2.220 cicli, 106 hanno differenza nulla nel contatore. La mediana delle durate è 188,71 ms. Il rapporto tra somma dei joule e somma dei secondi per strategia va da 21,8959 a 22,7884 W. Sulle 60 sequenze complete la correlazione di Pearson fra energia e tempo è 0,95168. La forte dipendenza dal tempo è confermata. La frequenza di aggiornamento del sensore non è identificabile con precisione dai soli dati. Una lettura invariata non dimostra consumo nullo.

Un test bilaterale a inversione di segno su cinque coppie non nulle ha un minimo teorico pari a 2/32 = 0,0625. Su dieci si scende a 2/1024. Gli intervalli bootstrap delle prove passate erano descrittivi. Una loro eventuale sottocopertura andrebbe verificata rispetto a un modello di campionamento. Nella fase 24 l’unità rimane il seme dopo la media dei due flussi. Il test esatto presuppone che i segni siano scambiabili sotto l’ipotesi nulla. Più osservazioni per seme non aumentano il numero di coppie indipendenti.

## Come cambia il lavoro

| Osservazione | Verifica e risposta |
|---|---|
| 1 · Fine riga | La radice dell’archivio pubblicato mancava di .gitattributes. Il clone può convertire i file in base alle impostazioni Git. Ora la regola * -text preserva i byte. |
| 2 · Data del protocollo | Esistevano commit locali separati, per esempio 6d520b1 prima di WSNE-23, ma l’esportazione GitHub accorpava protocollo e risultati. Il [commit pubblico 793731f](https://github.com/rigeneproject/tetha-speace/commit/793731fe8b52a334ce0e5b22b175f015eda06dae) precede la raccolta 24 e contiene solo il piano e la regola Git. |
| 3 · Collegamenti e nome | I collegamenti delle fasi 01 e 06 sono stati reindirizzati ai file del progetto di origine con revisione fissata. Il nome del repository e le impostazioni del proprietario sono rimasti invariati. |
| 4 · Consumo | I passi Adam diventano il costo primario. Si riportano separatamente tempo, joule lordi, potenza, stima al netto del fondo sulla sequenza e un confronto temporale CPU. Il consumo di fondo non è costante. |
| 5 · Dimensione del campione | Dieci semi nuovi, due ambienti e test bilaterale esatto sul confronto primario. L’analisi per ambiente resta esplorativa. |
| 6 · Ablazioni | Il [fattoriale della fase 23](../SPEACE-WSNE-23/diagnosi.csv) isola passi e protezione nella perturbazione locale. Solo 14 prove su 171 differivano nei passi. WSNE-24 esamina la sensibilità delle scelte STEP e META a parità di storia. La soglia 0,25 del vecchio ANT non guida queste strategie. |
| 7 · Validità esterna | Il caricamento di Theta è presente nelle fasi 01, 02 e 03. WSNE-07 confronta già EWC e SI sulle funzioni sintetiche. Restano da verificare su benchmark esterni le prestazioni assolute, il confronto con A-GEM e l’estensione ai modelli grandi. |
| 8 · Dipendenze | La politica temporale e il controllo indipendente hanno moduli distinti. La fase 24 importa FG dalla catena che termina alla fase 19 e isola il runtime fisico. Rimane debito tecnico nei moduli storici e nelle copie di codice. Una migrazione di tutto l’archivio richiede prove di equivalenza separate. |
| 9 · Avvio hardware | Importare il runtime 24 non inizializza NVML e non legge gli argomenti del processo. È disponibile una formula locale minima per un nodo senza coda. La raccolta pubblicata usa il vero CPM01, verificato con SHA-256. Il percorso Linux della libreria NVML rimane da collaudare. |
| 10 · Dimensioni | Alla preregistrazione 24 la somma dei blob correnti di Git era 353.721.721 byte, diversa dalla dimensione su disco o dalla storia Git. Il nuovo registro completo è compresso in gzip senza perdita. Nessuna riscrittura dello storico o pubblicazione esterna dei dati. |
| 11 · Riproducibilità | Il controllo delle fasi 20–24 richiede solo Python e NumPy e si può eseguire senza GPU. Le verifiche di replica controllano i risultati ricostruiti, senza pretendere che una nuova raccolta hardware produca gli stessi tempi o scelte. |
| 12 · Documentazione | L’indice esplicita criteri, esiti, glossario e sintesi inglese. L’attribuzione e le condizioni giuridiche per dati e rapporti restano da definire dal titolare. |

La forza principale della revisione è il confronto fra costo algoritmico e costo fisico. L’analisi di WSNE-24 li separa, conserva i risultati non favorevoli e mantiene visibili anche le decisioni per cui manca un esito.
