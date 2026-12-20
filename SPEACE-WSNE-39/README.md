# SPEACE-WSNE-39 · Memoria dei costi cognitivi, ammortamento della calibrazione e autoregolazione energetica persistente

ENERGY-HOMEOSTATIC usa 26 profili su 60 e risparmia il 51,51% di energia operativa rispetto alla ricalibrazione continua. Supera il criterio congiunto. CACHED e INCREMENTAL costano meno della metà di HOMEOSTATIC. CPM01 preferisce META-CONFIRM.

## Cinque politiche in sei episodi

Dieci traiettorie indipendenti, ciascuna con sei episodi da 1.024 sequenze. Le cinque politiche condividono le 61.440 sequenze di test. Per ogni seme i pesi e la stima del rischio restano fissi. Ai due episodi centrali Picard esegue gruppi fisici di 64 righe invece di 128. Il selettore ignora la dimensione fisica. Il cambiamento interessa il lavoro della GPU e non modifica il generatore dei regimi.

| Politica | Profili medi | Brier ↓ | Falsi ↓ | Rilevati ↑ | J operativi ↓ | J completi ↓ | CPM01 ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|
| META-CONFIRM | 0 | 0,11730 | 19,12% | 93,38% | 42,87 | 167,11 | 0,868522 |
| ENERGY-AWARE-META | 6 | 0,11599 | 21,65% | 95,56% | 495,73 | 619,96 | 0,743747 |
| ENERGY-CACHED | 1 | 0,11594 | 21,34% | 95,47% | 104,42 | 228,66 | 0,850675 |
| ENERGY-INCREMENTAL | 1 | 0,11594 | 21,45% | 95,55% | 102,89 | 227,13 | 0,850854 |
| ENERGY-HOMEOSTATIC | 2,6 | 0,11589 | 21,92% | 95,69% | 240,40 | 364,63 | 0,810157 |

Joule GPU lordi medi per traiettoria di sei episodi. Il totale operativo comprende profilazioni richieste, selezione delle soglie e una valutazione per episodio. Il totale completo aggiunge 123,92 J di addestramento e 0,31 J di stima del rischio comuni. CPM01 valuta Brier, tempo e joule operativi medi per episodio. La sua graduatoria non assegna una penalità specifica ai falsi allarmi.

![Prezzo in memoria e consumo cumulativo delle cinque politiche](andamento.svg)

## Test principale

Differenze HOMEOSTATIC meno AWARE. Intervalli descrittivi al 95% da 10.000 ricampionamenti delle dieci traiettorie appaiate. I criteri pubblicati prima della raccolta riguardano le medie.

| Requisito | Risultato | Intervallo | Esito |
|---|---:|---:|---|
| Risparmio operativo ≥ 30% | −255,33 J (−51,51%) | da −294,88 a −223,78 J | Superato |
| Test energetico esatto ≤ 0,05 | 2/1.024 = 0,001953125 | inversioni di segno | Superato |
| Falsi ≤ +3 punti | +0,27 punti | da −0,22 a +0,74 | Superato |
| Rilevati ≥ −3 punti | +0,13 punti | da −0,03 a +0,30 | Superato |
| Brier ≤ +0,005 | −0,000093 | da −0,000180 a −0,000024 | Superato |

HOMEOSTATIC consuma meno di AWARE in tutte le dieci traiettorie. Includendo i costi comuni risparmia il 41,18%. I falsi allarmi salgono da 6.652 a 6.734 su 30.720 sequenze negative. I ritorni rilevati passano da 29.357 a 29.397 su 30.720. Il ritardo penalizzato scende da 4,03 a 3,97 cicli. Sulle 49.823 sequenze assenti dai due flussi di sviluppo dello stesso seme il Brier medio per episodio passa da 0,13242 a 0,13238.

## Quanto vale aggiornare la memoria

| Politica | J di profilo | J di selezione | J di valutazione | Errore relativo assoluto del prezzo | Stesse soglie di AWARE |
|---|---:|---:|---:|---:|---:|
| META-CONFIRM | 0 | 0 | 42,87 | — | — |
| AWARE | 458,46 | 1,26 | 36,01 | 0% per costruzione | 60/60 |
| CACHED | 64,63 | 2,03 | 37,76 | 22,84% | 47/60 |
| INCREMENTAL | 64,63 | 1,03 | 37,23 | 31,23% | 44/60 |
| HOMEOSTATIC | 201,83 | 1,43 | 37,13 | 25,40% | 47/60 |

