# SPEACE-WSNE-27 · Omeostasi metacognitiva, controllo del costo di deliberazione e redistribuzione adattiva delle risorse cognitive

**HOME-VOI riduce i passi Adam complessivi del 4,43% rispetto a VOI, ma supera il margine di errore globale.** Il criterio congiunto fallisce. Nei cicli 5–32 le due strategie hanno errori medi simili. Nei cinque cicli finali la MSE di HOME-VOI è più del doppio di quella di VOI. Anche CAP, che applica il solo tetto, mostra una perdita simile.

[Manuale Word con equazioni modificabili](Manuale-WSNE-27.docx) · [Procedura tecnica e formule](metodo.md) · [Protocollo pubblicato prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/32a543126441648f9edd85ccaa47ddefc227a4b9) · [Statistiche](risultati.json) · [Costi](costi.csv) · [Bilancio](bilancio.csv) · [CPM01](cpm27.json)

![Costo delle alternative, passi totali e MSE nei cinque cicli finali per le cinque strategie](costi.svg)

## Cinque politiche sullo stesso carico

Dieci semi nuovi, due ambienti STR e IID, 100 sequenze sulla RTX 3060 Laptop da 6 GiB e 3.700 cicli. La rete FG da 4.735 pesi affronta cinque funzioni matematiche, con 152 [assenze complete](assenze.csv) per metodo. La MSE prima del rientro misura le due competenze intermittenti alla fine del terzo ciclo assente. La MSE globale media le cinque funzioni ai cicli 5–37. Valori minori sono preferibili. Le medie hanno lo stesso peso per ciascun seme e flusso.

| Strategia | MSE prima del rientro | MSE globale | MSE cicli 33–37 | Passi attivi | Passi scartati | Passi totali |
|---|---:|---:|---:|---:|---:|---:|
| STEP · riserva preventiva | 0,008966 | 0,004727 | 0,004156 | 2113,6 | 0 | **2113,6** |
| UNC · soglia di incertezza | 0,008972 | 0,004727 | 0,004287 | 2223,2 | 58,0 | 2281,2 |
| VOI · valore atteso dell’informazione | **0,008879** | 0,004733 | 0,004283 | 2222,4 | 72,0 | 2294,4 |
| CAP · VOI con tetto rigido | 0,008903 | 0,005495 | 0,009017 | 2106,4 | 64,4 | 2170,8 |
| HOME-VOI · prezzo adattivo e riallocazione | 0,008951 | 0,005463 | 0,009002 | 2142,8 | 50,0 | 2192,8 |

STEP non simula l’alternativa. UNC la simula quando la stima del beneficio è incerta. VOI ne pesa il valore atteso rispetto al costo. CAP e HOME-VOI limitano la spesa complessiva a 2.240 passi Adam per sequenza, incluse le copie scartate. Il tetto è stato scelto fra le medie storiche di STEP e VOI in [WSNE-26](../SPEACE-WSNE-26/README.md). HOME-VOI aggiorna il costo stimato di simulazione, aumenta il prezzo se la spesa è in anticipo e può destinare finestre di otto passi alla rete attiva dopo una simulazione saltata.

## Confronto primario di HOME-VOI con VOI

| Criterio preregistrato | Osservazione | Esito |
|---|---:|---|
| Ridurre di almeno il 3% i passi complessivi | −4,43% | Superato |
| Test esatto bilaterale sui passi con p ≤ 0,05 | 36/1024 = 0,035156 | Superato |
| Rispettare il tetto in ogni sequenza | 20/20 | Superato |
| Aumento MSE prima del rientro ≤ 0,0005 | +0,000072 | Superato |
| Aumento MSE globale ≤ 0,0002 | **+0,000730** | **Mancato** |

HOME-VOI risparmia in media 101,6 passi per sequenza, 79,6 sulla rete attiva e 22 sulle alternative. Il risparmio riguarda sette semi su dieci. L’intervallo bootstrap appaiato descrittivo al 95% indica da 27,99 a 186,4 passi risparmiati. La MSE globale cresce del 15,41%, con differenza assoluta da +0,000284 a +0,001219 nello stesso tipo di intervallo. I margini sulle medie sono criteri operativi. I confronti secondari sono esplorativi.

## Dove si concentra la perdita?

| Strategia | MSE cicli 5–32 | Ciclo 33 | Ciclo 34 | Ciclo 35 | Ciclo 36 | Ciclo 37 |
|---|---:|---:|---:|---:|---:|---:|
| VOI | 0,004814 | 0,004045 | 0,004143 | 0,004354 | 0,004365 | 0,004506 |
| CAP | 0,004866 | 0,005085 | 0,007031 | 0,008173 | 0,008108 | 0,016687 |
| HOME-VOI | 0,004831 | 0,006019 | 0,006065 | 0,006005 | 0,008501 | 0,018422 |

Il confronto sugli ultimi cinque cicli era previsto nel protocollo. Il dettaglio per ciclo e la suddivisione per esaurimento sono approfondimenti descrittivi ricavabili da [cicli.csv](cicli.csv) e [controlli.py](controlli.py). Per HOME-VOI la differenza rispetto a VOI negli ultimi cinque cicli è +0,004720 (+110,2%). In STR l’errore passa da 0,004428 a 0,007214, in IID da 0,004137 a 0,010791.

