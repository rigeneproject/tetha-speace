# SPEACE-WSNE-38 · Economia della deliberazione, attivazione computazionale sparsa e regolazione adattiva del costo della verifica

ENERGY-AWARE-META riduce i lotti Picard da 60 a 53 e il consumo GPU del 18,41% rispetto a HYBRID-META-CONFIRM. Il risparmio resta sotto il 20% richiesto. I rilevamenti aumentano di 3,07 punti e i falsi allarmi di 1,58 punti. CPM01 preferisce HYBRID-META.

## Cinque metodi sulle stesse 10.240 sequenze

Ogni seme usa pesi comuni per ParaTTT e flussi separati di addestramento, calibrazione e test. EARLY propone il ritorno di A alla soglia 0,80. META può passare definitivamente a Picard ai cicli 19, 25 e 31. CONFIRM verifica ogni proposta. META-CONFIRM decide in base al rischio, all’incertezza e al costo convenzionale della prima attivazione.

Le due nuove politiche accettano localmente le proposte a basso rischio, respingono quelle ad alto rischio e inviano a Picard solo i casi intermedi. SPARSE usa le soglie 0,15 e 0,75. ENERGY valuta 25 coppie sulla calibrazione, con una penalità fissata a 0,02 per joule previsto. Le soglie restano fisse durante il test.

| Metodo | Attiva Picard | Brier ↓ | Falsi ↓ | Rilevati ↑ | Ritardo penalizzato ↓ | J lordi ↓ | ms ↓ | CPM01 ↑ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| HYBRID-META | 55,00% | 0,10825 | 38,67% | 96,93% | 3,16 | 4,996 | 294,43 | 0,881630 |
| HYBRID-CONFIRM | 73,13% | 0,11727 | 16,86% | 91,07% | 5,02 | 5,448 | 311,29 | 0,872097 |
| HYBRID-META-CONFIRM | 71,93% | 0,11709 | 17,09% | 91,66% | 4,92 | 6,030 | 346,43 | 0,871103 |
| SPARSE-CONFIRM | 68,74% | 0,11616 | 18,63% | 94,80% | 4,27 | 5,681 | 329,85 | 0,872593 |
| ENERGY-AWARE-META | 60,05% | 0,11582 | 18,67% | 94,73% | 4,26 | 4,920 | 286,13 | 0,874404 |

Medie su dieci semi. Tempo ed energia per 1.024 sequenze su RTX 3060 Laptop. I ritardi sono in cicli. Ogni falso allarme conta una sola volta per sequenza negativa. CPM01 considera Brier, tempo ed energia. La sua preferenza per META non include un costo esplicito dei falsi allarmi.

## Confronto principale

Differenze ENERGY-AWARE-META meno HYBRID-META-CONFIRM. Intervalli descrittivi al 95% da 10.000 ricampionamenti dei dieci semi appaiati. I margini del protocollo riguardano le medie.

| Requisito | Risultato | Intervallo | Esito |
|---|---:|---:|---|
| Risparmio ≥ 20% | −1,110 J (−18,41%) | da −1,761 a −0,482 J | Fallito |
| Test energetico esatto ≤ 0,05 | 12/1.024 = 0,01171875 | inversioni di segno | Superato |
| Falsi ≤ +5 punti | +1,58 punti | da +0,08 a +3,01 | Superato |
| Rilevati ≥ −5 punti | +3,07 punti | da +0,53 a +6,70 | Superato |
| Brier ≤ +0,010 | −0,001265 | da −0,001785 a −0,000812 | Superato |

ENERGY risparmia energia in nove semi su dieci. I falsi allarmi salgono da 875 a 956 su 5.120 sequenze negative. I ritorni rilevati salgono da 4.693 a 4.850 su 5.120. Il ritardo penalizzato diminuisce di 0,65 cicli. Sulle 8.334 sequenze assenti dai due flussi di sviluppo dello stesso seme il Brier medio per seme scende da 0,13270 a 0,13145.

## Quanto lavoro si evita

| Totali su dieci semi | META-CONFIRM | SPARSE | ENERGY |
|---|---:|---:|---:|
| Proposte verificate con Picard | 32.677 | 13.873 | 12.989 |
| Veti locali | 0 | 158 | 957 |
| Sequenze con Picard | 7.366 | 7.039 | 6.149 |
| Lotti Picard | 60 | 60 | 53 |

