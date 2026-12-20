# SPEACE-WSNE-36 · Metacognizione temporale ibrida, attivazione selettiva di ParaTTT e autoregolazione dello sforzo computazionale

HYBRID-META ottiene il Brier migliore (0,10315). Rispetto a Picard sempre attivo risparmia il 12,40% di energia GPU e aumenta i falsi allarmi di 12,71 punti. Il criterio congiunto fallisce. CPM01 preferisce HYBRID-EVENT.

## Cinque metodi sulle stesse 10.240 sequenze

Dieci semi indipendenti, metà sequenze con ritorno, metà senza. Ogni ibrido parte da EARLY e può passare definitivamente a Picard ai cicli 19, 25 e 31. UNCERTAINTY usa l’incertezza del punteggio, EVENT la soglia d’allarme e META il vantaggio previsto da una regressione calibrata a parte.

| Metodo | Attiva Picard | Brier ↓ | Falsi ↓ | Rilevati ↑ | Ritardo penalizzato ↓ | J lordi ↓ | ms ↓ | CPM01 ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| EARLY | 0% | 0,11875 | 46,78% | 99,53% | 2,48 | 0,101 | 4,42 | 0,881090 |
| PARATTT-PICARD-2 | 100% | 0,10719 | 22,97% | 94,14% | 4,36 | 10,835 | 467,22 | 0,875999 |
| HYBRID-UNCERTAINTY | 51,94% | 0,11033 | 34,28% | 96,13% | 3,30 | 7,425 | 318,96 | 0,878161 |
| HYBRID-EVENT | 47,26% | 0,10672 | 43,07% | 98,57% | 2,77 | 7,031 | 305,44 | 0,882227 |
| HYBRID-META | 69,51% | 0,10315 | 35,68% | 96,29% | 3,41 | 9,491 | 410,13 | 0,882005 |

Tempo e consumo medi di valutazione per 1.024 sequenze su RTX 3060 Laptop. I ritardi sono in cicli. La soglia è 0,80. Basta un allarme in una sequenza negativa per contare un falso. CPM01 valuta Brier, tempo e joule, senza una penalità dedicata ai falsi allarmi. La preferenza per EVENT è di appena 0,000222 punti rispetto a META.

## Verdetto sul confronto principale

Differenze META meno Picard, con intervalli descrittivi al 95% da 10.000 ricampionamenti dei dieci semi appaiati.

| Vincolo | Risultato | Intervallo | Esito |
|---|---:|---:|---|
| Risparmio ≥ 30% | −1,344 J (−12,40%) | da −2,117 a −0,580 J | Fallito |
| Test energetico bilaterale ≤ 0,05 | 16/1.024 = 0,015625 | inversioni di segno | Superato |
| Brier ≤ +0,005 | −0,00405 | da −0,00657 a −0,00187 | Superato |
| Falsi ≤ +5 punti | +12,71 | da +9,18 a +17,52 | Fallito |
| Rilevati ≥ −5 punti | +2,15 | da +1,46 a +3,34 | Superato |

META migliora il Brier in dieci semi su dieci e consuma meno in sette. Sulle 8.357 sequenze assenti da addestramento e calibrazione del rispettivo seme, la media dei Brier per seme è 0,11701 per META e 0,12295 per Picard. Questo sottoinsieme cambia la composizione del campione.

## Quando conviene delegare

| Ciclo | Prime attivazioni META | Guadagno previsto | Guadagno osservato | Guadagno se si fosse delegato sui rifiuti |
|---|---:|---:|---:|---:|
| 19 | 3.022 | 0,03936 | 0,03143 | 0,01487 |
| 25 | 2.176 | 0,04343 | 0,04067 | 0,01303 |
| 31 | 1.920 | 0,04992 | 0,04166 | 0,00402 |

Il guadagno medio sui cicli residui supera la soglia di 0,025 nei tre gruppi scelti. META tende a sovrastimarlo. Inoltre, 1.446 delle 1.827 sequenze negative con falso allarme hanno già superato la soglia durante EARLY. Una decisione tardiva non può revocare quegli allarmi. Una prova successiva potrebbe chiedere conferma a Picard prima di emettere il primo allarme e misurare il ritardo aggiunto.

## Bilancio energetico e limiti

Le 7.118 sequenze selezionate richiedono 70 chiamate contro 80, perché ciascuna apertura forma lotti separati da massimo 128 sequenze e ricostruisce il prefisso. Il lavoro varia con le osservazioni. La soglia di costo è fissa e non riceve retroazione da NVML.

Addestramento medio di 186,53 J per i metodi con Picard, più 12,50 J di calibrazione per META. Per un solo lotto META costa quindi 208,52 J contro 197,37 J di Picard. A parità di prestazioni medie e riuso dei pesi, META recupera il costo di calibrazione dopo 9,30 lotti, quindi al decimo lotto intero.

NVML misura l’intera GPU, CPU esclusa. Le medie nette dopo sottrazione del fondo sono 0,028, 3,242, 2,198, 2,100 e 2,788 J nell’ordine della tabella. Nessuna stima di valutazione è negativa. Lo scarto massimo fra prefissi e uscite complete è 1,20 × 10⁻⁷ o inferiore. Queste misure riguardano il riconoscimento sintetico in lotti, senza inferenze sull’esecuzione online o sulle competenze della rete FG.

## Riproduzione e provenienza

[Manuale Word](Manuale-WSNE-36.docx) · [PDF](Manuale-WSNE-36.pdf) · [Procedura e formule](metodo.md) · [Protocollo pubblicato prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/9c8237dc4fb490f9b19592ddc537d71d2afa3f54)

Dalla radice con Python 3.12 e NumPy 2.5.5, senza ottimizzazione delle asserzioni, eseguire

~~~shell
python SPEACE-WSNE-36/test_memoria.py
python SPEACE-WSNE-36/replica.py
~~~

La replica offline rilegge [dieci blocchi compressi](blocchi), rigenera i dati sintetici, controlla il sistema ridge, ricostruisce le decisioni e verifica le probabilità ibride rispetto ai due riferimenti salvati. Verifica anche il test esatto e i punteggi [CPM01](cpm36.json). Per rimisurare sulla GPU servono il [riferimento ParaTTT](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py), il [runtime](../SPEACE-WSNE-24/runtime24.py) e CPM01 locale. Le impronte sono in [risultati.json](risultati.json).

- [Costi e qualità](costi.csv) contiene una riga per seme e metodo. `false_early` conta le sequenze negative con almeno un falso allarme durante EARLY, anche se seguito da altri allarmi. `realized` è il Brier risparmiato rispetto a EARLY sull’intera finestra.
- [Decisioni](decisioni.csv) separa le sequenze ancora selezionabili per ciclo e scelta. Dividere `gain_sum` per `n` per il vantaggio medio di Picard rispetto a EARLY da quel ciclo alla fine. Per i rifiuti il confronto ipotizza di restare con EARLY fino alla fine. `positive` conta i vantaggi strettamente positivi. `estimate_sum` contiene la somma delle previsioni di META.
- [Contesti](contesti.csv) riporta i risultati per regime e rumore. `alarm` comprende anche gli allarmi prematuri.
- [Addestramento](addestramento.csv) separa l’ottimizzazione EXACT e la calibrazione aggiuntiva di META. EARLY da solo non richiede nessuna delle due.

Il protocollo resta invariato. Prima della raccolta, durante la verifica sui prefissi, è stato corretto l’accesso ad aperture oltre l’ultimo ciclo disponibile. La scomposizione dei falsi allarmi e l’analisi per apertura sono esplorative.
