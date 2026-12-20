# SPEACE-WSNE-34 · Riattivazione anticipatoria, riconoscimento probabilistico dei contesti e validazione causale del recupero delle esperienze

EARLY-RETURN-META recupera la memoria in 10 sequenze strutturate su 10, otto entro il ciclo 31. CAUSAL-RETURN-META non autorizza recuperi. Rispetto a RESET-META, la sua MSE al ritorno aumenta dello 0,15% (p = 1). Il criterio primario fallisce.

[Protocollo prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/f3956ff28eea461892fb519b432bb10fdfcd200c) · [PDF](Manuale-WSNE-34.pdf) · [Word](Manuale-WSNE-34.docx) · [Procedura e formule](metodo.md) · [Risultati](risultati.json) · [Studio separato ParaTTT](paraTTT.md)

## Quanto si anticipa il recupero?

In STR l’ordine dei cambiamenti delle regole si ripete ai cicli 8–17, si concentra su una funzione ai cicli 18–27 e torna al motivo iniziale ai cicli 28–37. IID usa estrazioni indipendenti. Tutti i metodi azzerano la regressione temporale alla rilevazione del cambio, al ciclo 22 nei dieci casi STR. Solo RESET scarta la politica. La rete FG, il saldo e le protezioni sinaptiche continuano a evolvere.

| Strategia | Condizione | Recuperi STR al 31 / al 34 | Recuperi IID | Azioni modificate in STR | MSE STR 28–37 | MSE IID 28–37 |
|---|---|---:|---:|---:|---:|---:|
| RESET-META | Nessun recupero | 0 / 0 | 0 | 0 | 0,0049040 | 0,0047607 |
| TIMER-META | Attesa di 9 cicli | 10 / 0 | 1 | 1 | 0,0049081 | 0,0047571 |
| RETURN-META | Cinque segnali | 0 / 9 | 0 | 3 | 0,0049181 | 0,0047301 |
| EARLY-RETURN-META | Tre segnali e soglia 0,80 | 8 / 2 | 1 | 3 | **0,0048865** | **0,0046393** |
| CAUSAL-RETURN-META | Stessa soglia e vantaggio positivo | 0 / 0 | 0 | 0 | 0,0049116 | 0,0047225 |

Le due colonne temporali contano eventi distinti su dieci semi. Le azioni modificate confrontano la scelta immediata con quella della regressione precedente alla stessa estrazione. EARLY attende in media 3,6 cicli dal ritorno, contro 6 nei nove recuperi di RETURN. Nel confronto esplorativo con RESET, EARLY riduce la MSE al ritorno dello 0,36% (p = 0,50). Le medie non dimostrano superiorità.

## Che cosa ha impedito il recupero causale?

Il riconoscimento assegna al successore previsto probabilità 0,90 e a ciascuna alternativa 0,05. A priori equiprobabili, due transizioni coerenti contro un modello uniforme danno 0,87937. Solo questa combinazione supera la soglia. Il punteggio dipende dalle ipotesi e non è calibrato empiricamente.

Su 19 aperture idonee di CAUSAL, 18 in STR e una in IID, nove avevano la stessa probabilità di rilascio con le due politiche. Altre sei producevano gli stessi passi con entrambe le riserve. Le quattro prove rimanenti riguardavano tre semi e riducevano tutte la probabilità di rilascio da 0,75 a 0,25. Su due copie indipendenti dello stesso modello, con lotti e indici comuni, si confrontano le riserve di 56 e 48 passi per ciclo futuro. Il vantaggio atteso è la differenza delle probabilità di rilascio moltiplicata per la differenza di MSE tra riserva alta e bassa.

| Seme STR | Ciclo | Guadagno stimato | Campione indipendente |
|---|---:|---:|---:|
| 3710 | 31 | −0,002016 | −0,002266 |
| 3710 | 34 | −0,000788 | −0,000612 |
| 3708 | 34 | −0,000717 | −0,000702 |
| 3707 | 34 | −0,002221 | −0,002046 |

Entrambi i campioni usano 192 esempi per funzione presente. Solo il primo decide. Il secondo conferma il segno nei quattro casi. La prova misura un effetto atteso tramite la riserva in un ciclo standardizzato senza arresti automatici. Restano da verificare i casi favorevoli, gli effetti differiti e il ramo positivo su dati reali. Un test sintetico verifica il recupero anche quando il secondo campione ha segno opposto.

