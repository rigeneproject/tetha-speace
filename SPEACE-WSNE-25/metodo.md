# WSNE-25 · Come viene attribuito il merito

[Protocollo pubblico prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/f600be6b9b6b3c6ad76a5b441a6b20511f909bf9) · [Esperimento](esperimento25.py) · [Credito](credito.py) · [Audit](verifica25.py) · [Analisi](analisi.py)

## Dieci trasferimenti indipendenti

Ogni coppia i comprende una sorgente di seme 2800+i e una destinazione di seme 2810+i. Per le coppie dispari la sorgente ha cambi strutturati (STR) e la destinazione cambi casuali (IID). Per le pari l’ordine è inverso. A ogni esperienza si reinizializzano rete, memoria degli esempi, protezioni SI, contatori, controllore del budget e predittore. Solo PERSIST può leggere le statistiche concluse nella propria sorgente. Nessun aggiornamento tra coppie.

Le cinque strategie incontrano gli stessi dati nelle stesse posizioni per ogni seme. L’ordine di esecuzione entro ciascun blocco e quello delle coppie sono estratti prima delle prove con il seme 202625. L’esperienza sorgente precede sempre la sua destinazione. Il confronto primario usa solo la seconda esperienza di ogni coppia. Una media su tutte le esperienze descrive entrambe le fasi. Le due direzioni contengono cinque coppie ciascuna e sono esplorative.

Il [runtime della fase 24](../SPEACE-WSNE-24/runtime24.py) fornisce la rete FG da 4.735 pesi, l’archivio a due posti e i cinque compiti della [fase precedente](../SPEACE-WSNE-24/metodo.md). Per questi semi la visita segue l’ordine inverso ruotato, con prima funzione (seme − 1) modulo 5. Ogni esperienza ha 37 cicli. Tre funzioni cambiano regola, mentre differenza assoluta e seno alternano periodi attivi di 4–7 cicli e assenze di tre cicli. Durante l’assenza gli esempi della funzione vengono esclusi dal ripasso. Le copie congelate non vengono consultate durante la sospensione. Le politiche E2 51–53 e le quote energetiche ruotano con (seme − 2801) modulo 3.

## Le cinque politiche

- **STEP** può riservare 24 passi in base a fragilità, rischio di assenza e probabilità di cambio concorrente. Riprende la politica preventiva della fase 23.
- **HIST** stima il risultato medio per funzione e azione dalle variazioni di errore osservate. Prova entrambe le azioni prima di scegliere.
- **META** stima la stessa ricompensa osservazionale con due regressioni contestuali e un bonus di esplorazione LinUCB.
- **CF** stima direttamente il vantaggio locale della riserva da entrambe le alternative. A ogni sequenza azzera la memoria.
- **PERSIST** usa la stessa procedura di CF e, all’inizio della seconda sequenza, importa la regressione della prima.

HIST e META usano direttamente il [codice di WSNE-24](../SPEACE-WSNE-24/politica.py). CF e PERSIST condividono con loro la regola di ammissibilità. La funzione deve essere intermittente, matura, senza segnale di recupero o rischio che imponga la riserva, ammessa all’arresto e attiva da almeno due visite consecutive. Una funzione con scelta pendente attende il primo esito utile. Nessun metodo vede i dati di test, le prossime assenze o gli esiti futuri per scegliere. Le traiettorie possono divergere sia per gli interventi sia per il saldo energetico fisico.

## Dal bivio al credito

All’inizio della visita si osservano 16 esempi. Sia e il minore errore di supporto tra le versioni disponibili e sia L(e) = min(1, e / 0,05). Il vettore x contiene intercetta, identità binaria della funzione, L(e), rischio stimato di assenza, probabilità massima di cambio concorrente e quota corretta dal saldo.

Per CF e PERSIST la matrice M parte dall’identità di ordine sei e il vettore v da zero. Sia r il rapporto energetico storico META/REG24 fornito dai profili della fase 20 e q la quota corretta. La riserva è scelta quando xᵀ M⁻¹ v supera 0,05 × max(0, r − q). A parità prevale l’arresto selettivo. La decisione precede l’esecuzione di entrambe le azioni.

1. Si clona il modello prima dell’ottimizzazione, comprese le memorie, lo stato E2 e le protezioni SI. Si verifica l’uguaglianza dei parametri e la separazione delle loro aree di memoria.
2. Una copia esegue l’azione alternativa. La rete attiva esegue l’azione scelta con gli stessi esempi, indici e semi. L’arresto selettivo può fermarsi a 0, 8, 16 o 24 passi. La riserva ne esegue 24. Se i passi coincidono si controlla l’uguaglianza dei parametri finali.
3. Si conservano due copie congelate delle reti dopo quella singola ottimizzazione. Solo il percorso scelto prosegue con la gestione dell’archivio e l’apprendimento successivo. Non si può ripristinare il risultato migliore dopo averlo osservato.
4. Alla prima visita della stessa funzione dal ciclo della decisione più tre in poi, le due copie ricevono gli stessi 16 nuovi esempi, prima dell’aggiornamento. Il ritardo effettivo è di 3–6 cicli. Il beneficio b = L(MSE selettiva) − L(MSE piena) è positivo se la riserva riduce l’errore troncato. A quel punto si aggiungono xxᵀ a M e xb a v, si incrementa il conteggio e si rilasciano le copie. Si può decidere di nuovo nella stessa visita.

