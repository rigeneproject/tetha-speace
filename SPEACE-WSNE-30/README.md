# SPEACE-WSNE-30 · Validazione causale del meta-apprendimento, memoria delle politiche e trasferimento tra ambienti

**META non supera RANDOM.** Con le stesse estrazioni casuali, la politica che apprende da zero registra una MSE globale superiore del 2,73% al rilascio uniforme. TRANSFER-META ottiene la MSE globale media più bassa e il punteggio CPM01 più alto. Il vantaggio rispetto a RANDOM è dello 0,49% sulla MSE, con p = 0,5625. Il trasferimento resta un’ipotesi da verificare.

[Manuale PDF](Manuale-WSNE-30.pdf) · [Word con equazioni modificabili](Manuale-WSNE-30.docx) · [Procedura e formule](metodo.md) · [Protocollo pubblicato prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/102a7686518fb72c10737c2709ded117acda808f) · [Risultati completi](risultati.json)

## Disegno sperimentale

Dieci semi nuovi (3301–3310), due regimi per seme e cinque politiche per blocco, in ordine randomizzato fra blocchi ed entro blocco. Le 100 sequenze comprendono 3.700 cicli e 152 episodi completi di assenza per metodo. La rete modulare FG apprende cinque funzioni matematiche sintetiche. Tre cambiano secondo uno schema strutturato (STR) o casuale (IID), due si sospendono senza ripasso. I test e il calendario futuro restano esclusi dalle decisioni. Il trasferimento riguarda il regolatore della riserva su FG. L’esperimento non misura il trasferimento a Theta-200M.

Il tetto è di 2.240 passi Adam per sequenza, inclusi i percorsi scartati. Ogni politica protegge otto passi per ogni altra visita corrente e usa lo stesso filtro VOI per le simulazioni facoltative. La riserva in joule limita queste simulazioni. La rete attiva può proseguire anche con saldo energetico negativo.

| Politica | Stato iniziale della regressione temporale | Regola di rilascio |
|---|---|---|
| RESERVE | Assente | Mantiene 56 passi e 4 J per ciclo futuro |
| RANDOM | Nessuna memoria | Probabilità fissa 0,5 |
| META | Identità e vettore nullo | Apprende entro la sequenza |
| PERSIST-META | Dodici finestre dello stesso regime | Aggiorna la memoria sul nuovo seme |
| TRANSFER-META | Dodici finestre del regime opposto | Aggiorna la memoria sul nuovo regime |

Per ogni seme s, le due politiche con memoria leggono dal [registro WSNE-29](../SPEACE-WSNE-29/interventi.csv) il seme s − 100. Si importano le statistiche della regressione temporale. Rete, esempi, archivio, protezioni SI e modello VOI ripartono da zero. Ogni bersaglio è isolato dagli altri. Il [registro delle sorgenti](memoria.csv) documenta ciascuna associazione. La verifica indipendente ricostruisce le statistiche dai blocchi grezzi della fase precedente.

## Precisione e conservazione

| Metodo | MSE 5–12 | MSE globale 5–37 | MSE finale 33–37 | MSE prima del rientro | Passi medi |
|---|---:|---:|---:|---:|---:|
| RESERVE | 0,008224 | 0,006028 | 0,005252 | 0,012050 | 2162,0 |
| RANDOM | 0,008018 | 0,005927 | 0,005124 | 0,011927 | 2157,6 |
| META | 0,007836 | 0,006088 | 0,005337 | 0,012226 | 2142,4 |
| PERSIST-META | 0,007853 | 0,005961 | 0,005088 | 0,011931 | 2151,2 |
| TRANSFER-META | 0,007881 | 0,005897 | 0,005082 | 0,011929 | 2152,4 |

L’errore quadratico medio (MSE) è calcolato sulle cinque funzioni. L’errore di conservazione usa la fine del terzo ciclo di assenza prima del rientro. Le medie si ricavano dai [cicli](cicli.csv), dalle [assenze](assenze.csv) e dai [costi](costi.csv). Nessuna visita ha avuto disponibilità nulla. META registra un vantaggio iniziale del 2,28% su RANDOM nei cicli 5–12, poi chiude con una MSE finale superiore del 4,15%.

![Precisione per regime e consumi GPU](costi.svg)

### Test principale preregistrato

