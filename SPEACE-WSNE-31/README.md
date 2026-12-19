# SPEACE-WSNE-31 · Memoria metacognitiva selettiva, trasferimento adattivo e prevenzione del trasferimento negativo

**La selezione autonoma non ha ridotto il danno medio.** Rispetto al trasferimento integrale, AUTONOMOUS-META registra un incremento del 17,46% (p = 0,625). Ha escluso la memoria per il resto della sequenza in 6 casi su 20 e l’ha riattivata quattro volte dopo azzeramenti temporanei. RANDOM ottiene la MSE globale media più bassa e il punteggio CPM01 più alto.

[Manuale PDF](Manuale-WSNE-31.pdf) · [Word con equazioni modificabili](Manuale-WSNE-31.docx) · [Procedura e formule](metodo.md) · [Protocollo pubblicato prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/9dcc7a50f00331da9e57a8b5f15a36ab8437998d) · [Statistiche complete](risultati.json)

## Come misurare il danno

Per ogni seme e flusso calcolare la differenza tra la MSE globale della politica e quella di RANDOM. Conservare la differenza se positiva, altrimenti registrare zero. Mediare poi i due flussi per seme. Un guadagno in un ambiente non cancella la perdita nell’altro. RANDOM ha danno nullo per definizione e funge da riferimento.

$$
H_{i,f,g}=\max(0,\mathrm{MSE}_{i,f,g}-\mathrm{MSE}_{i,f,\mathrm{RANDOM}})
$$

Questa misura descrive l’eccesso di errore rispetto al rilascio casuale. Include anche l’effetto dell’apprendimento locale, assente in RANDOM. Per attribuire un peggioramento alla sola memoria importata occorrerebbe un ulteriore controllo che apprenda da zero senza importare dati.

| Politica | Danno medio | Sequenze peggiori di RANDOM | MSE 5–12 | MSE globale 5–37 | MSE finale 33–37 | MSE prima del rientro |
|---|---:|---:|---:|---:|---:|---:|
| RANDOM | Riferimento | — | 0,006708 | 0,005199 | 0,004482 | 0,009697 |
| TRANSFER-META | 0,0001461 | 10/20 | 0,006551 | 0,005210 | 0,004599 | 0,009695 |
| WEIGHTED-TRANSFER | 0,0001636 | 11/20 | 0,006584 | 0,005294 | 0,004698 | 0,009892 |
| GATED-TRANSFER | 0,0001656 | 11/20 | 0,006578 | 0,005300 | 0,004676 | 0,009831 |
| AUTONOMOUS-META | 0,0001716 | 12/20 | 0,006632 | 0,005323 | 0,004737 | 0,009875 |

Le medie provengono dai [cicli](cicli.csv), dalle [assenze](assenze.csv) e dai [costi per sequenza](costi.csv). La MSE misura l’errore quadratico medio sulle cinque funzioni. La conservazione si valuta alla fine del terzo ciclo di assenza, prima della visita di ritorno. Tutte le politiche con memoria precedono RANDOM nei cicli 5–12. Il vantaggio iniziale non si mantiene nella media globale.

### Test principale preregistrato

Confronto fra AUTONOMOUS-META e TRANSFER-META sui dieci semi appaiati. I margini operativi sono calcolati sulle medie prima dell’arrotondamento.

| Criterio | Soglia | Osservato | Esito |
|---|---:|---:|---|
| Variazione del danno medio | ≤ −20% | +17,46% | Mancato |
| Test bilaterale esatto sul danno | p ≤ 0,05 | 640/1024 = 0,625 | Mancato |
| Incremento MSE globale | ≤ 0,0002 | +0,000113 | Rispettato |
| Incremento MSE finale | ≤ 0,0002 | +0,000138 | Rispettato |
| Incremento MSE prima del rientro | ≤ 0,0005 | +0,000180 | Rispettato |
| Variazione dei joule lordi | ≤ +5% | +0,32% | Rispettato |
| Tetto per ogni sequenza | ≤ 2.240 passi | 2.240 al massimo | Rispettato |

Il danno diminuisce in due semi, resta uguale in due e aumenta in sei. La differenza media è +0,0000255. L’intervallo bootstrap descrittivo al 95% va da −0,0000724 a +0,0001134 su 10.000 ricampionamenti dei semi. Omettendo a turno ciascun seme, la variazione relativa va da −2,20% a +85,08%. Il campione lascia incerta la dimensione dell’effetto. Il rispetto dei margini sulle medie non stabilisce equivalenza.

