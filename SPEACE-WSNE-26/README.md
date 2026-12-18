# SPEACE-WSNE-26 · Metacognizione causale, valutazione del valore dell’informazione e attivazione selettiva del ragionamento controfattuale

**VOI supera i cinque criteri preregistrati rispetto a CF.** Simulare l’alternativa solo quando il valore atteso dell’informazione supera il costo stimato riduce del **61,34%** i passi Adam dei rami scartati. Il risparmio interessa tutti i dieci semi. La rete attiva esegue più aggiornamenti e il vantaggio sul totale scende all’**1,90%**. I dati energetici lasciano incerto il risparmio fisico.

[Protocollo pubblico prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/3d20d6e673ea1a54ef068d3e668929977463e935) · [Metodo](metodo.md) · [Statistiche](risultati.json) · [Decisioni](rami.csv) · [Costi](costi.csv) · [Cicli](cicli.csv) · [Assenze](assenze.csv) · [CPM01](cpm26.json)

![Passi spesi sulle alternative e copertura dei cambi di decisione a parità di contesto](costi.svg)

## Quanto lavoro si evita?

Dieci nuovi semi in due ambienti, 100 sequenze, 3.700 cicli e 770 assenze complete. La tabella riporta medie per sequenza, con 20 sequenze per metodo. La MSE prima del rientro misura due competenze intermittenti alla fine del terzo ciclo di assenza. Valori minori indicano maggiore precisione.

| Strategia | MSE prima del rientro | MSE globale | Passi attivi | Passi scartati | Passi totali | Secondi | J GPU lordi | J netti stimati |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| STEP · riserva preventiva | 0,009555 | 0,004596 | 2204,8 | 0 | **2204,8** | **6,065** | **131,01** | 37,97 |
| HIST · esiti storici | **0,009429** | **0,004543** | 2261,6 | 0 | 2261,6 | 6,231 | 133,59 | 38,29 |
| CF · simulazione sistematica | 0,009832 | 0,004729 | 2176,4 | 202,8 | 2379,2 | 6,703 | 140,08 | 35,40 |
| UNC · soglia di incertezza | 0,009815 | 0,004700 | 2241,2 | 57,2 | 2298,4 | 6,268 | 131,43 | 36,88 |
| VOI · valore atteso dell’informazione | 0,009787 | 0,004689 | 2255,6 | 78,4 | 2334,0 | 6,390 | 134,15 | 34,18 |

STEP e HIST scelgono l’azione senza simulare la seconda possibilità. Le altre tre strategie decidono se riservare 24 passi o consentire un arresto anticipato. CF valuta anche l’alternativa a ogni occasione. UNC la valuta quando la stima del beneficio è incerta. VOI considera anche quanto la stima sia vicina alla soglia decisionale e quanta energia resti disponibile. Le due reti congelate sono confrontate sugli stessi nuovi esempi dopo almeno tre cicli. La differenza identifica il beneficio locale di quella visita. Gli sviluppi successivi di un’intera traiettoria alternativa restano ignoti.

### Verifica dell’ipotesi primaria

| Criterio VOI rispetto a CF | Osservazione | Esito |
|---|---:|---|
| Ridurre di almeno il 30% i passi scartati | −61,34% | Superato |
| Test esatto bilaterale sui passi scartati con p ≤ 0,05 | 2/1024 = 0,001953 | Superato |
| Nessun aumento medio dei passi complessivi | −45,2 passi (−1,90%) | Superato |
| Incremento medio della MSE prima del rientro ≤ 0,0005 | −0,0000446 | Superato |
| Incremento medio della MSE globale ≤ 0,0002 | −0,0000403 | Superato |

Per ogni sequenza VOI risparmia 124,4 passi sui rami scartati, con intervallo bootstrap descrittivo al 95% da 98,8 a 150,0. Aumenta di 79,2 passi il lavoro attivo, assorbendo il 63,7% del risparmio. Sui passi totali l’intervallo della differenza va da −98,4 a +12,8 (p = 0,170). Il criterio sui passi totali riguarda la media osservata.

La MSE prima del rientro di VOI è 0,009777 contro 0,009852 di CF in STR e 0,009797 contro 0,009811 in IID. La differenza aggregata ha intervallo da −0,000126 a +0,000020 e p = 0,391. Il rispetto dei margini operativi non dimostra superiorità o equivalenza statistica. I confronti secondari sono esplorativi.

## Quali informazioni si perdono?

| Esecuzioni reali | Scelte | Rami aperti | Saltati | Esiti maturati | Beneficio diverso da zero | Cambi di azione¹ | Passi scartati |
|---|---:|---:|---:|---:|---:|---:|---:|
| CF | 259 | 259 | 0 | 222 | 144 | 35 | 4056 |
| UNC | 257 | 49 | 208 | 48 | 26 | 16 | 1144 |
| VOI | 261 | 73 | 188 | 70 | 34 | 23 | 1568 |

