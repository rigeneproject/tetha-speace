# SPEACE-WSNE-38. Manuale tecnico

**Economia della deliberazione.** Il sistema riceve una sequenza di simboli e stima la probabilità che sia tornato il regime iniziale. Il [protocollo pubblico](https://github.com/rigeneproject/tetha-speace/commit/7faf5ea45d51d74a5256d35827e2d396631fd339) fissa il confronto prima delle misure. Il [rapporto](../SPEACE-WSNE-38/README.md) riporta i risultati.

### 1. Scegliere la configurazione

| Metodo|Regola per decidere se A è tornato |
| ---|--- |
| HYBRID-META|Passa a Picard se prevede un vantaggio sufficiente ai cicli 19, 25 o 31. |
| HYBRID-CONFIRM|Chiede a Picard di verificare ogni allarme di EARLY prima di emetterlo. |
| HYBRID-META-CONFIRM|Chiede conferma in base al rischio stimato e al costo di attivazione. |
| SPARSE-CONFIRM|Decide localmente ai due estremi del rischio e verifica i casi intermedi. |
| ENERGY-AWARE-META|Calibra le soglie di verifica con il costo GPU misurato e gli errori osservati. |

Il confronto principale riguarda ENERGY-AWARE-META e HYBRID-META-CONFIRM della fase 37. SPARSE-CONFIRM permette di confrontare le soglie calibrate con una coppia fissa. Tutti i metodi condividono gli stessi pesi ParaTTT per ciascun seme.

### Perimetro dell’esperimento

Una proposta è un punteggio di EARLY almeno pari a 0,80. Per evitare il lavoro di Picard su una sequenza, tutte le proposte devono essere risolte localmente. Anche una sola verifica richiede l’elaborazione del prefisso.

Il [riferimento PyTorch](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py) usa scansioni sequenziali anche per Picard. La prova riguarda il riconoscimento su dati sintetici e il consumo GPU in lotti. Resta da verificare il trasferimento a Theta e alla rete FG.

## 2. Generare i regimi e codificare i segnali

Il [generatore](../SPEACE-WSNE-38/dati.py) usa NumPy con una chiave composta da seme, codice del flusso e numero 35. Per ciascun seme da 4101 a 4110 genera 4.096 sequenze per addestrare (1), 1.024 per calibrare (2) e 1.024 per il test (0). Le cinque configurazioni ricevono gli stessi dati di test.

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

L’[esecutore](../SPEACE-WSNE-38/esperimento38.py) proietta le tre componenti in 48 valori. La proiezione affine produce query, chiavi e valori di dimensione 16 con una testa. Normalizzare query e chiavi lungo l’ultima dimensione. Due matrici lente di ordine 16 sono inizializzate con valori normali standard divisi per quattro.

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

Solo HYBRID-META applica questa politica di delega permanente. Le quattro politiche di conferma riconsiderano ogni proposta.

## 5. Replicare le conferme della fase 37

Dal ciclo 16 al 37 confrontare ogni punteggio e di EARLY con la soglia 0,80. Sotto soglia conservare il punteggio. Per le proposte da verificare ottenere il punteggio q di Picard prima di emettere l’allarme.

$$
p_t=\min(e_t,q_t)
$$

Negli altri casi porre p uguale a e. La conferma sistematica applica il minimo a tutte le proposte. La conferma selettiva può lasciarne passare alcune senza controllo. Nessuna delle due può generare allarmi aggiuntivi rispetto a EARLY.

### Stimare il rischio di errore

Raccogliere soltanto le proposte di calibrazione. Per ciascuna usare le stesse 66 caratteristiche della sezione 4, calcolate al ciclo della proposta. Il bersaglio vale uno se A non è ancora tornato o non tornerà. Risolvere il sistema ridge con penalità unitaria e limitare la stima fra zero e uno.

$$
(X^\top X+I)v=X^\top(1-y),\qquad r_t=\min(1,\max(0,X_tv))
$$

Aumentare il rischio stimato con un quarto della varianza di Bernoulli. Richiedere la verifica quando il valore supera la soglia di costo.

$$
r_t+0.25r_t(1-r_t)>C_t
$$

Usare 0,15 fino alla prima verifica della sequenza e 0,02 per le successive. La soglia più bassa riflette il riuso della memoria. I valori sono convenzionali e non dipendono dalle letture di NVML.

### Contare il lavoro effettivo

Riunire le sequenze con almeno una verifica in lotti di 128. Eseguire Picard una volta per sequenza su tutti i 37 cicli, conservando solo le uscite richieste. Una riduzione delle verifiche può quindi lasciare invariato il numero di lotti. Il raggruppamento differisce da quello di HYBRID-META.

## 6. Ridurre le chiamate a Picard

Per SPARSE-CONFIRM fissare le soglie a = 0,15 e b = 0,75. Per ogni proposta di EARLY applicare la regola seguente al rischio r stimato nella sezione 5. Sotto la soglia di proposta conservare EARLY.

| Rischio|Punteggio da emettere |
| ---|--- |
| r ≤ a|Accettare la proposta di EARLY. |
| a < r < b|Verificare con Picard e usare il minore dei due punteggi. |
| r ≥ b|Respingere localmente la proposta e usare 1 meno il rischio. |

### Calibrare ENERGY-AWARE-META

Misurare con NVML otto passate di Picard sulle 1.024 sequenze di calibrazione. Dividere i joule per 64 per stimare il costo u di un lotto. Valutare tutte le combinazioni di a fra 0,05 e 0,25 a passi di 0,05 e b fra 0,55 e 0,95 a passi di 0,10.

Per ogni coppia contare le sequenze N che richiedono almeno una verifica. Stimare il consumo arrotondando il numero di lotti per eccesso. Sommare la frequenza F di falsi allarmi, la quota M di ritorni mancati, il Brier B e il costo energetico ponderato.

$$
L=F+M+B+0.02\,u\left\lceil\frac{N}{128}\right\rceil
$$

Scegliere il minimo. In caso di parità preferire meno lotti, poi a e b minori. Congelare le soglie per il test. Il coefficiente di 0,02 per joule è una scelta sperimentale. Il costo previsto trascura le operazioni comuni e conta per intero i lotti incompleti.

### Recuperare la spesa iniziale

Dividere la spesa media di profilazione e selezione delle soglie per i joule medi risparmiati rispetto a META-CONFIRM su 1.024 sequenze. Se il risparmio è nullo o negativo non esiste un punto di pareggio alle medie osservate.

## 7. Valutare probabilità, ritardo e falsi allarmi

EARLY valuta le ultime due transizioni rispetto all’ordine iniziale. Se k delle due transizioni seguono il motivo, confrontare la loro verosimiglianza con quella di due estrazioni uniformi. Usare lo stesso peso iniziale per i due modelli.

$$
L=0.9^k\,0.05^{2-k},\qquad p=\frac{L}{L+1/9}
$$

L’[analisi](../SPEACE-WSNE-38/analisi.py) confronta per ciascun seme le probabilità p con gli indicatori y del ritorno di A. Il punteggio di Brier è migliore quando diminuisce. N indica le 1.024 sequenze del seme.

$$
B=\frac{1}{22N}\sum_{i=1}^{N}\sum_{t=16}^{37}(p_{it}-y_{it})^2
$$

### Decisioni alla soglia 0,80

Per ogni sequenza senza ritorno contare un falso allarme se la soglia è raggiunta almeno una volta. Per le sequenze con ritorno registrare separatamente gli allarmi prematuri e il primo superamento dal ritorno in avanti. Una sequenza può contribuire a entrambe le categorie.

Il ritardo condizionato comprende solo i ritorni rilevati. Il ritardo penalizzato assegna ai mancati rilevamenti tutti i cicli dal ritorno fino al ciclo 37 incluso. Un allarme al primo ciclo utile ha ritardo zero.

### Test principale

Calcolare dieci differenze appaiate di energia lorda, ENERGY-AWARE-META meno HYBRID-META-CONFIRM. Enumerare tutte le inversioni di segno. Per gli intervalli descrittivi ricampionare 10.000 volte i dieci semi appaiati con seme 202638.

$$
p=\frac{1}{1024}\sum_{s\in\{-1,1\}^{10}}\mathbf{1}\left(\left|\sum_i s_i\delta_i\right|\geq\left|\sum_i\delta_i\right|\right)
$$

Richiedere un risparmio sulle medie di almeno il 20% con p fino a 0,05. Consentire al massimo 0,010 in più di Brier, cinque punti in più di falsi allarmi e cinque in meno di rilevamenti. Tutti i vincoli devono valere insieme.

## 8. Misurare il lavoro sulla GPU

Una sola RTX 3060 Laptop da 6 GiB deve essere visibile a CUDA e corrispondere al dispositivo NVML di indice zero. Dopo il riscaldamento misurare il fondo per almeno cinque secondi prima e dopo ciascun seme. Sincronizzare CUDA a ogni lettura del contatore cumulativo in millijoule e del tempo monotono.

### Sei finestre di misura

L’addestramento comprende inizializzazione, trasferimenti e aggiornamento dei pesi. Misurare separatamente la calibrazione di META, la stima del rischio, la profilazione Picard e la scelta delle soglie. In valutazione permutare i cinque metodi con il generatore Python inizializzato a 202638 più il seme. Includere trasferimenti, decisioni su CPU, raggruppamento e lettura dei risultati.

Ripetere la valutazione otto volte per metodo, verificando che le uscite siano identiche. Per R ripetizioni, contatori J e intervallo temporale totale T, ottenere le stime seguenti.

$$
E_g=\frac{J_f-J_i}{1000R},\qquad E_n=E_g-P_{\mathrm{fondo}}\frac{T}{R}
$$

Interpolare linearmente il fondo fra i centri delle finestre iniziale e finale. Conservare stime nette negative. Un controllo supplementare ripete 64 volte per seme la calibrazione del rischio per migliorare la risoluzione. NVML include l’intera GPU ed esclude il consumo della CPU.

### Consulenza CPM01

Usare la [consultazione](../SPEACE-WSNE-38/consultazione.py) con il modulo esterno verificato dal runtime. Per ogni metodo proporre sul nodo locale la qualità media 1 meno Brier, i secondi t e i joule lordi per 1.024 sequenze. Verificare il punteggio restituito.

$$
Q=\frac{1-B}{1+t/30+E_g/3000}
$$

La graduatoria non considera direttamente la soglia di allarme o l’addestramento iniziale. I riferimenti di test, il controllo di prefisso, la generazione dei dati, la scrittura e la consulenza restano fuori dalle finestre misurate.

## 9. Riprodurre il confronto

Dalla radice del [repository](https://github.com/rigeneproject/tetha-speace) usare Python 3.12 e NumPy 2.5.5. La replica offline non richiede CUDA. Lasciare attive le asserzioni di Python.

~~~powershell
python SPEACE-WSNE-38/test_memoria.py
python SPEACE-WSNE-38/replica.py
~~~

La [replica](../SPEACE-WSNE-38/replica.py) legge i dieci blocchi, ricostruisce sei CSV e il riepilogo JSON in una cartella temporanea e confronta i file byte per byte. Controlla la graduatoria CPM01 e ricalcola il test esatto. Le letture fisiche di una raccolta nuova possono differire.

### Nuova raccolta in PowerShell

Conservare le cartelle precedenti. Usare un ambiente isolato con PyTorch 2.9.1+cu128 e il modulo CPM01 locale. Scaricare il [file di riferimento](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py) in formato originale con terminatori LF. Impostare $ref sul percorso assoluto del file e $cpm sulla cartella che contiene cpm.py. Il programma controlla entrambe le impronte.

~~~powershell
$s = (Resolve-Path SPEACE-WSNE-38).Path
$work = New-Item -ItemType Directory (Join-Path $env:TEMP ([guid]::NewGuid()))
Push-Location $work
python "$s/esperimento38.py" $ref $cpm
python "$s/analisi.py"
python "$s/risoluzione.py" $cpm
python "$s/consultazione.py" $cpm
Pop-Location
~~~

Per la nuova raccolta usare l’analisi sui blocchi della cartella di lavoro. In caso di interruzione riprendere dalla stessa cartella, verificando che l’ambiente sia invariato.

### Verifiche di generalizzazione

I tre flussi possono produrre osservazioni identiche. La colonna novel_brier considera solo le sequenze di test assenti sia dall’addestramento sia dalla calibrazione dello stesso seme. È un controllo esplorativo che modifica la composizione del campione. Il risultato primario comprende tutti i dati.

## 10. Interpretare i risultati della fase 38

**Il consumo medio cala del 18,41%.** ENERGY-AWARE-META risparmia energia in nove semi su dieci rispetto a HYBRID-META-CONFIRM. Il test esatto dà p pari a 0,01171875. Il risparmio resta sotto il 20% richiesto, quindi il criterio congiunto fallisce.

| Metodo|Brier|Falsi|Rilevati|J lordi |
| ---|---|---|---|--- |
| HYBRID-META|0,10825|38,67%|96,93%|4,996 |
| HYBRID-CONFIRM|0,11727|16,86%|91,07%|5,448 |
| HYBRID-META-CONFIRM|0,11709|17,09%|91,66%|6,030 |
| SPARSE-CONFIRM|0,11616|18,63%|94,80%|5,681 |
| ENERGY-AWARE-META|0,11582|18,67%|94,73%|4,920 |

Medie su dieci semi. L’energia riguarda 1.024 sequenze per seme. Le frequenze di falsi allarmi e rilevamenti hanno ciascuna un denominatore di 5.120 sequenze.

### Quanto lavoro si evita

Rispetto a META-CONFIRM, ENERGY riduce le sequenze con Picard da 7.366 a 6.149 e i lotti da 60 a 53. Rileva 157 ritorni in più e produce 81 falsi allarmi aggiuntivi. Con le soglie fisse di SPARSE servono ancora 60 lotti.

### Quando conviene calibrare

Profilazione e scelta delle soglie costano insieme circa 61,80 J. Risparmiando 1,11 J ogni 1.024 sequenze rispetto a META-CONFIRM, la spesa si recupera alla 56ª valutazione se le condizioni restano stabili. CPM01 preferisce HYBRID-META, che ottiene il Brier migliore ma ha anche più falsi allarmi. Il [rapporto completo](../SPEACE-WSNE-38/README.md) include la simulazione senza penalità energetica.