- **HOME-VOI** raggiunge il tetto in 14 sequenze su 20. In 13 restano visite da effettuare a budget esaurito, 126 in totale. In queste 13 sequenze la MSE finale sui cinque cicli è 0,011325 contro 0,004688 nelle altre sette.
- **CAP** raggiunge il tetto in 11 sequenze su 20, con 105 visite senza passi disponibili. La MSE finale è 0,012981 nelle 11 sequenze e 0,004171 nelle altre nove.

I gruppi definiti dall’esaurimento possono differire anche per difficoltà. Il confronto non isola l’effetto causale di ciascuna visita mancata. CAP rispetto a VOI mostra che il solo tetto è già associato al problema finale nelle prove appaiate. HOME-VOI rispetto a CAP spende 22 passi in più e cambia la MSE finale di appena −0,000014. Non emerge una compensazione affidabile. Per separare aggiornamento del prezzo, pressione e riallocazione occorrerebbero ulteriori controlli.

## Quanto viene riallocato?

| Strategia | Occasioni | Rami aperti | Rami saltati | Esiti maturati | Passi sulle copie |
|---|---:|---:|---:|---:|---:|
| UNC | 250 | 52 | 198 | 51 | 1160 |
| VOI | 248 | 64 | 184 | 63 | 1440 |
| CAP | 245 | 58 | 187 | 58 | 1288 |
| HOME-VOI | 245 | 42 | 203 | 42 | 1000 |

HOME-VOI autorizza 142 visite a utilizzare credito. In 119 di queste l’arresto anticipato consente una finestra supplementare, per **952 passi riassegnati**, già inclusi nei passi attivi. Le altre 23 visite non addebitano credito. Le [scelte registrate](rami.csv) riportano prezzo, valore atteso, pressione, azione e relativo esito. Saltare un ramo non garantisce di aver risparmiato otto passi reali.

Il costo stimato parte da 0,81677 J e termina in media a 1,08844 J, con estremi 0,85791 e 1,50279 J. La durata del ramo viene moltiplicata per la potenza media del ciclo e filtrata nel tempo. Questa stima approssima la spesa del ramo e non viene aggiunta ai joule fisici. Il beneficio osservato sulle reti congelate riguarda una singola visita.

## Energia e guida alla scelta

| Strategia | Secondi | J lordi | J netti stimati | Entro budget energetico | Successi dopo la visita |
|---|---:|---:|---:|---:|---:|
| STEP | 6,414 | 145,01 | 42,18 | 14/20 | 100% |
| UNC | 6,468 | 142,16 | 39,88 | 16/20 | 100% |
| VOI | 6,580 | 143,13 | 38,58 | 16/20 | 100% |
| CAP | 6,391 | 141,50 | 38,85 | 14/20 | 98,33% |
| HOME-VOI | 6,546 | 149,18 | 44,13 | 12/20 | 98,33% |

NVML misura 14.419,48 J lordi nelle sequenze. Il fondo varia da 12,56 a 22,91 W, con una stima netta negativa. In 198 cicli il contatore rimane invariato. Usare le sequenze intere. La correlazione fra tempo e joule è 0,772. Le misure riguardano la scheda intera durante i 37 cicli, senza misura della CPU o alla presa.

**Nessun risparmio energetico dimostrato per HOME-VOI.** Rispetto a VOI si osservano +6,05 J lordi (+4,23%, p = 0,162), con intervallo descrittivo da −1,62 a +13,41 J. La differenza netta stimata è +5,56 J. Rispettare il tetto di passi non garantisce di chiudere il saldo energetico in positivo.

CPM01 assegna il punteggio maggiore a **STEP**, considerando la quota di ritorni delle regole variabili con MSE dopo la visita entro 0,05, tempo ed energia. Manterrei STEP per contenere il lavoro e VOI come riferimento per la conservazione prima del rientro. Il limite rigido senza riserva finale è sconsigliato per questo carico. La generalizzazione oltre queste funzioni sintetiche rimane da verificare.

## Riproduzione

Dalla radice del repository con Python 3.12 e NumPy 2.5.5, senza GPU o CPM01, eseguire i test negativi e la ricostruzione dai [registri](blocchi).

~~~shell
python SPEACE-WSNE-27/test_omeostasi.py
python SPEACE-WSNE-27/replica.py
~~~

Il [manuale](metodo.md) spiega anche la raccolta CUDA con CPM01 esterno, le formule e un esempio dal primo blocco. La replica controlla il profilo e confronta sei CSV, grafico e statistiche byte per byte. Una nuova esecuzione fisica può modificare le decisioni. Per le due nuove opzioni di lavoro ho esteso [train_budget](../SPEACE-WSNE-19/sforzo.py) mantenendo il comportamento predefinito delle fasi precedenti.

[Esperimento](esperimento27.py) · [Regolatore](omeostasi.py) · [Analisi](analisi.py) · [Verifica delle scelte](verifica27.py) · [Verifica del bilancio](bilancio.py) · [Previsioni](previsioni.csv) · [Replica](replica.py)
