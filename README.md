# SPEACE-WSNE · Neuroplasticità e apprendimento continuo

Le prime tre fasi studiano Theta-200M e la rappresentazione dei pesi di piccole reti. Le successive verificano ipotesi su cinque funzioni matematiche sintetiche. Nelle ultime prove la rete modulare FG apprende con risorse limitate su una RTX 3060 Laptop da 6 GiB.

**[Fase 29 · Metapianificazione causale e regolazione autonoma della riserva](SPEACE-WSNE-29/README.md)**

META riduce la MSE globale dello 0,26% rispetto a RESERVE, sotto il 5% richiesto (p = 0,852). STEPS ha la MSE media più bassa ed ENERGY il punteggio CPM01 più alto. I picchi NVML rendono incerto il risparmio energetico.

[Manuale PDF](SPEACE-WSNE-29/Manuale-WSNE-29.pdf) · [Word](SPEACE-WSNE-29/Manuale-WSNE-29.docx) · [Formule e procedura](SPEACE-WSNE-29/metodo.md) · [Protocollo prima della raccolta](https://github.com/rigeneproject/tetha-speace/commit/e686040041abd747b721c87622716e95357c588a) · [Interventi randomizzati](SPEACE-WSNE-29/interventi.csv)

![Effetto di liberare risorse lungo la finestra di tre cicli](SPEACE-WSNE-29/effetti.svg)

## Riprodurre i risultati

Conservare le cartelle allo stesso livello. Per ricostruire le statistiche salvate delle fasi 20–29 servono Python 3.12 e NumPy 2.5.5. Esempio per la fase più recente da un ambiente isolato nella radice del progetto.

~~~shell
python -m pip install numpy==2.5.5
python SPEACE-WSNE-29/test_piano.py
python SPEACE-WSNE-29/replica.py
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

## Glossario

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

This repository tracks 29 experiments on continual learning. The first three include Theta-200M. Later experiments use small networks and synthetic tasks. Study 29 compares five policies across 100 GPU runs and estimates the effects of 240 randomized reserve decisions over three cycles. GPU energy includes background activity. The results do not establish transfer to large models.
