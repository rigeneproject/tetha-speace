# SPEACE-WSNE-36. Manuale tecnico

**Metacognizione temporale ibrida.** Il sistema riceve una sequenza di simboli e stima la probabilità che sia tornato il regime iniziale. Il [protocollo pubblico](https://github.com/rigeneproject/tetha-speace/commit/9c8237dc4fb490f9b19592ddc537d71d2afa3f54) fissa il confronto prima delle misure. Il [rapporto](../SPEACE-WSNE-36/README.md) riporta i risultati.

### 1. Scegliere la configurazione

| Metodo|Quando calcolare le previsioni con ParaTTT |
| ---|--- |
| EARLY|Mai. Usa sempre le due ultime transizioni. |
| PARATTT-PICARD-2|Sempre. Esegue due iterazioni per sequenza. |
| HYBRID-UNCERTAINTY|Se EARLY raggiunge 0,20 e resta sotto 0,80. |
| HYBRID-EVENT|Se EARLY raggiunge o supera 0,80. |
| HYBRID-META|Se il guadagno previsto in Brier supera 0,025. |

I tre ibridi decidono ai cicli 19, 25 e 31. Per esempio, con un primo intervento al ciclo 25 il sistema conserva le previsioni di EARLY fino al ciclo 24 e usa Picard dal ciclo 25 al 37. Tutti usano gli stessi pesi ParaTTT per un dato seme.

### Perimetro dell’esperimento

La quantità di lavoro dipende dalle osservazioni. La soglia di convenienza è fissa. Il sistema non modifica la soglia sulla base dei joule misurati. La prova isola il riconoscimento del regime ed esclude il recupero dei pesi di Theta e il riapprendimento della rete FG.

Il [riferimento PyTorch](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py) usa scansioni sequenziali anche per Picard. I tempi riguardano la valutazione in lotti sulla GPU locale. Occorrerebbe una misura distinta per l’esecuzione in tempo reale o con kernel ottimizzati.

## 2. Generare i regimi e codificare i segnali

Il [generatore](../SPEACE-WSNE-36/dati.py) usa NumPy con una chiave composta da seme, codice del flusso e numero 35. Per ciascun seme da 3901 a 3910 genera 4.096 sequenze per addestrare (1), 1.024 per calibrare (2) e 1.024 per il test (0). Le cinque configurazioni ricevono gli stessi dati di test.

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

L’[esecutore](../SPEACE-WSNE-36/esperimento36.py) proietta le tre componenti in 48 valori. La proiezione affine produce query, chiavi e valori di dimensione 16 con una testa. Normalizzare query e chiavi lungo l’ultima dimensione. Due matrici lente di ordine 16 sono inizializzate con valori normali standard divisi per quattro.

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

## 4. Stimare il valore di un intervento

Per ogni apertura c costruire dieci variabili. Usare il punteggio corrente di EARLY e il ciclo diviso per 37. Nelle ultime sei transizioni e in tutte le transizioni dal ciclo 2 a c calcolare le frequenze dei movimenti 0, 1 e 2 e la frequenza dei punteggi almeno pari a 0,80.

### Calibrare HYBRID-META

Aggiungere un termine costante e i 55 prodotti a coppie, inclusi i quadrati. Le tre aperture delle 1.024 sequenze di calibrazione formano 3.072 righe di X. Indicare con e e q le probabilità di EARLY e Picard. Il vantaggio osservato misura quanto si riduce l’errore medio da c in poi.

$$
g_{ic}=\frac{1}{38-c}\sum_{t=c}^{37}\left[(e_{it}-y_{it})^2-(q_{it}-y_{it})^2\right]
$$

Risolvere il sistema ridge con penalità unitaria anche per l’intercetta. Durante il test applicare i pesi invariati al solo prefisso osservato.

$$
(X^\top X+I)w=X^\top g,\qquad X_{ic}w>0.025
$$

### Eseguire la prima attivazione

Raggruppare le sequenze per prima decisione positiva. Con n sequenze in un gruppo servono tanti lotti quanti ne occorrono per contenerle a blocchi di 128, arrotondando in eccesso. Un gruppo vuoto non richiede chiamate.

Per ogni gruppo calcolare Picard su tutti i 37 cicli, incluso il prefisso che inizializza la memoria. Conservare solo le uscite dal ciclo di apertura. Verificare che troncare la sequenza a ogni apertura lasci invariate le decisioni già prese e alteri le probabilità precedenti di meno di 0,0001.

Dividere i joule medi di calibrazione per il risparmio medio per lotto di 1.024 sequenze rispetto a Picard. Se il risparmio è positivo si ottiene il numero di lotti necessario per recuperare la spesa iniziale.

## 5. Valutare probabilità, ritardo e falsi allarmi

EARLY valuta le ultime due transizioni rispetto all’ordine iniziale. Se k delle due transizioni seguono il motivo, confrontare la loro verosimiglianza con quella di due estrazioni uniformi. Usare lo stesso peso iniziale per i due modelli.

$$
L=0.9^k\,0.05^{2-k},\qquad p=\frac{L}{L+1/9}
$$

L’[analisi](../SPEACE-WSNE-36/analisi.py) confronta per ciascun seme le probabilità p con gli indicatori y del ritorno di A. Il punteggio di Brier è migliore quando diminuisce. N indica le 1.024 sequenze del seme.

$$
B=\frac{1}{22N}\sum_{i=1}^{N}\sum_{t=16}^{37}(p_{it}-y_{it})^2
$$

### Decisioni alla soglia 0,80

Per ogni sequenza senza ritorno contare un falso allarme se la soglia è raggiunta almeno una volta. Per le sequenze con ritorno registrare separatamente gli allarmi prematuri e il primo superamento dal ritorno in avanti. Una sequenza può contribuire a entrambe le categorie.

Il ritardo condizionato comprende solo i ritorni rilevati. Il ritardo penalizzato assegna ai mancati rilevamenti tutti i cicli dal ritorno fino al ciclo 37 incluso. Un allarme al primo ciclo utile ha ritardo zero.

### Test principale

Calcolare dieci differenze appaiate di energia lorda, META meno Picard. Enumerare tutte le inversioni di segno. Per gli intervalli descrittivi ricampionare 10.000 volte i dieci semi appaiati con seme 202636.

$$
p=\frac{1}{1024}\sum_{s\in\{-1,1\}^{10}}\mathbf{1}\left(\left|\sum_i s_i\delta_i\right|\geq\left|\sum_i\delta_i\right|\right)
$$

Richiedere un risparmio sulle medie di almeno il 30% con p fino a 0,05. Consentire al massimo 0,005 in più di Brier, cinque punti in più di falsi allarmi e cinque in meno di rilevamenti. Tutti i vincoli devono valere insieme.

## 6. Misurare il lavoro sulla GPU

Una sola RTX 3060 Laptop da 6 GiB deve essere visibile a CUDA e corrispondere al dispositivo NVML di indice zero. Dopo il riscaldamento misurare il fondo per almeno cinque secondi prima e dopo ciascun seme. Sincronizzare CUDA a ogni lettura del contatore cumulativo in millijoule e del tempo monotono.

### Tre finestre di misura

L’addestramento comprende inizializzazione, trasferimenti e aggiornamento dei pesi. Misurare a parte la calibrazione di META, comprese le previsioni di entrambi i riferimenti. In valutazione permutare i cinque metodi con il generatore Python inizializzato a 202636 più il seme. Includere trasferimenti, decisioni su CPU, raggruppamento e lettura dei risultati.

Ripetere la valutazione 256 volte per EARLY e otto per gli altri, verificando che le uscite siano identiche. Per R ripetizioni, contatori J e intervallo temporale totale T, ottenere le stime seguenti.

$$
E_g=\frac{J_f-J_i}{1000R},\qquad E_n=E_g-P_{\mathrm{fondo}}\frac{T}{R}
$$

Interpolare linearmente il fondo fra i centri delle finestre iniziale e finale. Conservare stime nette negative. NVML include l’intera GPU ed esclude il consumo della CPU.

### Consulenza CPM01

Usare la [consultazione](../SPEACE-WSNE-36/consultazione.py) con il modulo esterno verificato dal runtime. Per ogni metodo proporre sul nodo locale la qualità media 1 meno Brier, i secondi t e i joule lordi per 1.024 sequenze. Verificare il punteggio restituito.

$$
Q=\frac{1-B}{1+t/30+E_g/3000}
$$

La graduatoria non considera direttamente la soglia di allarme o l’addestramento iniziale. Il controllo di prefisso, la generazione dei dati, la scrittura e la consulenza restano fuori dalle finestre misurate.

## 7. Riprodurre il confronto

Dalla radice del [repository](https://github.com/rigeneproject/tetha-speace) usare Python 3.12 e NumPy 2.5.5. La replica offline non richiede CUDA. Lasciare attive le asserzioni di Python.

~~~powershell
python SPEACE-WSNE-36/test_memoria.py
python SPEACE-WSNE-36/replica.py
~~~

La [replica](../SPEACE-WSNE-36/replica.py) legge i dieci blocchi, ricostruisce quattro CSV e il riepilogo JSON in una cartella temporanea e confronta i file byte per byte. Controlla la graduatoria CPM01 e ricalcola il test esatto. Le letture fisiche di una raccolta nuova possono differire.

### Nuova raccolta in PowerShell

Conservare le cartelle precedenti. Usare un ambiente isolato con PyTorch 2.9.1+cu128 e il modulo CPM01 locale. Scaricare il [file di riferimento](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py) in formato originale con terminatori LF. Impostare $ref sul percorso assoluto del file e $cpm sulla cartella che contiene cpm.py. Il programma controlla entrambe le impronte.

~~~powershell
$s = (Resolve-Path SPEACE-WSNE-36).Path
$work = New-Item -ItemType Directory (Join-Path $env:TEMP ([guid]::NewGuid()))
Push-Location $work
python "$s/esperimento36.py" $ref $cpm
python "$s/analisi.py"
python "$s/consultazione.py" $cpm
Pop-Location
~~~

Per la nuova raccolta usare l’analisi sui blocchi della cartella di lavoro. In caso di interruzione riprendere dalla stessa cartella, verificando che l’ambiente sia invariato.

### Verifiche di generalizzazione

I tre flussi possono produrre osservazioni identiche. La colonna novel_brier considera solo le sequenze di test assenti sia dall’addestramento sia dalla calibrazione dello stesso seme. È un controllo esplorativo che modifica la composizione del campione. Il risultato primario comprende tutti i dati.

## 8. Interpretare i risultati della fase 36

**Il criterio congiunto non è soddisfatto.** Sulla RTX 3060 Laptop, HYBRID-META ha migliorato il Brier in tutti i dieci semi. Ha consumato meno di Picard in sette. Il vantaggio energetico resta inferiore al 30% richiesto e i falsi allarmi superano il margine di cinque punti.

| Metodo|Brier|Falsi|Rilevati|J lordi |
| ---|---|---|---|--- |
| EARLY|0,11875|46,78%|99,53%|0,101 |
| PARATTT-PICARD-2|0,10719|22,97%|94,14%|10,835 |
| HYBRID-UNCERTAINTY|0,11033|34,28%|96,13%|7,425 |
| HYBRID-EVENT|0,10672|43,07%|98,57%|7,031 |
| HYBRID-META|0,10315|35,68%|96,29%|9,491 |

Le medie riguardano 1.024 sequenze per seme. I falsi allarmi riguardano le 5.120 sequenze senza ritorno. I rilevamenti riguardano le altre 5.120.

### Quanto lavoro si evita

META attiva Picard sul 69,51% delle sequenze. I tre momenti di apertura richiedono lotti separati, anche incompleti. In media ne servono sette contro gli otto di Picard. Il consumo scende del 12,40% con p pari a 0,015625. La calibrazione costa altri 12,50 J e si recupera al decimo lotto di 1.024 sequenze a parità di prestazioni medie.

### Quale metodo scegliere

CPM01 assegna a EVENT un punteggio di 0,88223 e a META 0,88200. Il piccolo scarto dipende dalla formula scelta. Se il costo dei falsi allarmi è elevato, Picard rimane il riferimento più prudente. Se conta solo l’energia di valutazione, EARLY è il meno oneroso. Il [rapporto completo](../SPEACE-WSNE-36/README.md) riporta i risultati per apertura.
