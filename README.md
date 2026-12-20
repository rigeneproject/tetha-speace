# SPEACE-WSNE · Neuroplasticità e apprendimento continuo

Le prime tre fasi studiano Theta-200M e la rappresentazione dei pesi di piccole reti. Le successive verificano ipotesi su cinque funzioni matematiche sintetiche. Le fasi da 35 a 39 studiano il riconoscimento dei regimi tramite ParaTTT su una RTX 3060 Laptop da 6 GiB.

**[Fase 39 · Memoria dei costi cognitivi, ammortamento della calibrazione e autoregolazione energetica persistente](SPEACE-WSNE-39/README.md)**

ENERGY-HOMEOSTATIC usa 26 profili su 60 e risparmia il 51,51% di energia operativa rispetto alla ricalibrazione continua. Supera il criterio congiunto. CACHED e INCREMENTAL costano meno della metà di HOMEOSTATIC. CPM01 preferisce META-CONFIRM.

[Manuale PDF](SPEACE-WSNE-39/Manuale-WSNE-39.pdf) · [Word](SPEACE-WSNE-39/Manuale-WSNE-39.docx) · [Formule e procedura](SPEACE-WSNE-39/metodo.md) · [Protocollo](https://github.com/rigeneproject/tetha-speace/commit/e9c04d1d72282eeba80bb58bc89085cbaa35984b) · [Misure](SPEACE-WSNE-39/costi.csv)

## Riprodurre i risultati

Conservare le cartelle allo stesso livello. Per ricostruire le statistiche salvate delle fasi 20–39 servono Python 3.12 e NumPy 2.5.5. Esempio per la fase più recente da un ambiente isolato nella radice del progetto.

~~~shell
python -m pip install numpy==2.5.5
python SPEACE-WSNE-39/test_memoria.py
python SPEACE-WSNE-39/replica.py
~~~

Una nuova raccolta richiede anche PyTorch, CUDA e NVML. I pesi di terzi e il modulo CPM01 restano esterni. Consultare il [download di Theta](SPEACE-WSNE-01/download.ps1), le [versioni](SPEACE-WSNE-01/requirements.txt) e le istruzioni della singola fase.

## Percorso sperimentale

Ogni riga sintetizza una domanda e la misura usata per valutarla. I rapporti distinguono i criteri primari dai confronti esplorativi. I valori di fasi diverse possono provenire da carichi diversi.

| Fase | Domanda | Misura | Esito sintetico |
|---|---|---|---|
| [01](SPEACE-WSNE-01/README.md) | Theta entra in 6 GiB? | Memoria e gradiente | Entrambe le prove superate |
| [02](SPEACE-WSNE-02/README.md) | Come conservare la prima funzione? | Conservazione, adattamento, generalizzazione | C conserva, nessun successo congiunto |
| [03](SPEACE-WSNE-03/README.md) | Come dosare i controesempi? | Errore e criterio del regolatore | Criterio mancato |
| [04](SPEACE-WSNE-04/README.md) | Conviene ibridare la memoria? | Riduzione di J | E manca il vantaggio richiesto |
| [05](SPEACE-WSNE-05/README.md) | Conviene adattare sempre? | MSE in ambiente variabile | L supera l’errore di F |
| [06](SPEACE-WSNE-06/README.md) | Quanto attendere tra gli aggiornamenti? | MSE sui cicli 4–10 | E2 favorevole con ripasso, criterio mancato |
| [07](SPEACE-WSNE-07/README.md) | Come proteggere senza ripasso? | Conservazione aggregata | SI ed EWC superano il criterio |
| [08](SPEACE-WSNE-08/README.md) | Quando rilasciare le protezioni? | MSE sulla regola nuova | Criterio mancato |
| [09](SPEACE-WSNE-09/README.md) | Come far maturare la protezione? | Quattro confronti primari | Tre superati |
| [10](SPEACE-WSNE-10/README.md) | Come separare le funzioni? | MSE ai cambi e al rientro | FG preferibile |
| [11](SPEACE-WSNE-11/README.md) | Quali parti proteggere? | Errore e persistenza | FG resta il riferimento con identità nota |
| [12](SPEACE-WSNE-12/README.md) | Il controllo autonomo stabilizza? | Cambi mantenuti | 49 su 90 con controllo completo |
| [13](SPEACE-WSNE-13/README.md) | Quando riconsolidare? | Persistenza rispetto a DA | Nessun incremento |
| [14](SPEACE-WSNE-14/README.md) | Come recuperare una versione? | Selezioni corrette | A16 ottiene 1920 su 1920 |
| [15](SPEACE-WSNE-15/README.md) | Quanti moduli creare? | Posti e pesi | F2 con due posti e massimo 6501 pesi |
| [16](SPEACE-WSNE-16/README.md) | Quale versione conservare? | MSE al ritorno | UTIL ha la media minima, vantaggio incerto |
| [17](SPEACE-WSNE-17/README.md) | Come anticipare la domanda? | Errore e successi al ritorno | MIX per errore, UTIL per successi |
| [18](SPEACE-WSNE-18/README.md) | Si riconoscono regimi ricorrenti? | Due criteri predittivi | Superati, transizioni improvvise difficili |
| [19](SPEACE-WSNE-19/README.md) | Quando fermarsi? | Sforzo e consumo | Arresto adattivo favorevole |
| [20](SPEACE-WSNE-20/README.md) | Come arbitrare la fiducia? | Energia e margini di errore | META risparmia il 43,68%, limite in STR |
| [21](SPEACE-WSNE-21/README.md) | Come regolare il saldo? | Debito e conservazione | Entrambi i criteri mancati |
| [22](SPEACE-WSNE-22/README.md) | Prevedere le assenze aiuta? | MSE prima del rientro | PLAN peggiora del 30,74% su SEL |
| [23](SPEACE-WSNE-23/README.md) | Quale intervento previene l’oblio? | Errore delle funzioni sospese | AUTO fallisce, STEP promettente in esplorazione |
| [24](SPEACE-WSNE-24/README.md) | Si impara dal feedback differito? | META contro STEP su dieci semi | Criterio mancato, 5 vittorie su 10 |
| [25](SPEACE-WSNE-25/README.md) | Conviene trasferire il credito locale? | PERSIST contro CF in dieci destinazioni | Criterio mancato, 5 vittorie su 10 |
| [26](SPEACE-WSNE-26/README.md) | Quando simulare l’alternativa? | Costo dei rami e precisione di VOI rispetto a CF | Criterio superato, meno passi scartati in 10 semi su 10 |
| [27](SPEACE-WSNE-27/README.md) | Come distribuire un budget limitato? | HOME-VOI contro VOI su lavoro e precisione | Criterio mancato per la MSE globale |
| [28](SPEACE-WSNE-28/README.md) | La riserva protegge i cicli finali? | PRED-HOME contro CAP sulla MSE finale | Criterio superato, MSE finale −52,22% |
| [29](SPEACE-WSNE-29/README.md) | Quando liberare la riserva? | META contro RESERVE sulla MSE globale | Criterio mancato, MSE globale −0,26% |
| [30](SPEACE-WSNE-30/README.md) | La politica appresa supera il rilascio casuale? | META contro RANDOM e trasferimento STR/IID | Criterio mancato, MSE globale +2,73% |
| [31](SPEACE-WSNE-31/README.md) | Quando escludere una memoria? | Danno medio di AUTONOMOUS-META rispetto a TRANSFER-META | Criterio mancato, danno medio +17,46% |
| [32](SPEACE-WSNE-32/README.md) | Le prove su copie aiutano a scegliere quando trasferire? | Danno medio di REVERSIBLE-META rispetto a TRANSFER-META, con riferimento locale | −44,16%, p = 0,078125. Energia +14,07% |
| [33](SPEACE-WSNE-33/README.md) | Il recupero della politica migliora la prestazione al ritorno di A? | MSE ai cicli 28–37 in STR rispetto a RESET-META | −1,50%, p = 0,21875. Recuperi 10/10 in STR e 0/10 in IID |
| [34](SPEACE-WSNE-34/README.md) | La verifica su copie aiuta ad anticipare il recupero? | MSE ai cicli 28–37 in STR rispetto a RESET-META | +0,15%, p = 1. Nessun recupero autorizzato |
| [35](SPEACE-WSNE-35/README.md) | La memoria rapida migliora il riconoscimento? | Brier di EXACT rispetto a EARLY | −9,15%, p = 0,00390625. Consumo oltre il limite |
| [36](SPEACE-WSNE-36/README.md) | Quando conviene attivare ParaTTT? | Energia e qualità di META rispetto a Picard | −12,40% di energia, +12,71 punti di falsi allarmi |
| [37](SPEACE-WSNE-37/README.md) | Quando chiedere conferma? | Falsi allarmi di META-CONFIRM rispetto a META | −21,00 punti di falsi allarmi, +17,24% di energia |
| [38](SPEACE-WSNE-38/README.md) | Quanto lavoro si può evitare? | Energia di ENERGY rispetto a META-CONFIRM | −18,41% di energia, 53 lotti contro 60 |
| [39](SPEACE-WSNE-39/README.md) | Quando aggiornare il prezzo? | Energia operativa di HOMEOSTATIC rispetto ad AWARE | −51,51% di energia operativa e 26 profili su 60 |

## Glossario

- **Brier** è l’errore quadratico medio delle probabilità rispetto agli esiti binari.

- **CAUSAL-RETURN-META** valuta il ritorno con tre segnali e recupera la politica solo se il vantaggio stimato su copie appaiate è positivo.

- **RETURN-META** congela la regressione temporale al cambio di regime e la recupera quando riconosce la sequenza iniziale.

- **REVERSIBLE-META** verifica il beneficio dell’archivio su due copie della rete. Può sospenderlo e riattivarlo.

- **AUTONOMOUS-META** combina similarità e qualità delle previsioni. Può abbandonare una memoria dopo due segnali negativi consecutivi.

- **PERSIST-META** riutilizza la politica dello stesso regime con un altro seme. **TRANSFER-META** parte dalla politica del regime opposto.

- Nella fase 29 **STEPS** adatta il tasso dei passi, **ENERGY** quello dei joule e **META** impara dai risultati di 240 interventi randomizzati sui due tassi.

- **RESERVE** protegge una quantità fissa di passi e joule per ciclo futuro. **PRED-HOME** la aggiorna usando domanda e consumi passati.

- **CAP** limita i passi Adam complessivi. **HOME-VOI** aggiorna il costo stimato di simulazione e può riassegnare finestre da otto passi.

- **UNC** seleziona per incertezza della stima. **VOI** confronta il valore atteso dell’informazione con il costo stimato di ottenerla.

- **CF** confronta i due esiti locali. **PERSIST** conserva le statistiche del confronto per la successiva esperienza.

- **FG** indica la rete a moduli fissi per funzione con protezione globale **SI** (Synaptic Intelligence). **EWC** significa Elastic Weight Consolidation.
- **E2** regola gli aggiornamenti della memoria con un periodo refrattario di due finestre.
- **REG24** usa il riconoscimento del regime con 24 passi. **SEL** gestisce l’arresto selettivo e **STEP** può riservare 24 passi preventivi.
- **MSE** è l’errore quadratico medio. **STR** indica il flusso strutturato, **IID** quello con cambi estratti indipendentemente.
- **CPM01** propone una valutazione locale basata su qualità, tempo ed energia. **NVML** è la libreria NVIDIA usata per leggere il contatore energetico della scheda.

## English summary

This repository tracks 39 experiments on continual learning. The first three include Theta-200M. Later experiments use small networks and synthetic tasks. Study 39 evaluates persistent energy cost estimates across six episodes with changing GPU workloads. GPU energy includes background activity. The results do not establish transfer to large models.
