# Come funziona WSNE-24

[Protocollo immutabile](https://github.com/rigeneproject/tetha-speace/blob/793731fe8b52a334ce0e5b22b175f015eda06dae/SPEACE-WSNE-24/protocollo.md) · [Analisi dell’allegato](revisione.md) · [Programma GPU](esperimento24.py) · [Politiche](politica.py) · [Audit](verifica24.py)

## Una decisione e il suo esito

Alla visita di una funzione intermittente, il sistema osserva 16 esempi. La MSE minima tra le versioni disponibili fornisce il segnale di partenza. Se la funzione è matura e stabile e la regola SEL permette l’arresto, le strategie differite possono riservare 24 passi oppure lasciare a SEL la scelta tra 0, 8, 16 e 24. La scelta in sé non garantisce un numero diverso di passi.

Per ogni funzione si può avere una sola decisione in attesa. Se si decide al ciclo 9, l’esito viene letto alla prima visita di quella funzione dal ciclo 12 in avanti. Se la funzione è assente si aspetta il rientro. Il controllore usa i nuovi esempi di supporto prima di aggiornare i pesi di quella visita. Può decidere di nuovo nella stessa visita se i requisiti lo consentono. Nelle visite intermedie agisce SEL. Il ciclo corrente e l’identità della funzione restano osservabili. Calendario futuro, dati di test ed esame finale restano esclusi.

La ricompensa è la differenza tra errore di partenza e di arrivo, ciascuno limitato a 0,05 e diviso per 0,05. È positiva se l’errore scende. Include apprendimento intermedio, interferenza, cambiamenti negli altri compiti e variabilità di due campioni distinti. Una ricompensa positiva non prova che l’azione abbia causato il miglioramento. Una decisione ancora aperta al ciclo 37 resta registrata con campi esito vuoti e non aggiorna la politica.

## Strategie

| Metodo | Regola |
|---|---|
| SEL | Regola di allocazione selettiva del lavoro di WSNE-21. |
| STEP | Politica di [WSNE-23](../SPEACE-WSNE-23/README.md). Impone 24 passi quando la priorità PLAN supera o raggiunge la soglia. |
| DELAY | Parte dalla riserva di 24 passi. Se l’ultima ricompensa della funzione è positiva ripete l’azione, altrimenti cambia. |
| HIST | Prova prima la riserva e poi SEL per ciascuna funzione. Successivamente sceglie la maggiore media dei risultati per funzione e azione con una pseudo-osservazione nulla. |
| META | Due regressioni ridge online, una per azione, aggiornate solo alla maturazione dell’esito. La scelta usa il punteggio ottimistico LinUCB. |

Per HIST e META la parità favorisce SEL. Il contesto di META ha sei componenti. Sono l’intercetta, l’identità binaria della funzione, la MSE di supporto normalizzata, il rischio di sospensione stimato dalla durata attiva, la massima probabilità prevista di cambio delle altre tre funzioni e la quota energetica corretta dal saldo.

Per ogni azione si parte da matrice identità A e vettore nullo b. Alla maturazione della ricompensa y il controllore recupera il contesto x originale, aggiunge il prodotto esterno xxᵀ ad A e xy a b. In fase di scelta calcola il punteggio seguente.

~~~text
xᵀ A⁻¹ b + 0,15 √(xᵀ A⁻¹ x) − azione × 0,05 × max(0, r − q)
~~~

L’azione vale 1 per la riserva, 0 per SEL. Il rapporto r è il costo META/REG24 previsto da CPM01 sui profili di WSNE-20 e q è la disponibilità effettiva. La politica chiamata META nella fase 20 aveva un algoritmo diverso. Il costo storico serve solo da riferimento e non contiene i risultati della fase 24.

Le nuove strategie cambiano sia la regola di scelta sia la finestra in cui si può intervenire rispetto a STEP. Il confronto primario valuta l’intera politica. DELAY, HIST e META distinguono il ruolo della memoria a parità di regola di ammissibilità, pur avendo storie diverse.

## Disegno sperimentale

Ogni sequenza ricrea la rete FG da 4.735 pesi, l’archivio a due posti, SI, E2 e il controllore. Le due funzioni intermittenti, differenza assoluta e seno, alternano indipendentemente da quattro a sette cicli attivi e tre assenti. Appena manca una funzione se ne eliminano i campioni dalla memoria di ripasso. Il rischio di assenza per durata d è (1 + precedenti assenze dopo d)/(5 + esiti osservati dopo d). Si usano solo transizioni già avvenute.

Le altre tre funzioni cambiano regola ai cicli 5–7 e successivamente una per ciclo. In STR si alternano una sequenza periodica di tre cambi, una fase persistente e il ritorno del motivo iniziale. IID estrae a caso. Le stime REG e CAL sono scelte sui sei esiti più recenti disponibili. I dettagli delle protezioni e del supporto sono quelli delle [fasi 21](../SPEACE-WSNE-21/metodo.md) e [22](../SPEACE-WSNE-22/metodo.md). Nessuna variante usa l’ancora supplementare di LOCK.

Gli esempi e l’inizializzazione sono appaiati per seme e flusso. I semi 2701–2705 usano rotazioni dirette e 2706–2710 inverse. Le politiche E2 51–53 si alternano per seme. L’ordine dei 20 blocchi e quello delle cinque strategie entro blocco sono randomizzati. Ogni combinazione è misurata una volta.

### Verifica e sensibilità

[Analisi](analisi.py) ricostruisce calendari, SI ed E2, scelte di archivio, rischio e budget. L’audit ripete le decisioni META mediante regressione ricalcolata da tutti gli esiti conclusi, senza richiamare la funzione che ha scelto l’azione. Verifica l’identità del contesto, la prima visita utile, il ritardo, il punteggio, la ricompensa e le censure. [Due test](test_feedback.py) coprono anche assenze prolungate, aggiornamenti precoci e azioni non maturate.

La sensibilità è misurata sulle stesse osservazioni e sugli stessi stati della politica originale. In risultati.json il vettore STEP conta le candidature diverse abbassando o alzando la soglia di 0,05 e passando da pesi 40/40/20 a 50/30/20 oppure 30/50/20. Il vettore META conta le azioni diverse dimezzando o raddoppiando il coefficiente esplorativo 0,15 e poi azzerando o raddoppiando il coefficiente energetico 0,05. Questi confronti non ricalcolano traiettorie alternative.

## Costo e misura fisica

Il costo primario conta tutti i passi Adam eseguiti dalla rete. Il conteggio esclude il lavoro del controllore e dei test. Il tempo e l’energia GPU includono costruzione della rete, consultazione iniziale, generazione dei dati, trasferimenti, decisioni, verifiche e aggiornamenti durante la sequenza. Sono esclusi riscaldamento, esame finale separato, scrittura su disco e graduatoria CPM01 a posteriori.

NVML legge il contatore cumulativo in millijoule a GPU sincronizzata. Per ciascuna sequenza la differenza tra ultima e prima lettura misura i joule lordi. Ogni blocco di cinque sequenze è delimitato da due finestre senza addestramento di almeno cinque secondi. Dalle differenze di energia su queste finestre si stimano due potenze di fondo. La potenza di fondo stimata a metà sequenza è l’interpolazione lineare tra i punti medi delle finestre. La stima netta sottrae ai joule lordi il prodotto di questa potenza per i secondi della sequenza. Non si azzerano eventuali valori negativi. Questa stima è sensibile al raffreddamento, alle frequenze della GPU e all’attività di fondo. Il sensore riguarda la scheda intera, senza misura alla presa o dell’energia CPU.

Il budget è morbido. La quota per visita deriva dai 296,142 J su 179 visite di REG24 in WSNE-20. La disponibilità è il 100% ai cicli 1–4, 80% ai cicli 5–7 e poi 40%, 65%, 50% in blocchi da cinque ruotati per seme. Prima di ogni ciclo si corregge la quota con il saldo passato diviso per quattro volte il costo pieno corrente, limitando la correzione a ±0,20. Il saldo usa l’energia lorda, perché il successivo fondo non è ancora osservabile. Un incremento di spesa può modificare la decisione successiva.

Il [confronto CPU](cpu24.py) ripete il blocco STR del seme 2701 dopo le misure GPU. Impone il calendario, il budget registrato, l’ammissione ai controlli e il numero di passi della GPU per ogni visita. Ricalcola sulla CPU le decisioni interne, che possono divergere numericamente. Le consulenze iniziali sono lette dal registro. Serve a confrontare durate su un carico simile, senza valutare l’accuratezza del controllore CPU né stimarne i joule.

## Lettura statistica

Ogni assenza completa fornisce tre errori. Il primo è misurato alla fine dell’ultimo ciclo attivo, il secondo alla fine del terzo ciclo assente prima di ogni aggiornamento nel ciclo di ritorno, il terzo dopo la visita. L’oblio è il secondo meno il primo. La MSE globale media i cicli 5–37 su cinque funzioni. La MSE ai cambi usa le tre funzioni variabili ai cicli 8–37 dopo la scelta della versione e prima dell’ottimizzazione. Il successo dopo la visita richiede MSE entro 0,05. L’esame finale bilanciato usa 96 episodi per sequenza.

Si mediano gli episodi per traiettoria, poi i due flussi per seme. Il test esatto bilaterale confronta il valore assoluto della somma delle dieci differenze con tutte le 1.024 somme ottenute invertendo indipendentemente i segni. Il test richiede scambiabilità dei segni sotto l’ipotesi nulla. Le terne numeriche nei risultati descrivono stima e limiti bootstrap al 95% da 10.000 ricampionamenti appaiati dei semi. Il confronto primario è META rispetto a STEP, le altre differenze sono esplorative. Nei blocchi STR, IID e ALL il campo delta ha SEL come riferimento. Il campo comparisons specifica separatamente l’ordine di ogni contrasto. Il coefficiente di Pearson tra tempo e joule usa tutte le sequenze e ha valore descrittivo.

### Interruzione della raccolta e controllo per sessione

Il 17 dicembre 2026 la prima sessione si è fermata con dodici blocchi completi e una sequenza del blocco 13. Mancava la finestra di fondo finale del blocco. Il 18 dicembre, dopo il riavvio del sistema, è stato ripetuto il riscaldamento e sono stati eseguiti i blocchi 13–20 nell’ordine già estratto. La singola sequenza del blocco incompleto è esclusa integralmente. Nessun seme sostituito. Le versioni del runtime, la GPU e l’impronta di CPM01 coincidono nelle due sessioni.

Nel [registro hardware](hardware.json) i numeri dei blocchi iniziano da 1. Ogni blocco contiene cinque righe consecutive nel [registro compresso](sequenze.jsonl.gz) e una coppia di finestre nel [registro di fondo](fondo.jsonl). Il controllo di monotonia del contatore riparte solo ai confini di sessione dichiarati. Le misure di ogni strategia sono sempre abbinate alle altre quattro nella stessa sessione. Il [riscontro dai CSV](controlli.py) ricalcola il test esatto e mostra anche le medie per sessione. Questa suddivisione, aggiunta dopo l’interruzione, è descrittiva. I blocchi differiscono per seme e flusso, quindi la suddivisione non isola l’effetto del riavvio.
