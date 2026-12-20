# SPEACE-WSNE-35. Manuale tecnico

**Neuroplasticità temporale tramite ParaTTT.** Il sistema riceve una sequenza di simboli e stima la probabilità che sia tornato il regime iniziale. Il [protocollo pubblico](https://github.com/rigeneproject/tetha-speace/commit/d1c92a6e256df0d15cab16a101cde7c9cb195677) fissa il confronto prima delle misure. Il [rapporto](../SPEACE-WSNE-35/README.md) riporta i risultati.

### 1. Scegliere la configurazione

| Metodo|Funzionamento durante la valutazione |
| ---|--- |
| EARLY-RETURN-META|Riconosce due transizioni consecutive usando la regola di WSNE-34. |
| PARATTT-FROZEN|Aggiorna la lettura rapida. Mantiene fissa la trasformazione nascosta. |
| PARATTT-EXACT|Aggiorna ricorsivamente entrambi gli strati della memoria. |
| PARATTT-PICARD-2|Approssima l’aggiornamento con due iterazioni. |
| PARATTT-PICARD-4|Usa quattro iterazioni sugli stessi dati e pesi. |

I quattro metodi ParaTTT condividono i parametri addestrati con EXACT per ciascun seme. Si confrontano diverse modalità di usare la stessa memoria. Questo disegno può favorire EXACT rispetto a modelli addestrati separatamente.

### Perimetro dell’esperimento

Si isola il riconoscimento a monte della politica di riserva. La prova non include il ripristino delle statistiche della rete FG, il riapprendimento delle cinque funzioni o Theta-200M. Il Brier della fase 35 e la MSE delle funzioni della fase 34 misurano fenomeni diversi.

Il [riferimento PyTorch](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py) usa scansioni sequenziali anche per Picard. I tempi dipendono da questa implementazione, dalla lunghezza dei flussi e dalla GPU locale. Per confrontare i kernel ottimizzati servirebbe una misura distinta.

## 2. Generare i regimi e codificare i segnali

Il [generatore](../SPEACE-WSNE-35/dati.py) usa NumPy con una chiave composta da seme, indicatore di addestramento e numero 35. Per ciascun seme da 3801 a 3810 genera 4.096 sequenze di addestramento e 1.024 di test. Le cinque configurazioni ricevono gli stessi dati di test.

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

L’[esecutore](../SPEACE-WSNE-35/esperimento35.py) proietta le tre componenti in 48 valori. La proiezione affine produce query, chiavi e valori di dimensione 16 con una testa. Normalizzare query e chiavi lungo l’ultima dimensione. Due matrici lente di ordine 16 sono inizializzate con valori normali standard divisi per quattro.

### Aggiornamenti nella sequenza

Lo stato rapido comprende una matrice di lettura S e due matrici per la trasformazione nascosta. Inizializzarlo a zero per ciascuna sequenza. Il fattore di decadimento è exp(−0,15). Le intensità di aggiornamento della lettura e dello strato nascosto sono 0,60 e 0,35. Usare la lettura centrata del riferimento.

Per interpretare la regola delta, indicare con h la caratteristica nascosta della chiave e con v corretto il bersaglio residuo. Il seguente aggiornamento descrive il ramo di lettura.

$$
D_t=e^{-0.15}S_{t-1},\qquad S_t=D_t+0.6h_t(v'_t-D_t^\top h_t)^\top
$$

EXACT usa anche il gradiente rispetto alla rappresentazione nascosta per la scrittura rapida. FROZEN disattiva questa scrittura. Picard aggiorna la stima di scrittura lungo l’intera sequenza con smorzamento 0,8. La stima iniziale è nulla.

$$
u^{(j+1)}=0.2u^{(j)}+0.8F(u^{(j)})
$$

### Ottimizzazione dei pesi lenti

Moltiplicare per quattro l’uscita della memoria e applicare una trasformazione affine seguita da sigmoide. Addestrare con EXACT per 32 passi Adam, 128 sequenze per passo, tasso 0,025 e norma del gradiente limitata a 1. Minimizzare l’entropia incrociata binaria media sui cicli 16–37. Durante il test disattivare il calcolo dei gradienti esterni. Gli aggiornamenti interni della memoria continuano.

## 4. Valutare probabilità, ritardo e falsi allarmi

EARLY valuta le ultime due transizioni rispetto all’ordine iniziale. Se k delle due transizioni seguono il motivo, confrontare la loro verosimiglianza con quella di due estrazioni uniformi. Usare lo stesso peso iniziale per i due modelli.

$$
L=0.9^k\,0.05^{2-k},\qquad p=\frac{L}{L+1/9}
$$

L’[analisi](../SPEACE-WSNE-35/analisi.py) confronta per ciascun seme le probabilità p con gli indicatori y del ritorno di A. Il punteggio di Brier è migliore quando diminuisce. N indica le 1.024 sequenze del seme.

$$
B=\frac{1}{22N}\sum_{i=1}^{N}\sum_{t=16}^{37}(p_{it}-y_{it})^2
$$

### Decisioni alla soglia 0,80

Per ogni sequenza senza ritorno contare un falso allarme se la soglia è raggiunta almeno una volta. Per le sequenze con ritorno registrare separatamente gli allarmi prematuri e il primo superamento dal ritorno in avanti. Una sequenza può contribuire a entrambe le categorie.

Il ritardo condizionato comprende solo i ritorni rilevati. Il ritardo penalizzato assegna ai mancati rilevamenti tutti i cicli dal ritorno fino al ciclo 37 incluso. Un allarme al primo ciclo utile ha ritardo zero.

### Test principale

Calcolare dieci differenze appaiate di Brier, EXACT meno EARLY. Enumerare tutte le inversioni di segno. Per gli intervalli descrittivi ricampionare 10.000 volte i dieci semi appaiati con seme 202635.

$$
p=\frac{1}{1024}\sum_{s\in\{-1,1\}^{10}}\mathbf{1}\left(\left|\sum_i s_i\delta_i\right|\geq\left|\sum_i\delta_i\right|\right)
$$

Richiedere simultaneamente una riduzione del Brier di almeno il 10%, p al massimo 0,05, aumento dei falsi allarmi entro cinque punti percentuali ed energia lorda al massimo doppia.

## 5. Misurare il lavoro sulla GPU

Una sola RTX 3060 Laptop da 6 GiB deve essere visibile a CUDA e corrispondere al dispositivo NVML di indice zero. Dopo il riscaldamento misurare il fondo per almeno cinque secondi prima e dopo ciascun seme. Sincronizzare CUDA a ogni lettura del contatore cumulativo in millijoule e del tempo monotono.

### Due finestre di misura

L’addestramento comprende inizializzazione, trasferimenti e aggiornamento dei pesi. Misurarlo una volta per seme. In valutazione permutare i cinque metodi con il generatore Python inizializzato a 202635 più il seme. Elaborare otto lotti di 128 sequenze, inclusi trasferimenti e lettura delle probabilità sulla CPU.

Ripetere la valutazione otto volte verificando che le uscite siano identiche. Dividere per otto tempo e consumo. Per R ripetizioni, contatori J e intervallo temporale totale T, ottenere le stime seguenti.

$$
E_g=\frac{J_f-J_i}{1000R},\qquad E_n=E_g-P_{\mathrm{fondo}}\frac{T}{R}
$$

Interpolare linearmente il fondo fra i centri delle finestre iniziale e finale. Conservare stime nette negative. NVML include l’intera GPU ed esclude il consumo della CPU. Il controllo supplementare di EARLY usa 256 ripetizioni, separatamente dalla misura principale.

### Consulenza CPM01

Usare la [consultazione](../SPEACE-WSNE-35/consultazione.py) con il modulo esterno verificato dal runtime. Per ogni metodo proporre sul nodo locale la qualità media 1 meno Brier, i secondi t e i joule lordi per 1.024 sequenze. Verificare il punteggio restituito.

$$
Q=\frac{1-B}{1+t/30+E_g/3000}
$$

La graduatoria non considera direttamente la soglia di allarme o l’addestramento iniziale. Il controllo di prefisso, la generazione dei dati, la scrittura e la consulenza restano fuori dalle finestre misurate.

## 6. Riprodurre il confronto

Dalla radice del [repository](https://github.com/rigeneproject/tetha-speace) usare Python 3.12 e NumPy 2.5.5. La replica offline non richiede CUDA. Lasciare attive le asserzioni di Python.

~~~powershell
python SPEACE-WSNE-35/test_memoria.py
python SPEACE-WSNE-35/replica.py
~~~

La [replica](../SPEACE-WSNE-35/replica.py) legge i dieci blocchi, ricostruisce tre CSV e il riepilogo JSON in una cartella temporanea e confronta i file byte per byte. Controlla la graduatoria CPM01 e ricalcola il test esatto. Le letture fisiche di una raccolta nuova possono differire.

### Nuova raccolta in PowerShell

Conservare le cartelle precedenti. Usare un ambiente isolato con PyTorch 2.9.1+cu128 e il modulo CPM01 locale. Scaricare il [file di riferimento](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py) in formato originale con terminatori LF. Impostare $ref sul percorso assoluto del file e $cpm sulla cartella che contiene cpm.py. Il programma controlla entrambe le impronte.

~~~powershell
$s = (Resolve-Path SPEACE-WSNE-35).Path
$work = New-Item -ItemType Directory (Join-Path $env:TEMP ([guid]::NewGuid()))
Push-Location $work
python "$s/esperimento35.py" $ref $cpm
python "$s/analisi.py"
python "$s/consultazione.py" $cpm
Pop-Location
~~~

Per la nuova raccolta usare l’analisi sui blocchi della cartella di lavoro. In caso di interruzione riprendere dalla stessa cartella, verificando che l’ambiente sia invariato.

### Verifiche di generalizzazione

I due generatori indipendenti possono produrre osservazioni identiche. La colonna novel_brier considera solo le sequenze di test assenti dall’addestramento del rispettivo seme. È un controllo esplorativo che modifica la composizione del campione. Il risultato primario comprende tutti i dati.
