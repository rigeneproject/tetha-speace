# SPEACE-WSNE-39. Manuale tecnico

**Memoria dei costi cognitivi.** Il sistema riceve una sequenza di simboli e stima la probabilità che sia tornato il regime iniziale. Il [protocollo pubblico](https://github.com/rigeneproject/tetha-speace/commit/e9c04d1d72282eeba80bb58bc89085cbaa35984b) fissa il confronto prima delle misure. Il [rapporto](../SPEACE-WSNE-39/README.md) riporta i risultati.

### 1. Scegliere la configurazione

| Metodo|Quando misura il costo di Picard |
| ---|--- |
| META-CONFIRM|Non richiede un profilo. Applica la regola di rischio della fase 37. |
| ENERGY-AWARE-META|Misura di nuovo il costo in ciascuno dei sei episodi. |
| ENERGY-CACHED|Conserva il prezzo misurato nel primo episodio. |
| ENERGY-INCREMENTAL|Dopo la prima misura aggiorna il prezzo con i consumi osservati. |
| ENERGY-HOMEOSTATIC|Richiede una nuova misura quando lo scarto osservato supera il 35%. |

Il confronto principale riguarda HOMEOSTATIC e AWARE. Il costo operativo include ogni profilo richiesto, la scelta delle soglie e una valutazione per episodio. Le cinque politiche usano gli stessi pesi ParaTTT per ciascun seme.

### Che cosa persiste

Ogni politica conserva il proprio prezzo tra episodi dello stesso seme. Un nuovo seme azzera la memoria. Durante la prova restano fissi i pesi, la stima del rischio e i dati con cui confrontare le soglie. Le etichette di test servono solo alla valutazione finale.

Il [riferimento PyTorch](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py) usa scansioni sequenziali anche per Picard. La prova riguarda il riconoscimento su dati sintetici e il consumo GPU in lotti. Resta da verificare il trasferimento a Theta e alla rete FG.

## 2. Generare i regimi e codificare i segnali

Il [generatore](../SPEACE-WSNE-39/dati.py) usa NumPy con una chiave composta da seme, codice del flusso e numero 35. Per ciascun seme da 4201 a 4210 genera 4.096 sequenze per addestrare (1), 1.024 per calibrare (2) e sei gruppi da 1.024 per il test (flussi da 3 a 8). Le cinque configurazioni ricevono gli stessi dati di test.

### Costruire una sequenza di 37 cicli

1. Il regime A dura dodici cicli. Partire da uno dei tre simboli e procedere sul ciclo in direzione casuale, con incremento 1 oppure 2 modulo 3.

2. In B mantenere un simbolo casuale costante per una durata uniforme da 6 a 14 cicli. Il tratto finale inizia quindi tra il ciclo 19 e il 27 inclusi.

3. In metà dei casi tornare alla direzione iniziale con fase casuale. In un quarto passare alla direzione opposta C. Nei restanti casi estrarre simboli indipendenti uniformi. Solo nel primo caso il bersaglio diventa uno, dal primo ciclo del tratto finale.

4. Scegliere per ogni sequenza una probabilità di rumore fra 0%, 5%, 15% e 25%. Lasciare intatti i primi cinque simboli. In seguito sostituire ogni simbolo colpito con uno degli altri due, con uguale probabilità.

### Ingresso causale

Indicare con s il simbolo osservato. La direzione d si ricava dai primi due segnali. La prima posizione ha codice zero. Dal secondo ciclo calcolare il movimento relativo e convertirlo in un vettore indicatore di tre componenti.

$$
d=(s_2-s_1)\;\mathrm{mod}\; 3,\qquad z_t=d(s_t-s_{t-1})\;\mathrm{mod}\; 3
$$

Il codice 1 indica il successore atteso, 2 l’ordine contrario e 0 una ripetizione. Il modello non riceve la durata di B, il tipo di regime finale o la probabilità di rumore. Il monitoraggio inizia al ciclo 16.

## 3. Addestrare i pesi e aggiornare la memoria

L’[esecutore](../SPEACE-WSNE-39/esperimento39.py) proietta le tre componenti in 48 valori. La proiezione affine produce query, chiavi e valori di dimensione 16 con una testa. Normalizzare query e chiavi lungo l’ultima dimensione. Due matrici lente di ordine 16 sono inizializzate con valori normali standard divisi per quattro.

### Aggiornamenti nella sequenza

Lo stato rapido comprende una matrice di lettura S e due matrici per la trasformazione nascosta. Inizializzarlo a zero per ciascuna sequenza. Il fattore di decadimento è exp(−0,15). Le intensità di aggiornamento della lettura e dello strato nascosto sono 0,60 e 0,35. Usare la lettura centrata del riferimento.

Per interpretare la regola delta, indicare con h la caratteristica nascosta della chiave e con v corretto il bersaglio residuo. Il seguente aggiornamento descrive il ramo di lettura.

$$
D_t=e^{-0.15}S_{t-1},\qquad S_t=D_t+0.6h_t(v'_t-D_t^\top h_t)^\top
$$

EXACT usa anche il gradiente rispetto alla rappresentazione nascosta per la scrittura rapida. Picard aggiorna la stima di scrittura lungo l’intera sequenza con smorzamento 0,8. La stima iniziale è nulla.

$$
u^{(j+1)}=0.2u^{(j)}+0.8F(u^{(j)})
$$

### Ottimizzazione dei pesi lenti

Moltiplicare per quattro l’uscita della memoria e applicare una trasformazione affine seguita da sigmoide. Addestrare con EXACT per 32 passi Adam, 128 sequenze per passo, tasso 0,025 e norma del gradiente limitata a 1. Minimizzare l’entropia incrociata binaria media sui cicli 16–37. Durante il test disattivare il calcolo dei gradienti esterni. Gli aggiornamenti interni della memoria continuano.

## 4. Stimare il rischio di una proposta

Per ogni ciclo c dal 16 al 37, EARLY stima la probabilità di ritorno di A dalle ultime due transizioni. Se il punteggio e è inferiore a 0,80, tutti i metodi lo conservano. Quando raggiunge almeno 0,80, il sistema deve decidere se fidarsi della proposta.

### Costruire le caratteristiche

Usare e e il ciclo c diviso per 37. Sulle ultime sei transizioni e su tutte le transizioni dal ciclo 2 a c calcolare le frequenze dei movimenti 0, 1 e 2 e la frequenza dei punteggi almeno pari a 0,80. Alle dieci variabili aggiungere l’intercetta e i 55 prodotti a coppie inclusi i quadrati.

Raccogliere soltanto le proposte di calibrazione. Il bersaglio è uno se A non è ancora tornato o non tornerà. Risolvere il sistema ridge con penalità unitaria anche per l’intercetta. Limitare la stima fra zero e uno.

$$
(X^\top X+I)v=X^\top(1-y),\qquad r_t=\min(1,\max(0,X_tv))
$$

### Applicare META-CONFIRM

Aumentare il rischio stimato con un quarto della varianza di Bernoulli. Richiedere la verifica quando il valore supera la soglia di costo.

$$
r_t+0.25r_t(1-r_t)>C_t
$$

Usare 0,15 fino alla prima verifica della sequenza e 0,02 per le successive. La soglia più bassa riflette il riuso della memoria. Se si verifica, emettere il minore tra e e la previsione di Picard. Altrimenti conservare e.

Le soglie di META-CONFIRM restano fisse per tutti i sei episodi. Questo metodo fornisce un riferimento per valutare la spesa aggiuntiva delle quattro politiche che stimano un prezzo.

## 5. Ridurre le chiamate a Picard

Per le quattro politiche energetiche scegliere due soglie a e b. Per ogni proposta di EARLY applicare la regola seguente al rischio r stimato nella sezione 4. Sotto la soglia di proposta conservare EARLY.

| Rischio|Punteggio da emettere |
| ---|--- |
| r ≤ a|Accettare la proposta di EARLY. |
| a < r < b|Verificare con Picard e usare il minore dei due punteggi. |
| r ≥ b|Respingere localmente la proposta e usare 1 meno il rischio. |

### Calibrare le soglie

Usare il prezzo u disponibile per l’episodio e le uscite Picard conservate dalla prima profilazione. Valutare tutte le combinazioni di a fra 0,05 e 0,25 a passi di 0,05 e b fra 0,55 e 0,95 a passi di 0,10.

Per ogni coppia contare le sequenze N che richiedono almeno una verifica. Stimare il consumo arrotondando il numero di lotti per eccesso. Sommare la frequenza F di falsi allarmi, la quota M di ritorni mancati, il Brier B e il costo energetico ponderato.

$$
L=F+M+B+0.02\,u\left\lceil\frac{N}{128}\right\rceil
$$

Scegliere il minimo. In caso di parità preferire meno lotti, poi a e b minori. Congelare le soglie per il singolo episodio. Il coefficiente di 0,02 per joule è una scelta sperimentale. Il costo previsto trascura le operazioni comuni e conta per intero i lotti incompleti.

### Eseguire la verifica

Riunire le sequenze con verifiche in lotti logici da 128. Picard elabora una volta tutti i 37 cicli di ogni sequenza selezionata. Usare le uscite solo nei cicli richiesti. Le decisioni dipendono dal prefisso, mentre il raggruppamento avviene a posteriori.

## 6. Aggiornare la memoria dei costi

Eseguire sei episodi con gli stessi pesi. Nei primi due usare lotti da 128 righe per Picard, nei due centrali spezzarli in gruppi da 64 e negli ultimi due ripristinare 128. EARLY resta a 128. Il selettore ignora la dimensione fisica dei gruppi.

### Misurare il prezzo di riferimento

Eseguire otto passate Picard sulle 1.024 sequenze di calibrazione. Dividere i joule lordi per 64 lotti logici. Il risultato è il prezzo di riferimento per l’episodio. Un solo profilo fisico serve tutti i metodi che lo richiedono. A ciascuno addebitare l’intera misura.

AWARE richiede sempre il profilo. CACHED riusa il primo prezzo per tutti gli episodi. INCREMENTAL e HOMEOSTATIC richiedono il primo profilo e poi osservano la spesa di valutazione E divisa per il numero K di lotti logici. Se K è nullo conservare il prezzo.

$$
o_i=\frac{E_i}{K_i},\qquad u_{i+1}^{\mathrm{inc}}=0.5u_i+0.5o_i
$$

### Correggere una stima obsoleta

HOMEOSTATIC controlla la condizione seguente dopo la valutazione. Se è vera richiede un nuovo profilo all’inizio dell’episodio successivo. Altrimenti conserva il prezzo corrente.

$$
\left|\frac{o_i}{u_i}-1\right|>0.35
$$

Una richiesta dopo il sesto episodio non comporta spesa. L’osservazione include anche EARLY, le decisioni e i trasferimenti. Differisce quindi dal costo di Picard isolato. Un superamento della soglia può dipendere dal carico accessorio o dal rumore del contatore.

Ogni episodio genera un nuovo campione sintetico. La variazione controllata riguarda il modo di eseguire Picard. Non si introduce un cambiamento nella distribuzione dei regimi.

## 7. Valutare probabilità, ritardo e falsi allarmi

EARLY valuta le ultime due transizioni rispetto all’ordine iniziale. Se k delle due transizioni seguono il motivo, confrontare la loro verosimiglianza con quella di due estrazioni uniformi. Usare lo stesso peso iniziale per i due modelli.

$$
L=0.9^k\,0.05^{2-k},\qquad p=\frac{L}{L+1/9}
$$

L’[analisi](../SPEACE-WSNE-39/analisi.py) confronta per ciascun seme le probabilità p con gli indicatori y del ritorno di A. Il punteggio di Brier è migliore quando diminuisce. N indica le 1.024 sequenze dell’episodio.

$$
B=\frac{1}{22N}\sum_{i=1}^{N}\sum_{t=16}^{37}(p_{it}-y_{it})^2
$$

### Decisioni alla soglia 0,80

Per ogni sequenza senza ritorno contare un falso allarme se la soglia è raggiunta almeno una volta. Per le sequenze con ritorno registrare separatamente gli allarmi prematuri e il primo superamento dal ritorno in avanti. Una sequenza può contribuire a entrambe le categorie.

Il ritardo condizionato comprende solo i ritorni rilevati. Il ritardo penalizzato assegna ai mancati rilevamenti tutti i cicli dal ritorno fino al ciclo 37 incluso. Un allarme al primo ciclo utile ha ritardo zero.

### Test principale

Calcolare dieci differenze appaiate di energia operativa sui sei episodi, HOMEOSTATIC meno AWARE. Enumerare tutte le inversioni di segno. Per gli intervalli descrittivi ricampionare 10.000 volte i dieci semi appaiati con seme 202639.

$$
p=\frac{1}{1024}\sum_{s\in\{-1,1\}^{10}}\mathbf{1}\left(\left|\sum_i s_i\delta_i\right|\geq\left|\sum_i\delta_i\right|\right)
$$

Richiedere un risparmio sulle medie di almeno il 30% con p fino a 0,05. Consentire al massimo 0,005 in più di Brier, tre punti in più di falsi allarmi e tre in meno di rilevamenti. Tutti i vincoli devono valere insieme.

## 8. Contabilizzare le misure GPU

Usare una sola RTX 3060 Laptop da 6 GiB visibile a CUDA e corrispondente al dispositivo NVML di indice zero. Dopo il riscaldamento misurare il fondo per almeno cinque secondi prima e dopo ciascuna traiettoria. Sincronizzare CUDA a ogni lettura del contatore cumulativo in millijoule e del tempo monotono.

### Finestre di misura

Separare addestramento e calibrazione del rischio comuni. Permutare i metodi a ogni episodio con il generatore Python inizializzato a 202639 più dieci volte il seme più l’indice da zero. Misurare la scelta delle soglie una volta. Ripetere la valutazione quattro volte verificando che le uscite siano identiche.

$$
E_g=\frac{J_f-J_i}{1000R},\qquad E_n=E_g-P_{\mathrm{fondo}}\frac{T}{R}
$$

Usare R pari a quattro per la valutazione e uno per le altre finestre. Interpolare il fondo fra i centri delle finestre iniziale e finale. Conservare stime nette negative. NVML misura l’intera GPU ed esclude il consumo CPU.

Per episodio sommare valutazione, selezione delle soglie e profilo richiesto. Per ottenere il costo completo aggiungere alla somma dei sei episodi il costo comune una sola volta. Le stime per metodo combinano finestre misurate separatamente. La generazione dei dati, i riferimenti di test, la scrittura e l’analisi restano fuori misura.

### Consulenza CPM01

Usare la [consultazione](../SPEACE-WSNE-39/consultazione.py) con il modulo esterno verificato dal runtime. Per ogni politica proporre sul nodo locale la qualità media 1 meno Brier, i secondi t e i joule operativi lordi E per episodio. Verificare il punteggio restituito.

$$
Q=\frac{1-B}{1+t/30+E/3000}
$$

La graduatoria non considera direttamente la soglia di allarme o l’addestramento iniziale.

## 9. Riprodurre il confronto

Dalla radice del [repository](https://github.com/rigeneproject/tetha-speace) usare Python 3.12 e NumPy 2.5.5. La replica offline non richiede CUDA. Lasciare attive le asserzioni di Python.

~~~powershell
python SPEACE-WSNE-39/test_memoria.py
python SPEACE-WSNE-39/replica.py
~~~

La [replica](../SPEACE-WSNE-39/replica.py) legge i dieci blocchi, ricostruisce tre CSV, il grafico e il riepilogo JSON in una cartella temporanea e confronta i file byte per byte. Controlla la graduatoria CPM01 e ricalcola il test esatto. Le letture fisiche di una raccolta nuova possono differire.

### Nuova raccolta in PowerShell

Conservare le cartelle precedenti. Usare un ambiente isolato con PyTorch 2.9.1+cu128 e il modulo CPM01 locale. Scaricare il [file di riferimento](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py) in formato originale con terminatori LF. Impostare $ref sul percorso assoluto del file e $cpm sulla cartella che contiene cpm.py. Il programma controlla entrambe le impronte.

~~~powershell
$s = (Resolve-Path SPEACE-WSNE-39).Path
$work = New-Item -ItemType Directory (Join-Path $env:TEMP ([guid]::NewGuid()))
Push-Location $work
python "$s/esperimento39.py" $ref $cpm
python "$s/analisi.py"
python "$s/grafico.py"
python "$s/risoluzione.py" $cpm
python "$s/consultazione.py" $cpm
Pop-Location
~~~

Per la nuova raccolta usare l’analisi sui blocchi della cartella di lavoro. In caso di interruzione riprendere dalla stessa cartella, verificando che l’ambiente sia invariato.

### Verifiche di generalizzazione

I flussi possono produrre osservazioni identiche. La colonna novel_brier considera solo le sequenze di test assenti sia dall’addestramento sia dalla calibrazione dello stesso seme. È un controllo esplorativo che modifica la composizione del campione. Il risultato primario comprende tutti i dati.

## 10. Interpretare i risultati della fase 39

**HOMEOSTATIC risparmia il 51,51% rispetto ad AWARE.** Il confronto sui sei episodi soddisfa tutti i criteri del protocollo. Il vantaggio energetico compare in tutte le dieci traiettorie, con p pari a 0,001953125.

| Metodo|Brier|Falsi|Rilevati|J operativi |
| ---|---|---|---|--- |
| META-CONFIRM|0,11730|19,12%|93,38%|42,87 |
| ENERGY-AWARE-META|0,11599|21,65%|95,56%|495,73 |
| ENERGY-CACHED|0,11594|21,34%|95,47%|104,42 |
| ENERGY-INCREMENTAL|0,11594|21,45%|95,55%|102,89 |
| ENERGY-HOMEOSTATIC|0,11589|21,92%|95,69%|240,40 |

I joule sono medie per traiettoria di 6.144 sequenze. Le percentuali di falsi allarmi e rilevamenti hanno ciascuna un denominatore di 30.720 sequenze. Rispetto ad AWARE, HOMEOSTATIC rileva 40 ritorni in più e produce 82 falsi allarmi aggiuntivi.

### Dove si risparmia

La profilazione scende da 458,46 a 201,83 J per traiettoria. La sola valutazione passa da 36,01 a 37,13 J. Includendo anche addestramento e calibrazione del rischio il risparmio scende al 41,18%. Le finestre più brevi risentono della risoluzione di NVML.

### Quale politica scegliere

CPM01 preferisce META-CONFIRM. Questa politica spende meno e registra meno falsi allarmi. HOMEOSTATIC ha il Brier più basso e la quota di rilevamento più alta. Fra i metodi che conservano un prezzo, CACHED e INCREMENTAL costano meno della metà di HOMEOSTATIC. Il piccolo scarto fra loro non consente di stabilire una superiorità energetica affidabile.

## 11. Riconoscere il cambiamento di costo

Per ogni episodio confrontare il prezzo medio conservato da HOMEOSTATIC prima della valutazione con il prezzo corrente misurato da AWARE. Le due colonne di prezzo sono in joule per lotto logico. Le richieste includono il profilo iniziale.

| Episodio|Righe|Corrente|In memoria|Richieste su 10 |
| ---|---|---|---|--- |
| 1|128|1,01|1,01|10 |
| 2|128|0,88|1,01|0 |
| 3|64|1,70|1,01|0 |
| 4|64|1,74|1,63|8 |
| 5|128|0,92|1,53|3 |
| 6|128|0,91|1,02|5 |

Al terzo episodio il costo quasi raddoppia. Il sistema può reagire solo dopo aver elaborato il primo gruppo di test nel nuovo regime. All’episodio successivo otto traiettorie su dieci richiedono un profilo. Al quinto episodio il ritorno alle condizioni iniziali rende di nuovo obsoleto il prezzo appena appreso.

### Valutare il beneficio di una correzione

HOMEOSTATIC richiede 26 profili su 60 episodi. Delle 16 misure successive alla prima di ogni traiettoria, solo sette cambiano la coppia di soglie rispetto all’episodio precedente. CACHED e HOMEOSTATIC scelgono le stesse soglie di AWARE in 47 episodi su 60 ciascuno.

Per decidere se una nuova misura conviene occorre stimare quanto a lungo resterà utile e quanto lavoro potrà evitare. Il [rapporto completo](../SPEACE-WSNE-39/README.md) riporta i costi cumulativi, l’errore relativo del prezzo e i limiti del confronto.