Prima media dei due flussi per seme, poi confronto sulle dieci coppie. Il test esatto bilaterale usa 1.024 combinazioni dei segni. Il bootstrap descrittivo ricampiona 10.000 volte i dieci semi mantenendo le coppie. Le differenze sono calcolate prima dell’arrotondamento.

| Criterio di META rispetto a RANDOM | Soglia | Osservato | Esito |
|---|---:|---:|---|
| Variazione della MSE globale | ≤ −5% | +2,73% | Mancato |
| Test esatto sulla MSE globale | p ≤ 0,05 | 52/1024 = 0,05078125 | Mancato |
| Incremento MSE finale | ≤ 0,0002 | +0,000213 | Mancato |
| Incremento MSE prima del rientro | ≤ 0,0005 | +0,000298 | Rispettato |
| Incremento dei joule lordi | ≤ 5% | +0,26% | Rispettato |
| Tetto per ogni sequenza | ≤ 2.240 | 2.240 al massimo | Rispettato |

META migliora in tre semi su dieci. La differenza globale media è +0,000162, con intervallo bootstrap al 95% da +0,000022 a +0,000332. Il test esatto preregistrato ha priorità sull’intervallo descrittivo. Omettendo a turno ciascun seme, la variazione globale resta tra +1,81% e +3,13%. Per la conservazione il margine è rispettato sulla media, ma il limite superiore dell’intervallo raggiunge +0,000812.

### Memoria e direzione del trasferimento

| Destinazione | META | PERSIST-META | TRANSFER-META | RANDOM |
|---|---:|---:|---:|---:|
| STR, MSE globale | 0,006082 | 0,005878 | 0,005791 | 0,005866 |
| IID, MSE globale | 0,006094 | 0,006044 | 0,006004 | 0,005987 |
| STR, MSE 5–12 | 0,007820 | 0,007860 | 0,007768 | 0,007982 |
| IID, MSE 5–12 | 0,007851 | 0,007847 | 0,007994 | 0,008055 |

Con memoria IID verso STR, TRANSFER-META precede sia META sia RANDOM sulla MSE globale. Nella direzione STR verso IID rimane dietro RANDOM. Rispetto alla memoria dello stesso regime, la memoria trasferita ottiene una media iniziale migliore su STR e peggiore su IID. Il regime è nuovo per la singola politica importata. Il laboratorio conosce già entrambi i regimi e le funzioni.

| Confronto secondario sulla MSE globale | Variazione | Semi favorevoli | p descrittivo |
|---|---:|---:|---:|
| META / RESERVE | +0,99% | 3/10 | 0,3672 |
| RANDOM / RESERVE | −1,69% | 6/10 | 0,1914 |
| PERSIST-META / META | −2,09% | 8/10 | 0,1367 |
| PERSIST-META / RANDOM | +0,59% | 4/10 | 0,6602 |
| TRANSFER-META / META | −3,13% | 9/10 | 0,0508 |
| TRANSFER-META / RANDOM | −0,49% | 6/10 | 0,5625 |
| TRANSFER-META / PERSIST-META | −1,07% | 5/10 | 0,5000 |

Confronti esplorativi senza correzione per molteplicità. L’intervallo della differenza TRANSFER-META meno RANDOM va da −0,000115 a +0,000065. Il risultato non dimostra superiorità né equivalenza.

## Le 960 assegnazioni randomizzate

Ogni politica con rilascio effettua dodici scelte per sequenza. Nei primi due cicli della finestra il rilascio riduce i tassi a 48 passi e 3,5 J. Nel terzo si ripristinano i tassi fissi. Le estrazioni uniformi coincidono per seme, flusso e finestra. Le probabilità dipendono dalla storia, tranne in RANDOM. Le differenze fra politiche comprendono frequenza e collocazione temporale dei rilasci.

| Metodo | Rilasci su 240 | Scelte diverse da RANDOM | Diverse da META | Effetto ciclo 1 | Ciclo 2 | Ciclo 3 | Media |
|---|---:|---:|---:|---:|---:|---:|---:|
| RANDOM | 120 | 0 | 65 | +0,01332 | +0,01941 | +0,01023 | +0,01432 |
| META | 133 | 65 | 0 | +0,02798 | +0,01595 | +0,00974 | +0,01789 |
| PERSIST-META | 131 | 61 | 46 | +0,03529 | +0,02053 | +0,00688 | +0,02090 |
| TRANSFER-META | 134 | 72 | 63 | +0,03564 | +0,04241 | +0,00123 | +0,02643 |

