# WSNE-26 · Come scegliere se simulare l’alternativa

[Protocollo pubblico prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/3d20d6e673ea1a54ef068d3e668929977463e935) · [Esperimento](esperimento26.py) · [Filtri](selezione.py) · [Verifica indipendente](verifica26.py) · [Analisi](analisi.py)

## Una scelta di lavoro e una scelta di informazione

Quando una delle due funzioni intermittenti è matura e stabile, il controllore può affidarsi all’arresto selettivo (0, 8, 16 o 24 passi Adam) oppure riservare 24 passi. La prima decisione sceglie quale di queste azioni determina la traiettoria attiva. La seconda decide se vale la pena pagare anche l’altra azione per imparare dal confronto. Nessuna osservazione futura può influire sulla scelta già effettuata.

| Politica | Come sceglie l’azione | Quando simula l’alternativa |
|---|---|---|
| STEP | Priorità preventiva basata su fragilità, rischio di assenza e cambi concorrenti | Mai |
| HIST | Media dei miglioramenti osservati per funzione e azione | Mai |
| CF | Regressione sul beneficio locale | A ogni scelta ammissibile |
| UNC | Stessa regressione di CF | Incertezza sulla media almeno 0,03 |
| VOI | Stessa regressione di CF | Valore atteso di una nuova misura superiore al costo ponderato |

Le regole di [STEP](../SPEACE-WSNE-24/runtime24.py), [HIST](../SPEACE-WSNE-24/politica.py) e [CF](../SPEACE-WSNE-25/credito.py) sono quelle della fase precedente. Ogni sequenza azzera il controllore. Le due strategie selettive ereditano da CF il contesto, la regressione e il calcolo dell’azione. Gli esiti mancanti non vengono trasformati in zeri.

## Contesto e osservazione

Il contesto x contiene intercetta, identità binaria della funzione, errore di supporto normalizzato, rischio stimato di assenza, massima probabilità prevista di cambio concorrente e quota energetica effettiva q. L’errore normalizzato è L(e) = min(1, e / 0,05). Gli esempi di supporto sono i primi 16 del lotto di visita. Valgono i [criteri di maturazione e ammissibilità della fase 25](../SPEACE-WSNE-25/metodo.md).

La riserva viene scelta se μ = xᵀ M⁻¹ v supera la soglia τ = 0,05 × max(0, r − q), dove r è il rapporto dei costi storici META/REG24 di WSNE-20. La matrice M parte dall’identità di ordine sei e v da zero. Quando il filtro apre un ramo, entrambe le alternative usano lo stesso stato iniziale, gli stessi esempi e indici. Prosegue l’azione già scelta. Si congelano le due reti subito dopo l’ottimizzazione di quella visita.

La prima visita della stessa funzione almeno tre cicli dopo chiude la decisione. Se la funzione è assente si attende il rientro. Prima del nuovo aggiornamento si confrontano le due copie sui medesimi 16 nuovi esempi. Il beneficio b = L(MSE selettiva) − L(MSE piena) è positivo se la riserva è più precisa dopo il troncamento. Con il contesto della scelta originale si aggiornano M ← M + xxᵀ e v ← v + xb. Le copie vengono rilasciate. Un effetto nullo è comunque un’osservazione della regressione.

Se la simulazione è saltata, la funzione osserva la medesima attesa senza creare copie. Alla scadenza si libera il posto, senza aggiornamento. In entrambi i casi è possibile decidere di nuovo alla visita di chiusura. Durante l’attesa la funzione segue l’arresto ordinario e i controlli di rischio. Non ci sono filtri che sfruttino la fine del calendario. Le scelte ancora aperte al ciclo 37 sono censurate. L’eventuale spesa rimane nel conto.

L’intervento isola il beneficio locale di un diverso numero di passi a partire dallo stesso stato. Non stima l’effetto di far proseguire per diversi cicli due reti indipendenti. La valutazione futura può trovare copie identiche se entrambe le alternative hanno eseguito 24 passi.

## Due criteri per simulare

L’ipotesi di lavoro è un modello lineare gaussiano con deviazione standard del rumore σ = 0,03 e covarianza dei coefficienti σ² M⁻¹. La scala è fissata nel protocollo. Le osservazioni reali sono troncate e possono essere correlate. La calibrazione gaussiana resta un’ipotesi.

Indichiamo con h = xᵀ M⁻¹ x la quantità che misura quanto è incerto il modello in quel contesto. UNC usa la deviazione standard della media stimata, σ√h. Apre il ramo se h ≥ 1. La varianza del singolo esito includerebbe anche il rumore dell’osservazione.

Per VOI consideriamo un’altra opportunità nello stesso contesto e con la stessa soglia. Se si osservasse b ora, la stima μ si sposterebbe di h(b − μ)/(1 + h). Secondo il modello, b ha varianza predittiva σ²(1 + h). Prima di conoscere b, la nuova media ha quindi deviazione standard s = σ h / √(1 + h). Siano d = μ − τ e Z una normale standard. Il valore atteso dell’informazione campionaria è il guadagno atteso sulla scelta fra la riserva e l’arresto.

~~~text
EVSI = E[max(0, d + sZ)] − max(0, d)
     = s φ(|d|/s) − |d| Φ(−|d|/s)