¹ Si rivaluta lo stesso contesto con la stessa soglia immediatamente prima e dopo l’aggiornamento della regressione dovuto al singolo esito. Un cambio indica che la stima ha attraversato la soglia, senza garantire un miglioramento futuro.

Le simulazioni ancora aperte al termine sono 37 per CF, una per UNC e tre per VOI. Il costo resta incluso. Nessun aggiornamento deriva da esiti mancanti. Le decisioni successive possono divergere fra metodi perché cambiano sia i dati di apprendimento sia il saldo energetico.

### Confronto a parità di contesto

Sulle 259 scelte di CF si possono applicare retrospettivamente entrambi i filtri alla stessa storia. I 222 esiti maturati sono disponibili anche nei casi che un filtro avrebbe scartato.

| Filtro applicato alla storia di CF | Scelte selezionate | Esiti disponibili | Benefici diversi da zero intercettati | Cambi intercettati |
|---|---:|---:|---:|---:|
| UNC | 37/259 | 37/222 | 20/144 (13,9%) | 15/35 (42,9%) |
| VOI | 59/259 | 57/222 | 25/144 (17,4%) | 18/35 (51,4%) |

VOI intercetta tre cambi in più di UNC selezionando 22 simulazioni in più. Ne lascia fuori 17 su 35. Fra gli esiti selezionati e disponibili, produce un cambio il 31,6% per VOI e il 40,5% per UNC, contro il 15,8% per CF. Qui si misurano selezione e copertura sulla storia di CF. Non si imputano esiti ignoti alle esecuzioni reali di VOI e UNC.

## Energia e scelta del riferimento

Sulla [RTX 3060 Laptop da 6 GiB](hardware.json) NVML registra **13.404,95 J lordi** nelle 100 sequenze. Il fondo varia da 12,89 a 23,79 W. Due stime nette sono negative e 197 letture di ciclo hanno incremento nullo. Si confrontano le sequenze intere. La correlazione fra joule lordi e durata è 0,767. L’energia comprende il lavoro sulla scheda durante i 37 cicli. Non sono disponibili misure alla presa o dell’energia CPU.

- **VOI rispetto a CF** consuma 5,93 J lordi in meno per sequenza (−4,23%, p = 0,098). L’intervallo bootstrap descrittivo va da −12,52 a −0,34 J. Dopo la correzione di fondo la differenza diventa −1,22 J, con intervallo da −7,75 a +5,34 J. Le diverse verifiche invitano alla cautela.
- **UNC rispetto a CF** riduce del 71,79% i passi scartati e del 3,40% quelli complessivi. I joule lordi scendono del 6,17%, mentre la differenza netta stimata cambia segno (+1,48 J). UNC richiede meno lavoro di VOI ma intercetta meno cambi sulla storia comune.
- **STEP** ha il costo medio lordo e il tempo più bassi e riceve il punteggio migliore da CPM01. La quota di successi dopo la visita sulle regole variabili raggiunge il 100% in tutti i gruppi, quindi tempo ed energia determinano la graduatoria. **HIST** ha la minore MSE media prima del rientro e la migliore MSE all’esame bilanciato (0,029639).

Manterrei STEP e HIST come riferimenti per il lavoro ordinario. Se servono confronti controfattuali, userei UNC per contenere il lavoro e VOI per aumentare la copertura dei cambi rispetto a UNC. La conclusione riguarda la rete FG da 4.735 pesi e cinque funzioni matematiche sintetiche. Restano da verificare la calibrazione del modello gaussiano, il costo marginale delle copie e la generalizzazione a compiti più grandi.

## Riproduzione

Dalla radice con Python 3.12 e NumPy 2.5.5, senza GPU né CPM01, eseguire i test e la replica in una directory temporanea.

~~~shell
python SPEACE-WSNE-26/test_selezione.py
python SPEACE-WSNE-26/replica.py
~~~

La replica rilegge i [20 registri compressi](blocchi), ricostruisce i filtri e la regressione, ricalcola il test dai CSV e confronta i byte di sei CSV, statistiche e grafico. [feedback.csv](feedback.csv) contiene gli esiti di HIST. [rami.csv](rami.csv) comprende anche le scelte senza simulazione. Le [previsioni di assenza](previsioni.csv) usano STEP in STR per evitare di duplicare calendari identici.

Per una nuova raccolta su Windows servono PyTorch 2.9.1+cu128, una GPU CUDA con contatore cumulativo NVML e CPM01 con l’impronta pubblicata in hardware.json. Le letture fisiche influenzano le scelte. Per riprendere una raccolta interrotta eseguire esperimento26.py dalla directory temporanea stampata all’avvio, passando la directory CPM01 come argomento.

~~~powershell
$cpm = Join-Path $HOME "Desktop/GenAI Lab/CPM01"
python SPEACE-WSNE-26/replica.py --cpm $cpm
~~~

[Simulazione](esperimento26.py) · [Filtri](selezione.py) · [Analisi](analisi.py) · [Audit](verifica26.py) · [Riscontro dai CSV](controlli.py) · [Consultazione](consultazione.py) · [Replica](replica.py)