SPARSE riduce le verifiche senza eliminare lotti. ENERGY elimina sette lotti in quattro semi. Rispetto a SPARSE risparmia il 13,39% in valutazione, con due falsi allarmi in più e quattro ritorni rilevati in meno. Delle 957 proposte respinte localmente da ENERGY, 691 erano errate e 266 corrette.

Nella simulazione esplorativa senza penalità energetica cambiano le soglie di cinque semi e i lotti salgono da 53 a 59. I falsi allarmi scendono al 17,48% e i rilevamenti al 94,39%. La simulazione riusa le uscite registrate e non fornisce nuove misure NVML. Il rischio e le soglie usano lo stesso campione di calibrazione. Il test è separato.

## Costo iniziale e limiti

Addestramento medio di 130,46 J comune ai cinque metodi. La calibrazione di META costa 7,88 J. Il rischio condiviso da META-CONFIRM, SPARSE ed ENERGY richiede 0,167 J in media. ENERGY aggiunge 61,642 J di profilazione e 0,162 J per scegliere le soglie. Il pareggio stimato rispetto a META-CONFIRM arriva dopo 55,66 valutazioni da 1.024 sequenze, quindi alla 56ª se le prestazioni restano stabili. Rispetto a SPARSE occorrono 82 valutazioni.

NVML misura l’intera GPU ed esclude il consumo CPU. Energie nette medie in ordine di tabella pari a 1,344, 1,567, 1,724, 1,589 e 1,376 J. Nessuna valutazione ha stima netta negativa. Nelle finestre brevi del rischio e della scelta delle soglie nove letture lorde su dieci per ciascuna fase sono nulle, con medie nette di −0,016 e −0,044 J. La risoluzione limita la precisione del pareggio. Ripetendo il calcolo del rischio 64 volte per seme si ottengono 0,160 J lordi per calibrazione.

Lo scarto massimo fra prefissi e uscite complete è inferiore a 0,00000030. I lotti sono costruiti a posteriori su sequenze sintetiche di 37 cicli. Non si può inferire da questi dati il costo di un sistema in tempo reale o di Theta.

## Riproduzione

[Manuale Word](Manuale-WSNE-38.docx) · [PDF](Manuale-WSNE-38.pdf) · [Formule e procedura](metodo.md) · [Protocollo pubblicato prima della raccolta](https://github.com/rigeneproject/tetha-speace/commit/7faf5ea45d51d74a5256d35827e2d396631fd339)

Dalla radice del progetto con Python 3.12 e NumPy 2.5.5, lasciando attive le asserzioni, eseguire

~~~shell
python SPEACE-WSNE-38/test_memoria.py
python SPEACE-WSNE-38/replica.py
~~~

La replica offline legge [dieci blocchi](blocchi), rigenera i dati sintetici e verifica entrambi i sistemi ridge, la griglia, le soglie e le uscite rispetto ai riferimenti salvati. Ricostruisce sei CSV e il [riepilogo](risultati.json) byte per byte e verifica il test esatto e i punteggi [CPM01](cpm38.json). Una nuova raccolta richiede il [riferimento ParaTTT](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py), il [runtime](../SPEACE-WSNE-24/runtime24.py) e il modulo CPM01 locale.

- [Costi e qualità](costi.csv) contiene una riga per seme e metodo. `used_outputs` conta i cicli in cui si usa l’uscita di Picard. `activation` misura la quota di sequenze che lo attivano almeno una volta.
- [Decisioni](decisioni.csv) separa proposte, verifiche e veti per ciclo e bersaglio nelle quattro modalità di conferma. `local` conta i veti senza chiamata a Picard nel ciclo considerato. Una proposta con bersaglio zero include anche un allarme prematuro.
- [Contesti](contesti.csv) riporta i risultati per regime e rumore. `alarm` comprende anche gli allarmi prematuri.
- [Addestramento](addestramento.csv) distingue ottimizzazione EXACT, calibrazione di META, stima del rischio, profilazione e selezione delle soglie. Il [controllo supplementare](controllo_nvml.json) ripete la stima del rischio senza sostituire i dati primari.
- [Griglia](griglia.csv) riporta le 250 valutazioni di calibrazione e le soglie scelte. [Simulazione senza costo](senza_prezzo.csv) ricostruisce gli esiti di test con il peso dei joule azzerato.