~~~

Qui φ è la densità della normale standard e Φ la sua funzione di ripartizione. A parità di h il valore è massimo vicino alla soglia. Una previsione incerta ma lontana dalla soglia può avere poco valore decisionale. Il modello non prevede quante occasioni simili si presenteranno, né usa la durata residua della sequenza.

## Quanto costa l’informazione

CPM01 consulta i profili storici di WSNE-20 per la quota di lavoro e quelli di [WSNE-25](../SPEACE-WSNE-25/risultati.json) per stimare il costo della simulazione. Tutti i gruppi eseguono le stesse quattro consultazioni iniziali. Il riferimento di WSNE-25 ha 141,8361 J per CF, 132,0349 J per META e 12 decisioni medie per CF. Ne segue una stima di 0,81677 J per ramo. Il riferimento per visita è 296,142 J / 179 da REG24. La differenza fra CF e META include differenze di politica, durata e attività di fondo. Non si può attribuire tutta la differenza al ramo.

VOI apre se EVSI > 0,005 × Jramo / (Jvisita × max(0,20, q)). Il fattore 0,005 converte il costo energetico relativo in unità di beneficio normalizzato. Con meno credito disponibile il costo pesa di più. La stessa azione può essere effettuata anche quando non si acquista l’osservazione dell’alternativa.

## Disegno e misure

Dieci semi nuovi, da 2901 a 2910, affrontano sia cambi strutturati (STR) sia cambi casuali (IID). Le cinque strategie hanno gli stessi dati iniziali, ordine e assenze per seme e flusso. Il seme 202626 randomizza l’ordine dei 20 blocchi e, entro ciascuno, le cinque strategie. Ogni blocco ha due finestre senza addestramento di almeno cinque secondi. Ogni sequenza ricrea la rete FG da 4.735 pesi, l’archivio a due posti e le protezioni SI. Le politiche E2 51–53 e le quote ruotano con (seme − 2901) modulo tre. L’ordine delle funzioni è inverso e ruotato. Le tre funzioni variabili cambiano regola. Differenza assoluta e seno alternano periodi attivi di 4–7 cicli e sospensioni di tre, senza ripasso.

La MSE prima del rientro è rilevata alla fine del terzo ciclo assente. Si fa la media degli episodi completi entro sequenza, poi dei due flussi per seme. La MSE globale media le cinque funzioni ai cicli 5–37. L’esame bilanciato usa 96 episodi separati. La qualità della graduatoria CPM01 a posteriori è la quota di ritorni delle regole variabili che dopo la visita hanno MSE entro 0,05.

Il confronto primario usa le dieci differenze VOI meno CF nei passi Adam dei rami scartati. Il test esatto bilaterale conta le combinazioni dei segni con somma in valore assoluto almeno pari a quella osservata, assumendo scambiabilità dei segni sotto l’ipotesi nulla. Le percentuali sono rapporti fra medie. I margini di errore sulle medie sono soglie operative. Non stabiliscono non inferiorità statistica. Intervalli bootstrap descrittivi al 95% da 10.000 ricampionamenti appaiati dei semi. Gli altri confronti sono esplorativi.

I passi dei rami escludono copia, inferenza e regressione. Il tempo e il contatore NVML sincronizzato includono il lavoro durante i 37 cicli, anche le copie e le valutazioni, con i confini indicati nel protocollo. I joule lordi sono la differenza di contatore sulla sequenza divisa per 1.000. Per la stima netta si sottrae la durata moltiplicata per la potenza di fondo interpolata al centro della sequenza fra le due finestre del blocco. Si conservano anche eventuali stime negative. Il saldo corrente usa solo l’energia lorda passata. Le letture riguardano la scheda intera. Mancano energia CPU e consumi alla presa.

## Copertura a storia fissa

In [rami.csv](rami.csv) ogni riga è una scelta. Le colonne UNC e VOI indicano la risposta dei due filtri sullo stato disponibile. La colonna fork identifica un ramo eseguito. end indica la chiusura dell’attesa anche se il ramo è stato saltato. Le perdite, l’effetto e flip sono vuoti se manca l’osservazione. I passi alternativi possono essere zero anche per un ramo aperto, quando la copia si ferma al primo controllo.

Nelle storie di CF si conoscono tutti gli esiti maturati. Il campo on_cf in [risultati.json](risultati.json) conta quanti casi ciascun filtro avrebbe selezionato. Un esito è informativo in senso operativo se b è diverso da zero. Per il campo flip si rivaluta il contesto originale con il modello disponibile appena prima e subito dopo aver incorporato quell’esito, mantenendo fissa la soglia della scelta iniziale. Si conta un cambio se l’azione passa da un lato all’altro della soglia. Un cambio può anche essere causato da una misura nulla che riduce la previsione. Il conteggio non dimostra che un cambio sia utile né che il contesto si ripresenterà.

Le storie CF restano invariate in questa analisi. Nelle esecuzioni effettive di UNC e VOI si modificano i dati di apprendimento e il saldo fisico, quindi anche stati, scelte e occasioni successive. Confrontare le coperture a storia fissa separatamente dai risultati effettivi. Le decisioni entro sequenza non sono repliche indipendenti.
