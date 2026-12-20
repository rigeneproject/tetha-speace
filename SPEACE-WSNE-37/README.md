# SPEACE-WSNE-37 · Metacognizione decisionale, verifica preventiva delle ipotesi e regolazione adattiva della fiducia

La conferma selettiva riduce i falsi allarmi dal 40,37% al 19,38% rispetto a HYBRID-META. Perde 4,06 punti di rilevamento e consuma in media il 17,24% in più in valutazione. Il criterio energetico fallisce. CPM01 preferisce EARLY.

## Cinque metodi sulle stesse 10.240 sequenze

Ogni seme usa pesi comuni per ParaTTT e flussi separati di addestramento, calibrazione e test. EARLY propone il ritorno di A alla soglia 0,80. META può passare definitivamente a Picard ai cicli 19, 25 e 31. CONFIRM richiede che Picard confermi ogni proposta di EARLY. META-CONFIRM richiede conferma in base al rischio stimato su esempi di calibrazione, all’incertezza e al costo convenzionale della prima attivazione. Le soglie restano fisse durante il test.

| Metodo | Attiva Picard | Brier ↓ | Falsi ↓ | Rilevati ↑ | Ritardo penalizzato ↓ | J lordi ↓ | ms ↓ | CPM01 ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| EARLY | 0% | 0,11960 | 47,50% | 99,45% | 2,49 | 0,102 | 4,38 | 0,880240 |
| PARATTT-PICARD-2 | 100% | 0,11164 | 22,42% | 92,87% | 4,80 | 11,035 | 447,51 | 0,872146 |
| HYBRID-META | 48,58% | 0,11037 | 40,37% | 97,15% | 3,09 | 7,686 | 319,22 | 0,878041 |
| HYBRID-CONFIRM | 73,51% | 0,11806 | 19,36% | 92,81% | 4,83 | 8,635 | 353,08 | 0,869204 |
| HYBRID-META-CONFIRM | 73,13% | 0,11789 | 19,38% | 93,09% | 4,79 | 9,012 | 363,73 | 0,868967 |

Medie su dieci semi. Tempo ed energia per 1.024 sequenze su RTX 3060 Laptop. I ritardi sono in cicli. Ogni falso allarme conta una sola volta per sequenza negativa. CPM01 considera Brier, tempo ed energia. La sua preferenza per EARLY non include un costo esplicito dei falsi allarmi.

## Confronto principale

Differenze META-CONFIRM meno META. Intervalli descrittivi al 95% da 10.000 ricampionamenti dei dieci semi appaiati. I margini del protocollo riguardano le medie.

| Requisito | Risultato | Intervallo | Esito |
|---|---:|---:|---|
| Falsi ≤ −10 punti | −21,00 punti | da −26,60 a −15,82 | Superato |
| Test esatto sui falsi ≤ 0,05 | 2/1.024 = 0,001953125 | inversioni di segno | Superato |
| Rilevati ≥ −5 punti | −4,06 punti | da −6,68 a −2,11 | Superato |
| Brier ≤ +0,010 | +0,00752 | da +0,00438 a +0,01055 | Superato |
| Energia senza aumento | +1,325 J | da −0,832 a +3,566 | Fallito |

I falsi allarmi scendono da 2.067 a 992 su 5.120 sequenze negative, con riduzione in tutti i semi. I ritorni rilevati scendono da 4.974 a 4.766 su 5.120. Gli allarmi prematuri sui ritorni passano dal 5,27% al 2,62%. Sulle 8.355 sequenze assenti dai due flussi di sviluppo dello stesso seme il Brier medio per seme cresce da 0,12576 a 0,13387.

Il consumo aumenta in sei semi su dieci. Il test energetico esplorativo dà p = 0,289 e lascia incerto il segno dell’effetto. Escludendo un seme alla volta, la differenza media resta tra +0,638 e +1,787 J e quella dei falsi tra −22,37 e −19,03 punti. Questa verifica di sensibilità è successiva al protocollo.