## Direzione del trasferimento

| Politica | Danno IID → STR | Danno STR → IID | Variazione complessiva rispetto al trasferimento integrale | p sul danno |
|---|---:|---:|---:|---:|
| TRANSFER-META | 0,0002599 | 0,0000323 | — | — |
| WEIGHTED-TRANSFER | 0,0002572 | 0,0000700 | +11,96% | 0,6719 |
| GATED-TRANSFER | 0,0002767 | 0,0000545 | +13,35% | 0,2969 |
| AUTONOMOUS-META | 0,0002470 | 0,0000962 | +17,46% | 0,6250 |

Nella destinazione strutturata (STR) la politica autonoma riduce il danno medio di circa 0,000013 rispetto al trasferimento integrale. Nella destinazione casuale (IID) lo aumenta di circa 0,000064. Le direzioni e i confronti secondari sono descrittivi, senza correzioni per confronti multipli. Le statistiche per seme sono in [risultati.json](risultati.json).

![Danno medio per regime di destinazione e consumo GPU](costi.svg)

## Quale memoria viene usata

Per il seme s ciascuno dei quattro metodi con memoria importa i dati della politica META al seme s − 100 nel regime opposto dai [blocchi WSNE-30](../SPEACE-WSNE-30/blocchi). Si trasferiscono le statistiche di dodici finestre e la serie dei segnali di cambiamento. La rete FG, il modello locale del valore dell’informazione, le protezioni SI e gli esempi ripartono da zero. Nessun test orienta le decisioni. Il [registro delle sorgenti](memoria.csv) documenta ciascuna associazione.

- **RANDOM** rilascia risorse con probabilità 0,5, senza memoria né aggiornamento della politica temporale.
- **TRANSFER-META** assegna peso uno a tutti gli esempi storici.
- **WEIGHTED-TRANSFER** pesa l’archivio secondo la somiglianza fra segnali mancanti e ripetizioni a distanza di uno e tre cicli.
- **GATED-TRANSFER** usa la memoria solo se, sugli esiti precedenti, la previsione con memoria ha un vantaggio positivo rispetto a quella locale.
- **AUTONOMOUS-META** attenua il peso di similarità quando il vantaggio peggiora. Dopo due aggiornamenti consecutivi con vantaggio ≤ −0,025 esclude l’archivio esterno e continua a imparare localmente.

| Politica | Peso medio | Finestre a peso zero | Rilasci su 240 | Scelte diverse dal trasferimento integrale |
|---|---:|---:|---:|---:|
| RANDOM | — | — | 120 | 67 |
| TRANSFER-META | 1,000 | 0 | 125 | 0 |
| WEIGHTED-TRANSFER | 0,348 | 0 | 124 | 25 |
| GATED-TRANSFER | 0,708 | 70 | 105 | 28 |
| AUTONOMOUS-META | 0,264 | 51 | 117 | 42 |

Per AUTONOMOUS-META, 44 delle 51 finestre con peso zero iniziano dopo un’esclusione definitiva. Nel blocco 05, seme 3408 in STR, al ciclo 4 il peso scende a zero e al ciclo 7 risale a 0,381. Nel blocco 02, seme 3401 in IID, il vantaggio è −0,0800 e poi −0,0844. Dal ciclo 7 l’esclusione rimane attiva. Le due traiettorie sono verificabili in [interventi.csv](interventi.csv).

![Peso attribuito alla memoria e sequenze con esclusione definitiva](effetti.svg)

### Effetto locale di liberare risorse

Ogni politica effettua dodici scelte per sequenza usando le stesse estrazioni uniformi a parità di seme, flusso e finestra. Per due cicli il rilascio riduce i tassi da 56 passi e 4 J a 48 passi e 3,5 J per ciclo futuro. Il terzo ciclo ripristina i tassi fissi. La ponderazione per probabilità inversa misura l’effetto dell’assegnazione sull’utilità locale che combina errore di addestramento, passi e consumo.