![Effetto del rilascio sulla finestra di tre cicli](effetti.svg)

La ponderazione per probabilità inversa stima l’effetto dell’assegnazione sull’utilità locale che combina errore di addestramento, passi e consumo. Per TRANSFER-META l’intervallo descrittivo sulla finestra è da +0,00356 a +0,05080. Gli altri tre includono zero. Questo segnale riguarda la scelta di liberare risorse lungo le storie di TRANSFER-META. Per misurare il vantaggio della memoria importata occorre confrontare le politiche sulla MSE dei test. I [dati per finestra](interventi.csv) permettono di distinguere i due livelli.

## Consumo GPU e graduatoria CPM01

| Metodo | Secondi | J lordi medi | J mediani | J netti stimati | J blocchi 01–10 | J blocchi 11–20 | CPM01 |
|---|---:|---:|---:|---:|---:|---:|---:|
| RESERVE | 6,537 | 150,10 | 149,26 | 42,88 | 150,75 | 149,45 | 0,78868 |
| RANDOM | 6,386 | 145,64 | 149,01 | 39,87 | 150,59 | 140,70 | 0,79144 |
| META | 6,502 | 146,01 | 147,60 | 37,58 | 147,03 | 145,00 | 0,79026 |
| PERSIST-META | 6,485 | 145,69 | 149,80 | 39,18 | 151,70 | 139,69 | 0,78937 |
| TRANSFER-META | 6,321 | 142,76 | 144,50 | 37,10 | 145,71 | 139,82 | 0,79473 |

La raccolta si è svolta in un’unica sessione sulla RTX 3060 Laptop da 6 GiB. Il contatore cumulativo NVML sincronizzato ha registrato 14.604,185 J lordi. Nessuna sequenza ha superato 250 J. Il massimo è 176,965 J. La potenza campionata una volta per ciclo ha raggiunto 32,702 W. Le letture di potenza sono diagnostiche. La misura di energia usa il contatore cumulativo sull’intera sequenza.

Il fondo varia da 13,83 a 25,74 W. In 131 cicli il contatore rimane invariato. Si conserva una stima netta negativa dovuta alla sottrazione del fondo. La misura riguarda l’intera GPU, include il caricamento della memoria ed esclude il costo storico per generarla, CPU, riscaldamento, esame separato, serializzazione e analisi. I calendari cambiano fra le due metà, quindi le differenze temporali vanno interpretate con cautela.

META consuma 0,37 J lordi in più di RANDOM (p = 0,9355). TRANSFER-META ne consuma 2,88 in meno (−1,98%, p = 0,3184, intervallo da −8,09 a +2,00 J). Il risparmio rimane incerto. [CPM01](cpm30.json) assegna il miglior punteggio a TRANSFER-META. La quota di ritorni delle regole variabili con MSE dopo la visita entro 0,05 è 99,83% per RANDOM e PERSIST-META e 100% negli altri tre casi. Il punteggio risente quindi soprattutto di tempo ed energia.

## Replica e controlli

Dalla radice del progetto con Python 3.12 e NumPy 2.5.5, senza ottimizzazione, eseguire le due istruzioni.

~~~shell
python SPEACE-WSNE-30/test_piano.py
python SPEACE-WSNE-30/replica.py
~~~

I 17 test includono scambio del regime sorgente, alterazioni delle statistiche importate, memoria indebita e aggiornamenti prematuri. La replica ricostruisce otto CSV, due grafici e le statistiche dai [20 blocchi](blocchi), confronta i file byte per byte e verifica i profili CPM01. Conservare anche i registri della fase 29. Il [manuale](metodo.md) spiega come avviare una nuova campagna con CPM01 esterno. Le nuove letture fisiche possono modificare le decisioni.

[Ambiente](hardware.json) · [Esperimento](esperimento30.py) · [Politiche](piano.py) · [Analisi](analisi.py) · [Verifica delle scelte](verifica30.py) · [Verifica della memoria](bilancio.py) · [Controllo dai CSV](controlli.py) · [Replica](replica.py)