## Che cosa aggiunge la selezione del rischio

| Misura aggregata | CONFIRM | META-CONFIRM |
|---|---:|---:|
| Proposte verificate | 55.017 | 33.534 |
| Proposte errate respinte | 3.682 | 3.678 |
| Proposte corrette respinte | 9.452 | 9.228 |
| Sequenze con Picard | 7.527 | 7.488 |
| Lotti Picard | 61 | 61 |

Con il 39,05% di verifiche in meno, META-CONFIRM recupera 14 rilevamenti e produce un falso allarme in più rispetto a CONFIRM. Il beneficio principale viene dalla conferma stessa. Cambia la prima attivazione di appena 44 sequenze. Picard elabora comunque tutti i 37 cicli per ogni sequenza selezionata. META raggruppa per prima apertura, le due politiche di conferma riuniscono tutte le sequenze selezionate. Il confronto dei consumi include questa differenza di implementazione.

## Misure e limiti

NVML include tutta la GPU ed esclude il consumo CPU. Energie nette medie in ordine di tabella pari a 0,033, 3,857, 2,594, 2,989 e 3,203 J. Nessuna valutazione ha stima netta negativa. Lo scarto massimo fra prefissi e uscite complete è inferiore a 0,00000024.

Addestramento medio di 179,48 J per i quattro metodi ParaTTT. META richiede altri 12,01 J per la calibrazione. La calibrazione del rischio dura appena 16,57 ms in media. Otto letture lorde sono nulle e nove stime nette negative, con medie rispettivamente di 0,138 e −0,122 J. È un limite di risoluzione. Un controllo supplementare su 64 ripetizioni per seme indica 0,211 J lordi per calibrazione, compresa la lettura dei contatori interni. I dati primari restano invariati.

Il compito è sintetico e la valutazione avviene in lotti. Per ridurre il lavoro effettivo si potrebbe verificare se un controllo economico prima della prima attivazione riduca il numero di lotti, a parità di falsi allarmi. Restano da misurare il comportamento in tempo reale e il trasferimento a reti più grandi.

## Riproduzione

[Manuale Word](Manuale-WSNE-37.docx) · [PDF](Manuale-WSNE-37.pdf) · [Formule e procedura](metodo.md) · [Protocollo prima della raccolta](https://github.com/rigeneproject/tetha-speace/commit/d3265967352f25bfe5cbcb1670b629c6f2b1174d)

Dalla radice del progetto con Python 3.12 e NumPy 2.5.5, lasciando attive le asserzioni, eseguire

~~~shell
python SPEACE-WSNE-37/test_memoria.py
python SPEACE-WSNE-37/replica.py
~~~

La replica offline legge [dieci blocchi](blocchi), rigenera i dati sintetici e verifica entrambi i sistemi ridge, la selezione delle proposte e le uscite ibride rispetto ai riferimenti salvati. Ricostruisce i CSV e il [riepilogo](risultati.json) byte per byte e verifica il test esatto e i punteggi [CPM01](cpm37.json). Una nuova raccolta richiede il [riferimento ParaTTT](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py), il [runtime](../SPEACE-WSNE-24/runtime24.py) e il modulo CPM01 locale.

- [Costi e qualità](costi.csv) contiene una riga per seme e metodo. `used_outputs` conta i cicli in cui si usa l’uscita di Picard. `activation` misura la quota di sequenze che lo attivano almeno una volta.
- [Decisioni](decisioni.csv) separa proposte, verifiche e veti per ciclo e bersaglio nelle due modalità di conferma. Una proposta con bersaglio zero include anche un allarme prematuro in una sequenza con ritorno.
- [Contesti](contesti.csv) riporta i risultati per regime e rumore. `alarm` comprende anche gli allarmi prematuri.
- [Addestramento](addestramento.csv) distingue ottimizzazione EXACT, calibrazione di META (`cal_`) e del rischio (`risk_`). Il [controllo supplementare](controllo_nvml.json) misura solo quest’ultima, senza sostituire i dati primari.
