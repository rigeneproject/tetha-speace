# SPEACE-WSNE-33 · Memoria dormiente, riconoscimento del ritorno ambientale e riattivazione autonoma delle esperienze

RETURN-META recupera la politica in 10 ritorni strutturati su 10 e in nessuno dei 10 controlli casuali. Il recupero cambia 5 azioni. Rispetto a RESET-META, la MSE al ritorno scende dell’1,50% (p = 0,21875). Il beneficio non raggiunge le soglie prestabilite.

[Protocollo pubblicato prima della raccolta](https://github.com/rigeneproject/tetha-speace/commit/0836d29a14ff8a3880dd9e5ccfa6ba69b9302502) · [Manuale PDF](Manuale-WSNE-33.pdf) · [Word](Manuale-WSNE-33.docx) · [Formule e procedura](metodo.md) · [Statistiche](risultati.json)

## Riconoscere il ritorno e misurarne l’utilità

La fase 32 non aveva osservato riattivazioni dell’archivio esterno. Qui la memoria conserva la **politica di riserva appresa nella sequenza corrente**. La rete FG, le versioni delle funzioni, le protezioni sinaptiche e il saldo energetico continuano a evolvere. Si ripristinano soltanto la matrice e il vettore della regressione temporale. Non vengono importati dati da altri semi.

Nel flusso strutturato STR, ai cicli 8–17 tre funzioni cambiano regola a turno. Ai cicli 18–27 cambia sempre la stessa. Ai cicli 28–37 torna l’ordine iniziale. Il controllo IID estrae le funzioni con reinserimento. Il controllore usa i segnali disponibili prima di ogni finestra, senza conoscere le date di transizione o gli errori sui test.

| Configurazione | Regola | Prima A | B | Ritorno di A | IID 28–37 |
|---|---|---:|---:|---:|---:|
| RANDOM | Rilascio casuale al 50% | 0,0071463 | 0,0050232 | 0,0052134 | 0,0050947 |
| LOCAL-META | Apprendimento continuo | 0,0071739 | 0,0052745 | 0,0052493 | 0,0056239 |
| RESET-META | Azzera al cambio e impara da zero | 0,0072185 | 0,0054183 | 0,0053190 | 0,0056819 |
| TIMER-META | Ripristina dopo nove cicli | 0,0071925 | 0,0052762 | **0,0051928** | 0,0058429 |
| RETURN-META | Attende il motivo iniziale | 0,0072256 | 0,0054074 | 0,0052390 | 0,0056160 |

Le colonne numeriche riportano la MSE media delle cinque funzioni su dieci semi. Un valore minore indica maggiore precisione. TIMER-META ottiene la media più bassa al ritorno di A. Il confronto esplorativo con RESET-META dà −2,37% e p = 0,125.

![Errore nel tratto finale e consumo per strategia](costi.svg)

## Dalla sospensione alla scelta

All’apertura di ogni finestra il sistema cerca cinque segnali consecutivi nella forma XYZXY, con tre simboli distinti. Considera equivalenti le rotazioni dello stesso ordine. Dopo il primo riconoscimento, tre segnali finali uguali e presenti attivano il passaggio a B. I segnali mancanti restano nella sequenza. Sono ammessi un solo accantonamento e un solo recupero.

In STR, RETURN-META congela sette finestre al ciclo 22 e le recupera al 34 in tutti i dieci casi. Il ritardo è di sei cicli dall’inizio del ritorno. La memoria include anche l’avvio e i primi cicli di B, perché il riconoscimento avviene a posteriori. In sette casi il recupero cambia la probabilità di rilascio, in cinque cambia anche l’azione con la stessa estrazione. L’ultima finestra può modificare i tassi solo ai cicli 34 e 35.

TIMER-META recupera al ciclo 31, con tre cicli di ritardo, e cambia tre azioni su dieci. In IID entrambe le politiche sospendono una volta la memoria, al seme 3605. Il timer la riapre al ciclo 34, senza modificare l’azione. RETURN-META continua ad attendere. Un singolo falso ritorno di differenza richiede ulteriori prove.

![Stato di RETURN-META nelle dodici finestre](effetti.svg)

## Esito del confronto primario

Il test comprende tutti i cicli 28–37 in STR. Rispetto a RESET-META, RETURN-META riduce la MSE in cinque semi, la aumenta in uno e la lascia invariata in quattro. La differenza media è −0,00008004 con intervallo bootstrap descrittivo al 95% da −0,00019274 a +0,00001452. Il test esatto bilaterale conta 224 combinazioni di segni su 1.024.

| Criterio preregistrato | Osservato | Esito |
|---|---:|---|
| Riduzione MSE al ritorno almeno 2% | 1,50% | Non raggiunto |
| p bilaterale al massimo 0,05 | 0,21875 | Non raggiunto |
| Recuperi validi in STR almeno 8 su 10 | 10 | Raggiunto |
| Riattivazioni IID al massimo 1 su 10 | 0 | Raggiunto |
| Incremento energetico massimo 5% | −3,05% | Raggiunto |
| Incremento MSE globale massimo 0,0002 | −0,00004953 | Raggiunto |
| Tetto per sequenza di 2.240 passi | 2.240 al massimo | Raggiunto |

**Il criterio congiunto fallisce.** Omettendo a turno un seme, la riduzione della MSE al ritorno varia dallo 0,62% al 2,06% e quella dell’energia dall’1,89% al 4,56%.

In un’analisi esplorativa, la MSE risulta già inferiore dello 0,88% ai cicli 28–33, prima del recupero. Ai cicli 34–37 il divario è del 2,46% (p = 0,375). Il saldo fisico e le utilità misurate possono far divergere due percorsi anche prima del recupero. Il confronto tra sistemi completi non permette di attribuire tutto il divario alla riattivazione. Una verifica più diretta richiederebbe di ripartire dallo stesso stato al momento della scelta e confrontare prosecuzione e recupero con più finestre disponibili.

## Energia e precisione sull’intera sequenza

| Metodo | MSE globale 5–37 | MSE prima del rientro | Passi incluse alternative | J lordi medi | Mediana J | J netti stimati | Secondi | CPM01 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RANDOM | **0,0063592** | 0,0126569 | 2142,8 | 147,99 | 148,32 | 41,79 | 6,76 | 0,783273 |
| LOCAL-META | 0,0065188 | 0,0126481 | 2131,6 | 145,85 | 143,93 | 39,86 | 6,70 | **0,784820** |
| RESET-META | 0,0065678 | 0,0126522 | 2141,6 | 150,16 | 149,63 | 37,91 | 6,96 | 0,777324 |
| TIMER-META | 0,0065149 | 0,0125423 | 2160,8 | **143,84** | 146,47 | 34,45 | 6,75 | 0,784366 |
| RETURN-META | 0,0065182 | 0,0125530 | 2164,0 | 145,58 | 145,38 | 35,84 | 6,76 | 0,783640 |

[CPM01](cpm33.json) preferisce LOCAL-META. La quota di ritorni delle regole variabili con MSE entro 0,05 è compresa fra 99,67% e 99,83%. Con qualità quasi satura la durata pesa molto sulla classifica. La consulenza usa profili storici durante le sequenze e dati locali per la graduatoria conclusiva.

NVML misura **14.668,469 J** sull’intera GPU durante le 100 sequenze. Il lordo comprende inizializzazione, trasferimenti, apprendimento, controllore, alternative VOI e test di ciclo. Restano esterni riscaldamento, esame separato, serializzazione, analisi e classifica finale. La CPU e la presa non sono misurate. Il fondo varia fra 14,07 e 25,02 W. Conservati 110 cicli con incremento nullo e tre stime nette negative. Nessuna sequenza supera 250 J. Il massimo è 210,305 J. Nelle due metà della raccolta RETURN-META passa da 149,94 a 141,22 J e RESET-META da 153,23 a 147,09 J. La differenza energetica media di −4,58 J ha un intervallo bootstrap da −11,51 a +2,97 J.

## Riproduzione

RTX 3060 Laptop da 6 GiB, semi 3601–3610, due flussi per seme, 20 blocchi randomizzati, 100 sequenze, 3.700 cicli, 1.200 finestre e 152 assenze complete per metodo. I risultati riguardano la rete modulare FG su funzioni sintetiche. Resta da verificare la generalizzazione a Theta-200M.

Dalla radice del progetto con Python 3.12 e NumPy 2.5.5, senza ottimizzazione.

~~~shell
python SPEACE-WSNE-33/test_piano.py
python SPEACE-WSNE-33/replica.py
~~~

I 23 test includono rotazioni, segnali mancanti, riapertura prematura e alterazione delle statistiche. La replica ricostruisce otto CSV, due grafici e le statistiche dai [20 blocchi](blocchi), li confronta byte per byte e verifica i profili CPM01. Conservare le cartelle precedenti. Il [manuale](metodo.md) descrive anche come ripetere la misura fisica.

[Ambiente](hardware.json) · [Esperimento](esperimento33.py) · [Politiche](piano.py) · [Analisi](analisi.py) · [Audit](bilancio.py) · [Verifica CSV](controlli.py) · [Eventi di memoria](memoria.csv) · [Scelte](interventi.csv) · [Consumi](costi.csv) · [Replica](replica.py)