Il risparmio di HOMEOSTATIC rispetto ad AWARE viene dalle misure evitate. La sola valutazione costa in media il 3,11% in più. Il prezzo misurato da AWARE è un riferimento locale soggetto a rumore. INCREMENTAL integra con peso 0,5 il consumo per lotto logico osservato durante la valutazione, che include anche EARLY e le decisioni. Nei cambiamenti brevi può inseguire un prezzo ormai superato.

HOMEOSTATIC aggiorna il profilo nell’episodio successivo se lo scarto supera il 35%. Dopo il primo episodio con gruppi da 64, otto traiettorie su dieci richiedono un profilo. Al ritorno a 128 righe, nel quinto episodio, il prezzo medio conservato è 1,53 J contro 0,92 J misurati. Solo sette delle 16 ricalibrazioni successive al profilo iniziale cambiano le soglie. Il controllo a posteriori mostra che CACHED e HOMEOSTATIC divergono da AWARE in almeno un allarme rispettivamente nel 5,92% e 6,34% delle sequenze.

Su questo orizzonte CACHED è un riferimento semplice per chi vuole conservare un prezzo. INCREMENTAL costa in media 1,53 J in meno, con intervallo da −3,56 a +0,29 J e p esplorativo pari a 0,195. Il piccolo scarto non stabilisce un vantaggio affidabile. META-CONFIRM resta il metodo meno costoso e produce meno falsi allarmi, a fronte di meno ritorni rilevati.

## Limiti della misura

Un solo profilo NVML per episodio, otto passate di Picard, viene addebitato integralmente a ogni richiedente. Le politiche che non lo richiedono non ne ricevono il valore. I costi per politica sommano finestre misurate nello stesso esperimento. Le quattro ripetizioni di valutazione sono normalizzate a una. Le operazioni di registrazione e analisi sono escluse. NVML include l’intera GPU ed esclude il consumo della CPU.

I totali operativi netti, nell’ordine della prima tabella, sono 11,34, 132,62, 29,61, 28,41 e 64,51 J. Nessun episodio ha consumo operativo netto negativo. In 202 delle 240 finestre brevi di selezione il contatore lordo non avanza e il netto stimato è negativo. Per il rischio accade in otto semi su dieci. Il controllo su 64 ripetizioni indica 0,148 J lordi per calibrazione del rischio. Questa risoluzione limita i confronti fra componenti brevi. Il protocollo non misura uso in tempo reale, persistenza tra processi o trasferimento a Theta.

## Riproduzione

[Manuale Word](Manuale-WSNE-39.docx) · [PDF](Manuale-WSNE-39.pdf) · [Formule e procedura](metodo.md) · [Protocollo pubblicato prima della raccolta](https://github.com/rigeneproject/tetha-speace/commit/e9c04d1d72282eeba80bb58bc89085cbaa35984b)

Dalla radice del progetto con Python 3.12 e NumPy 2.5.5, lasciando attive le asserzioni, eseguire

~~~shell
python SPEACE-WSNE-39/test_memoria.py
python SPEACE-WSNE-39/replica.py
~~~

La replica offline legge [dieci blocchi](blocchi), rigenera i dati sintetici e verifica il rischio ridge, la memoria dei prezzi, le scelte sulla griglia, le richieste di profilo e le uscite rispetto ai riferimenti salvati. Ricostruisce tre CSV, il [riepilogo](risultati.json) e il [grafico](andamento.svg) byte per byte e verifica il test esatto e i punteggi [CPM01](cpm39.json). Una nuova raccolta richiede il [riferimento ParaTTT](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py), il [runtime](../SPEACE-WSNE-24/runtime24.py) e il modulo CPM01 locale.

- [Costi e qualità](costi.csv) contiene una riga per seme e metodo. `total` è il costo operativo dei sei episodi, `full` include anche addestramento e calibrazione del rischio. `joules` e `seconds` sono medie operative per episodio usate da CPM01.
- [Episodi](episodi.csv) distingue il prezzo in memoria (`price`), il riferimento corrente (`unit`), il costo osservato per lotto logico (`observed`), la richiesta di aggiornamento eseguita (`request`) e il totale progressivo (`cumulative`). `same` indica la stessa coppia di soglie di AWARE. `changed` misura la quota di sequenze con almeno una decisione d’allarme diversa da AWARE. Il confronto con AWARE è diagnostico e avviene a posteriori.
- [Addestramento](addestramento.csv) separa l’ottimizzazione EXACT e la stima del rischio. Il [controllo supplementare](controllo_nvml.json) ripete la stima del rischio senza sostituire i dati primari.
