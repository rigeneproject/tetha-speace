# SPEACE-WSNE-35 · Neuroplasticità temporale tramite ParaTTT, memoria parametrica rapida e riconoscimento adattivo dei regimi ambientali

PARATTT-EXACT riduce il Brier del 9,15% rispetto a EARLY e i falsi allarmi dal 46,93% al 14,77%. Rileva meno ritorni e richiede più energia. Il criterio congiunto fallisce. CPM01 preferisce EARLY.

[Protocollo pubblicato prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/d1c92a6e256df0d15cab16a101cde7c9cb195677) · [Manuale PDF](Manuale-WSNE-35.pdf) · [Word](Manuale-WSNE-35.docx) · [Procedura e formule](metodo.md) · [Risultati completi](risultati.json)

## Riconoscimento del ritorno di A

Dieci semi, 40.960 sequenze di addestramento e 10.240 sequenze di test da 37 cicli. Ogni metodo stima la probabilità di ritorno ai cicli 16–37, per 225.280 previsioni. Dopo il motivo ciclico A e una fase costante B di durata variabile, il flusso può tornare ad A, invertire l’ordine o diventare casuale. I primi cinque simboli sono puliti. In seguito il rumore varia dallo 0 al 25%.

| Configurazione | Brier ↓ | Ritorni rilevati | Falsi allarmi | Allarmi prematuri | Ritardo sui rilevati | Ritardo penalizzato |
|---|---:|---:|---:|---:|---:|---:|
| EARLY-RETURN-META | 0,119456 | **99,24%** | 46,93% | 6,50% | 2,41 | 2,49 |
| PARATTT-FROZEN | 0,125455 | 77,68% | 14,96% | 5,78% | 5,37 | 7,25 |
| PARATTT-EXACT | **0,108521** | 91,17% | **14,77%** | 2,89% | 4,37 | 5,20 |
| PARATTT-PICARD-2 | 0,111475 | 90,90% | 17,58% | 3,77% | 4,31 | 5,14 |
| PARATTT-PICARD-4 | 0,108772 | 91,43% | 14,96% | 2,85% | 4,40 | 5,20 |

Il Brier misura l’errore quadratico delle probabilità. La soglia di allarme è 0,80. I falsi allarmi contano le sequenze senza ritorno con almeno un superamento. I segnali prematuri precedono un ritorno reale. Il ritardo è in cicli e la penalità per un mancato ritorno è la durata residua.

**Test primario.** EXACT migliora in nove semi su dieci. Differenza di Brier −0,010935, intervallo bootstrap descrittivo al 95% da −0,014330 a −0,007177, test esatto bilaterale p = 0,00390625. Superati il test statistico e il vincolo sui falsi allarmi. La riduzione resta inferiore al 10% richiesto e il consumo supera il doppio di EARLY.

**Memoria nascosta.** Rispetto a FROZEN, EXACT riduce il Brier del 13,50% (p = 0,0078125, esplorativo). FROZEN aggiorna la lettura rapida. Tutte le varianti condividono le proiezioni e il classificatore addestrati con EXACT. Questo può favorire EXACT. Lo scarto assoluto medio delle probabilità rispetto a EXACT scende da 0,02328 a 0,00949 passando da due a quattro iterazioni.

## Rumore e generalizzazione

| Brier medio per seme | 0% | 5% | 15% | 25% | Solo sequenze nuove |
|---|---:|---:|---:|---:|---:|
| EARLY | 0,05150 | 0,08443 | 0,14082 | 0,20250 | 0,135308 |
| FROZEN | 0,06850 | 0,09514 | 0,14237 | 0,19698 | 0,137736 |
| EXACT | 0,05029 | 0,07637 | 0,12557 | 0,18315 | 0,122477 |
| PICARD-2 | 0,05129 | 0,07828 | 0,12926 | 0,18854 | 0,126089 |
| PICARD-4 | 0,05023 | 0,07647 | 0,12610 | 0,18359 | 0,122834 |

I generatori di addestramento e test sono indipendenti, ma i motivi brevi possono ripetersi. 1.800 sequenze di test coincidono con almeno una sequenza di addestramento dello stesso seme. L’ultima colonna è una verifica supplementare sulle altre 8.440, con diversa composizione per rumore. Il confronto primario conserva tutto il campione. Nel controllo sul primo lotto di ogni metodo e seme, eliminare gli ultimi 13 cicli non modifica le previsioni dei cicli 16–24.

## Consumi sulla RTX 3060 Laptop da 6 GiB

| Metodo | J lordi medi | J netti stimati | Secondi | Punteggio CPM01 |
|---|---:|---:|---:|---:|
| EARLY | 0,0515 | −0,0160 | 0,0042 | **0,880404** |
| FROZEN | 8,869 | 2,626 | 0,390 | 0,860821 |
| EXACT | 11,732 | 3,290 | 0,530 | 0,872653 |
| PICARD-2 | 8,928 | 2,341 | 0,422 | 0,873648 |
| PICARD-4 | 15,976 | 3,965 | 0,754 | 0,864873 |

Medie per 1.024 sequenze, otto ripetizioni per misura. In sette dei dieci blocchi EARLY il contatore non avanza. La stima netta negativa riflette i limiti della misura. Il [controllo supplementare](controllo_nvml.json) su 256 ripetizioni dà **0,1068 J** per EARLY. Anche usando questo valore, EXACT supera di circa 110 volte il consumo del riferimento. Il rapporto è indicativo. [CPM01](cpm35.json) usa il protocollo originale con qualità pari a 1 meno Brier. PICARD-2 ottiene il punteggio più alto tra le varianti ParaTTT.

NVML misura l’intera GPU, inclusa l’attività di fondo. L’addestramento condiviso costa in media 175,99 J e 7,09 secondi per seme, con picco di tensori allocati di 55,70 MiB. Le dieci sessioni di addestramento consumano 1.759,91 J. Le valutazioni con tutte le ripetizioni consumano 3.644,52 J, esclusi riscaldamento, controlli, fondo separato e consulenza. Nessuna misura alla presa.

La prova usa le scansioni sequenziali del [riferimento PyTorch di ParaTTT](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py). Il risultato riguarda il riconoscimento in lotti su flussi sintetici. Restano da verificare il costo online, i kernel ottimizzati e il beneficio effettivo sul recupero di una politica FG. Prima dell’integrazione conviene confrontare EARLY e PICARD-2 con soglie calibrate su dati separati a parità di falsi allarmi.

## Replica

Dalla radice con Python 3.12 e NumPy 2.5.5, senza ottimizzazione.

~~~shell
python SPEACE-WSNE-35/test_memoria.py
python SPEACE-WSNE-35/replica.py
~~~

La replica offline rigenera le etichette e confronta tre CSV e il riepilogo byte per byte. Verifica inoltre le proposte CPM01 e il test primario. Per ripetere fisicamente l’addestramento seguire il [manuale](metodo.md). I registri contengono le probabilità e le letture grezze. I pesi lenti sono rigenerati durante una nuova raccolta.

[Generatore](dati.py) · [Esperimento](esperimento35.py) · [Analisi](analisi.py) · [Blocchi](blocchi) · [Costi](costi.csv) · [Regimi e rumore](contesti.csv) · [Addestramento](addestramento.csv)