| Metodo | Ciclo 1 | Ciclo 2 | Ciclo 3 | Media su tre cicli |
|---|---:|---:|---:|---:|
| RANDOM | −0,01571 | −0,00927 | +0,00398 | −0,00700 |
| TRANSFER-META | −0,00649 | −0,01008 | −0,00339 | −0,00665 |
| WEIGHTED-TRANSFER | −0,00861 | −0,01331 | +0,01369 | −0,00274 |
| GATED-TRANSFER | −0,04129 | −0,03944 | −0,01890 | −0,03321 |
| AUTONOMOUS-META | −0,01985 | −0,01642 | −0,00130 | −0,01252 |

Per GATED-TRANSFER l’intervallo descrittivo della media è da −0,06005 a −0,00984. Gli altri quattro intervalli comprendono zero. Questo confronto riguarda il rilascio sulle storie incontrate da ciascuna politica. La scelta di escludere l’archivio segue gli esiti e non è randomizzata. I dati non isolano l’effetto causale della sola esclusione.

## Energia e CPM01

| Politica | Passi medi | Secondi | J lordi medi | J mediani | J netti stimati | J blocchi 01–10 | J blocchi 11–20 | CPM01 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| RANDOM | 2128,4 | 6,620 | 142,93 | 145,63 | 35,16 | 139,25 | 146,62 | 0,78846 |
| TRANSFER-META | 2128,4 | 6,832 | 150,27 | 154,56 | 38,72 | 152,88 | 147,65 | 0,78127 |
| WEIGHTED-TRANSFER | 2139,6 | 6,821 | 151,87 | 157,66 | 42,20 | 154,37 | 149,37 | 0,78247 |
| GATED-TRANSFER | 2154,4 | 6,639 | 142,68 | 143,14 | 35,03 | 141,75 | 143,60 | 0,78679 |
| AUTONOMOUS-META | 2143,6 | 6,793 | 150,74 | 151,29 | 39,35 | 146,35 | 155,14 | 0,78197 |

Il contatore cumulativo NVML sincronizzato ha registrato 14.769,774 J sulla RTX 3060 Laptop da 6 GiB. Il massimo per sequenza è 187,17 J, sotto la soglia diagnostica di 250 J. La potenza campionata una volta per ciclo raggiunge 33,426 W. La stima del fondo va da 14,59 a 25,92 W. In 158 cicli il contatore non avanza. Due stime nette negative sono mantenute nei dati.

La misura copre l’intera GPU durante le sequenze, inclusi caricamento della memoria, simulazioni e test di ciclo. Esclude CPU, generazione storica della memoria, riscaldamento, esame separato, serializzazione e analisi. AUTONOMOUS-META registra +0,48 J lordi rispetto al trasferimento integrale (p = 0,9199, intervallo da −9,03 a +10,07 J). Nessun risparmio è dimostrato.

[CPM01](cpm31.json) indica RANDOM. Il punteggio consultivo considera qualità, tempo ed energia. La quota di ritorni delle regole variabili con MSE dopo la visita entro 0,05 raggiunge 100% in RANDOM e WEIGHTED-TRANSFER e 99,83% negli altri tre casi. GATED-TRANSFER ottiene il consumo lordo medio più basso.

## Campo di validità e replica

La prova comprende 100 sequenze, 3.700 cicli, 1.200 decisioni e 150 episodi completi di assenza per metodo. Dieci semi nuovi, due flussi per seme e cinque politiche per blocco, con ordine randomizzato fra blocchi ed entro blocco. Tre funzioni cambiano regola e due si sospendono senza ripasso. I risultati riguardano la rete modulare FG su funzioni sintetiche. La generalizzazione a Theta-200M resta da verificare.

Dalla radice del progetto con Python 3.12 e NumPy 2.5.5 eseguire senza ottimizzazione.

~~~shell
python SPEACE-WSNE-31/test_piano.py
python SPEACE-WSNE-31/replica.py
~~~

I 22 test includono alterazioni dei segnali importati, della scelta e del peso storico, riattivazione temporanea ed esclusione persistente. La replica ricostruisce otto CSV, due grafici e le statistiche dai [20 blocchi](blocchi), confronta i file byte per byte e verifica i profili CPM01. Conservare le cartelle precedenti. Il [manuale](metodo.md) descrive anche la nuova raccolta GPU con CPM01 esterno. Le nuove letture fisiche possono cambiare le scelte.

[Ambiente](hardware.json) · [Esperimento](esperimento31.py) · [Politiche](piano.py) · [Analisi](analisi.py) · [Verifica delle scelte](verifica31.py) · [Controllo della memoria](bilancio.py) · [Controllo dai CSV](controlli.py) · [Replica](replica.py)