![Stato e verifiche della memoria](effetti.svg)

## Test principale

In STR, CAUSAL contro RESET ai cicli 28–37 produce nove pareggi e un peggioramento. Differenza media +0,00000759, intervallo bootstrap descrittivo al 95% da 0 a +0,00002278. Il test esatto conta 1.024 combinazioni su 1.024. Mancano la riduzione del 2%, p ≤ 0,05 e almeno otto recuperi entro il ciclo 31. Rispettati i vincoli su IID, errore globale, energia e passi. Omettendo a turno un seme, la variazione della MSE va da 0 a +0,18% e quella dei joule da −1,43% a +1,09%. L’assenza di recuperi impedisce di stimare il beneficio di una riattivazione accettata da CAUSAL.

## Energia e precisione

| Metodo | MSE globale | MSE finale | Prima del rientro | J lordi medi | Mediana J | J netti stimati | Secondi | CPM01 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RESET | 0,0055302 | 0,0047753 | 0,0102982 | 130,12 | 119,21 | 31,57 | 6,74 | 0,787350 |
| TIMER | 0,0055227 | 0,0047841 | 0,0102875 | 132,18 | 120,42 | 31,01 | 6,70 | 0,787629 |
| RETURN | 0,0055167 | 0,0047875 | 0,0102882 | 129,38 | 119,00 | 28,95 | 6,72 | 0,787833 |
| EARLY | **0,0054996** | **0,0047063** | **0,0102862** | **127,26** | 118,83 | 29,68 | 6,65 | **0,789851** |
| CAUSAL | 0,0055256 | 0,0047744 | 0,0103152 | 130,35 | 121,12 | 29,72 | 6,84 | 0,785279 |

[CPM01](cpm34.json) preferisce EARLY. La qualità di ritorno entro MSE 0,05 è identica al 99,83%. Pesano durata ed energia. NVML registra 12.985,709 J lordi sull’intera GPU, inclusi controllore, apprendimento, test di ciclo e copie. Restano fuori CPU, riscaldamento, esame separato, serializzazione e analisi. Le prove CAUSAL costano in media 1,606 J e 30,4 passi per sequenza, già incluse nei joule. Massimo di 328 passi diagnostici su 2.880, separati dal massimo di 2.240 attivi e VOI.

La raccolta è ripartita dal blocco 9 dopo un’interruzione, conservando i primi otto blocchi verificati. Fra le due sessioni i joule medi di CAUSAL passano da 122,21 a 135,78 e RESET da 122,36 a 135,29. Fra le due metà preregistrate CAUSAL passa da 128,02 a 132,68 e RESET da 130,04 a 130,20. La differenza aggregata è +0,18% (p = 0,955). Il fondo varia da 12,13 a 23,57 W. Conservati 116 cicli con incremento nullo e quattro stime nette negative. Nessuna sequenza sopra 250 J. Interpretare con cautela le piccole differenze energetiche.

![Errori ed energia](costi.svg)

## Replica

RTX 3060 Laptop da 6 GiB, semi 3701–3710, due flussi per seme, 20 blocchi, 100 sequenze, 3.700 cicli, 1.200 finestre e 160 assenze complete per metodo. Risultati circoscritti alla rete FG su funzioni sintetiche. La generalizzazione a Theta-200M resta da verificare.

Dalla radice del progetto con Python 3.12 e NumPy 2.5.5 eseguire senza ottimizzazione.

~~~shell
python SPEACE-WSNE-34/test_piano.py
python SPEACE-WSNE-34/replica.py
~~~

I 25 test includono manomissioni delle perdite, dei tempi e delle decisioni. La replica confronta otto CSV, due grafici e le statistiche byte per byte e verifica i profili CPM01. Conservare le cartelle precedenti.

[Ambiente](hardware.json) · [Registri](blocchi) · [Esperimento](esperimento34.py) · [Politiche](piano.py) · [Analisi](analisi.py) · [Audit](bilancio.py) · [Eventi](memoria.csv) · [Scelte](interventi.csv) · [Consumi](costi.csv)
