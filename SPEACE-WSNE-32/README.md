# SPEACE-WSNE-32 · Metacognizione controfattuale della memoria, validazione dell’utilità effettiva e selezione reversibile delle esperienze

REVERSIBLE-META ottiene la MSE globale media più bassa. Rispetto al trasferimento integrale il danno medio diminuisce del 44,16% (p = 0,078125) e l’energia cresce del 14,07%. Il criterio congiunto fallisce. In 17 verifiche durante la sospensione la memoria non torna vantaggiosa.

[Protocollo pubblicato prima della raccolta](https://github.com/rigeneproject/tetha-speace/commit/c436efbf35686db20d9aa0d7aa0d96afa4123774) · [Manuale PDF](Manuale-WSNE-32.pdf) · [Word](Manuale-WSNE-32.docx) · [Procedura e formule](metodo.md) · [Statistiche](risultati.json)

## Quando conviene importare esperienze?

Per ogni seme e flusso il **danno** conta solo la parte positiva della differenza di errore rispetto a LOCAL-META. Un miglioramento in un ambiente non cancella una perdita nell’altro. La MSE globale considera invece tutti gli errori sulle cinque funzioni ai cicli 5–37. Per questo la politica con il minor danno tra quelle con memoria può differire da quella con la MSE più bassa. In WSNE-31 il riferimento era RANDOM, quindi i valori del danno non sono direttamente confrontabili fra le due fasi.

| Politica | MSE globale | Danno medio | Peggiore del locale su 20 | MSE finale | MSE prima del rientro |
|---|---:|---:|---:|---:|---:|
| RANDOM | 0,0065358 | 0,0001057 | 7 | 0,0054968 | 0,0127243 |
| LOCAL-META | 0,0066035 | riferimento | — | 0,0055754 | 0,0128495 |
| TRANSFER-META | 0,0065640 | 0,0000918 | 10 | 0,0054275 | 0,0130403 |
| COUNTERFACTUAL-META | 0,0064687 | **0,0000368** | 5 | 0,0053487 | 0,0129141 |
| REVERSIBLE-META | **0,0064073** | 0,0000513 | 5 | **0,0052836** | 0,0127715 |

**Confronto primario.** REVERSIBLE-META contro TRANSFER-META. La differenza media di danno è −0,00004056 con intervallo bootstrap descrittivo al 95% da −0,00008815 a +0,00000097. Il danno scende in 6 semi su 10. Il test esatto bilaterale conta 80 combinazioni su 1.024. Superata la riduzione richiesta del 20%, rispettati i limiti di errore globale, finale e prima del rientro e il tetto di passi. Falliscono il test sul danno (p > 0,05) e il vincolo energetico (+14,07% contro il massimo di +5%). La riduzione della MSE globale del 2,39% è secondaria. Gli altri confronti sono esplorativi.

![Danno per ambiente e consumo lordo](costi.svg)

## Cosa hanno cambiato le simulazioni

RANDOM rilascia la riserva con probabilità 0,5. LOCAL-META impara dalle finestre già concluse. TRANSFER-META aggiunge sempre dodici esperienze META di WSNE-30 dal regime opposto. Le due strategie selettive possono disattivare l’intera serie storica e continuano ad apprendere sul bersaglio. La selezione opera sull’archivio come unità, senza classificare individualmente le dodici esperienze.

A ogni apertura confrontiamo le probabilità di rilascio con e senza archivio. Quando cambiano sia le probabilità sia i passi disponibili, due copie dello stesso modello provano le riserve di 56 e 48 passi per ciclo futuro. Usiamo lotti e indici comuni, senza arresti automatici o ulteriori alternative. Misuriamo la MSE su 192 esempi indipendenti per funzione presente. Il guadagno atteso è la differenza di probabilità, piena meno locale, moltiplicata per la differenza di MSE, riserva alta meno bassa. Questa stima vale per un ciclo standardizzato. Il confronto sulle sequenze complete include anche le conseguenze energetiche delle simulazioni.

| Metodo | Probabilità diverse su 240 | Prove appaiate | Favorevoli | Sfavorevoli | Finestre con memoria | Scelte diverse da TRANSFER-META |
|---|---:|---:|---:|---:|---:|---:|
| COUNTERFACTUAL-META | 102 | 50 | 15 | 35 | 48 | 50 |
| REVERSIBLE-META | 105 | 46 | 18 | 28 | 153 | 21 |

COUNTERFACTUAL-META parte locale e segue l’ultimo vantaggio informativo. REVERSIBLE-META parte con memoria piena, media a metà il punteggio precedente e il nuovo guadagno e cambia stato oltre ±0,00001. Gli esiti valgono dalla finestra successiva. Le 11 sospensioni in 11 sequenze hanno coperto 87 finestre. In 14 di queste, a parità di stato ed estrazione, l’esclusione ha cambiato l’azione rispetto alla previsione con archivio pieno. Le 17 prove da sospeso hanno dato tutte guadagno negativo. **Nessuna riattivazione osservata.** La riapertura è stata verificata solo con un test sintetico. Per valutarne l’utilità occorre un ambiente in cui la politica storica torni utile dopo una fase sfavorevole.

![Memoria attiva per finestra](effetti.svg)

## Energia e lavoro

Medie per sequenza, salvo la colonna della mediana. Il tetto di 2.240 passi copre rete attiva e alternative VOI. Le diagnosi hanno un tetto separato di 2.880 passi, con massimo osservato di 912. I joule delle copie sono già inclusi nel lordo. Il confronto riguarda sistemi con lavoro complessivo diverso.

| Metodo | Passi attivi e VOI | Passi diagnosi | J diagnosi | J lordi | Mediana J | J netti stimati | Secondi | CPM01 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RANDOM | 2166,4 | 0 | 0 | 145,50 | 142,87 | 33,09 | 6,82 | 0,783716 |
| LOCAL-META | 2187,6 | 0 | 0 | 145,73 | 146,36 | 35,36 | 6,70 | **0,786251** |
| TRANSFER-META | 2191,6 | 0 | 0 | 147,90 | 153,95 | 38,82 | 6,74 | 0,783666 |
| COUNTERFACTUAL-META | 2022,8 | 409,6 | 25,45 | 170,22 | 163,24 | 48,18 | 7,59 | 0,763578 |
| REVERSIBLE-META | 2024,4 | 384,4 | 26,01 | 168,71 | 158,72 | 43,91 | 7,61 | 0,762148 |

[CPM01](cpm32.json) preferisce LOCAL-META. La quota di ritorni con MSE entro 0,05 è compresa fra 99,83% e 100%. Con qualità quasi satura pesano soprattutto durata ed energia. La consulenza usa profili storici durante le sequenze e dati locali misurati per la classifica conclusiva.

NVML ha registrato **15.561,323 J** sull’intera GPU durante le 100 sequenze. Il lordo comprende inizializzazione, lettura dell’archivio, cicli, valutazioni e copie. Restano esterni riscaldamento, esame separato, serializzazione, analisi e classifica finale. Esclusi CPU e consumo alla presa. Il fondo misurato varia fra 13,70 e 23,51 W. Restano nei dati 147 cicli con incremento nullo e quattro stime nette negative. Le letture brevi sono imprecise.

Nel blocco 14 REVERSIBLE-META raggiunge 271,383 J (3509, IID), unico caso sopra 250 J. Fra prima e seconda metà passa da 153,65 a 183,78 J contro 146,82 e 148,98 J del trasferimento integrale. Omettendo a turno un seme, l’incremento resta fra +12,15% e +15,65% e la riduzione del danno fra 30,32% e 55,50%. Il risultato energetico resiste all’omissione del seme 3509 (+12,15%).

## Riproduzione

RTX 3060 Laptop da 6 GiB, 10 semi appaiati, 2 regimi STR e IID, 20 blocchi randomizzati, 100 sequenze, 3.700 cicli, 1.200 finestre e 150 assenze complete per metodo. La rete modulare FG apprende su cinque funzioni sintetiche. L’estensione a Theta-200M resta da verificare.

Dalla radice del progetto con Python 3.12 e NumPy 2.5.5, senza ottimizzazione.

~~~shell
python SPEACE-WSNE-32/test_piano.py
python SPEACE-WSNE-32/replica.py
~~~

I 25 test includono manomissioni di guadagni, perdite, passi e tempi. La replica ricostruisce otto CSV, due grafici e le statistiche dai [20 blocchi](blocchi), li confronta byte per byte e verifica i profili CPM01. Conservare le cartelle precedenti. Una nuova misura fisica può modificare le decisioni.

[Ambiente](hardware.json) · [Esperimento](esperimento32.py) · [Politiche](piano.py) · [Analisi](analisi.py) · [Audit](bilancio.py) · [Verifica CSV](controlli.py) · [Scelte e prove](interventi.csv) · [Consumi](costi.csv) · [Replica](replica.py)