Restano al massimo due decisioni aperte, quindi quattro reti congelate oltre alla rete attiva. Le scelte aperte al termine sono censurate. Anche in quel caso i costi già sostenuti restano a carico della politica. Fra le esperienze PERSIST conserva 36 elementi di matrice, sei componenti del vettore e un conteggio. Le righe di log servono a verificare il calcolo e non sono usate come banca di esempi.

### Che cosa identifica il confronto

A parità di stato iniziale e campioni, si osserva il risultato di entrambe le azioni dopo una singola visita, valutandolo più tardi su dati comuni. La differenza identifica il beneficio locale di quella ottimizzazione per quel campione. Le copie rimangono ferme durante gli aggiornamenti intermedi. L’effetto di tre o più cicli di apprendimento alternativo resta ignoto. L’errore della traiettoria attiva può cambiare per molte altre ragioni.

Il campo observed in [rami.csv](rami.csv) misura il calo di errore di supporto normalizzato sulla traiettoria attiva. Per confrontarlo con il vantaggio dell’azione effettivamente scelta si usa (2 × azione − 1) × b. Il conteggio opposite esclude le coppie con almeno un valore nullo. I pareggi sul beneficio includono possibili saturazioni del limite 0,05. Le medie locali aggregano decisioni, senza trattarle come repliche statisticamente indipendenti.

La colonna cold_action ricalcola la scelta sul medesimo contesto con i soli esiti maturati nella destinazione. Mostra quante scelte dipendono direttamente dai dati ereditati lungo la storia osservata. Non ricostruisce un’intera storia senza trasferimento. Per tale confronto si osserva CF separatamente. CF e META differiscono anche per stimatore, esplorazione e costo delle copie. La differenza tra loro non isola da sola la qualità del segnale di credito.

Un controllo esplorativo aggiunto durante la raccolta confronta anche l’errore quadratico di previsione di b con e senza le statistiche ereditate, sugli stessi esiti maturati. La stima cold_score viene esportata con dieci decimali per ridurre la dipendenza dalla libreria di algebra lineare. La scelta usa la stima a precisione piena. I campi prediction_mse e cold_mse non fanno parte del criterio primario. Il conteggio raw_nonzero considera le differenze di MSE prima del troncamento.

## Misure e statistica

Ogni assenza completa produce la MSE al termine dell’ultimo ciclo attivo, alla fine del terzo ciclo assente e dopo la visita di ritorno. Il secondo valore è l’esito primario. La loro differenza prima del rientro meno uscita misura l’oblio. La MSE globale media le cinque funzioni ai cicli 5–37. L’esame bilanciato separato usa 96 episodi per sequenza.

Si calcola una media per sequenza sulle assenze complete e si sottrae CF da PERSIST in ciascuna delle dieci destinazioni. Il test esatto bilaterale conta quante delle 1.024 combinazioni di segni producono una somma in valore assoluto almeno pari a quella osservata, assumendo scambiabilità dei segni sotto l’ipotesi nulla. Le variazioni relative sono rapporti fra medie meno uno. Gli intervalli descrittivi al 95% usano 10.000 ricampionamenti appaiati delle dieci coppie. I confronti secondari non sono corretti per molteplicità.

## Contabilità del lavoro e dell’energia

Il campo steps conta i passi Adam del percorso attivo e alt_steps quelli della copia scartata. total_steps è la somma. Il costo in passi non include clonazione, valutazione o regressione. Il tempo misurato e i joule GPU includono il lavoro durante i 37 cicli, anche per la creazione delle copie e il calcolo dei benefici. Un primo riscaldamento, esame finale separato, salvataggio dei registri e consulenza aggregata sono esterni. Le letture NVML sincronizzate sono riferite alla scheda intera. Le differenze del contatore sono espresse in millijoule nel registro grezzo. Nessuna misura di energia CPU o alla presa.

La stima netta sottrae il tempo della sequenza moltiplicato per la potenza di fondo interpolata al suo punto medio, fra le due finestre senza addestramento di almeno cinque secondi attorno al blocco. Si conservano eventuali stime negative. La quota di lavoro usa solo il consumo lordo osservato fino al ciclo precedente. La graduatoria CPM01 a posteriori usa il successo dopo le visite delle funzioni variabili entro MSE 0,05, tempo ed energia medi di entrambe le esperienze. La qualità così definita può saturare e non misura direttamente l’errore delle competenze sospese.

## Verifiche

Ogni [blocco](blocchi) è un JSON gzip contenente le due finestre di fondo e cinque registri di sequenza. Il codice salva un blocco solo dopo l’ultima misura. La [verifica indipendente](verifica25.py) ricostruisce la regressione dai contesti e dagli esiti conclusi, controlla il passaggio fra esperienze e verifica i due percorsi. La [verifica dai CSV](controlli.py) ricompone costi e test primario. I [test negativi](test_credito.py) alterano copie in memoria di alcuni registri per controllare che le incongruenze siano intercettate. Le prove offline verificano i log e i calcoli derivati. Una nuova misura fisica può produrre profili e decisioni differenti.
