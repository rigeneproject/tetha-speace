# ParaTTT per SPEACE · Valutazione separata da WSNE-34

**Raccomandazione.** Provare una piccola memoria rapida come previsore del ritorno. Conservare separatamente il controllo dell’utilità. Riconoscere il regime e decidere se recuperare una politica sono problemi diversi. ParaTTT potrebbe migliorare il primo. Non risolve da solo i 15 casi di WSNE-34 in cui il recupero lascia invariata la probabilità di rilascio o il lavoro simulato.

## Cosa riutilizzare

Il [repository ufficiale](https://github.com/ntumm120/paraTTT/tree/c362bc638cd1cfa82421fa760fb9ecea4359f0cd) implementa [ParaTTT](https://arxiv.org/abs/2610.38255). Il livello mantiene pesi lenti e uno stato rapido aggiornabile durante la sequenza. Il [riferimento PyTorch](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py) consente di confrontare ricorrenza esatta e iterazioni di Picard. Lo stato contiene lettura e due matrici nascoste. Salvarle insieme permette di confrontare prosecuzione e recupero. Il progetto deve ancora decidere quando salvare, come indicizzare gli stati e quando scartarli.

La versione di riferimento esegue scansioni sequenziali. La [versione ottimizzata](https://github.com/ntumm120/paraTTT/blob/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/README.md) richiede ulteriori dipendenze, tra cui Triton per CUDA. Gli autori descrivono addestramento su otto GPU con sequenze di 4.096 token. Su 37 cicli conviene verificare prima se il costo di preparazione annulla il vantaggio del parallelismo. Non ho installato i kernel ottimizzati o addestrato i modelli da 340M e 1,3B.

## Prova locale riproducibile

[Script](prova_parattt.py) con PyTorch 2.9.1+cu128, FP32, seme 34, dieci sequenze sintetiche da 37 posizioni, due teste e larghezza 16. Nessun addestramento. Confronto fra ricorrenza continua e salvataggio dopo la posizione 21 seguito da ripresa sullo stesso flusso. Il massimo errore assoluto in uscita è zero sia su CPU sia sulla RTX 3060. Verificato anche lo stato finale. La cache occupa 61.440 byte per il lotto. Il picco di tensori CUDA allocati è 9.954.304 byte, esclusi contesto e memoria riservata.

| Iterazioni | Errore relativo L2 su CPU | Errore relativo L2 su GPU |
|---:|---:|---:|
| 0 | 53,5638% | 53,5638% |
| 1 | 12,5655% | 12,5655% |
| 2 | 4,8279% | 4,8279% |
| 4 | 1,0166% | 1,0166% |
| 8 | 0,0062% | 0,0062% |

Il riferimento è l’uscita della ricorrenza esatta. La prova verifica continuità numerica e approssimazione su input casuali. Non misura precisione predittiva, vantaggio del recupero dopo uno spostamento di regime, velocità o risparmio energetico. La prova GPU è successiva alla raccolta NVML.

Dalla cartella della fase, con PyTorch già installato, scaricare il file fissato alla revisione esaminata. Lo script controlla l’impronta prima di eseguirlo.

~~~powershell
$src = Join-Path $env:TEMP "naive_cce9a858_wsne34.py"
Invoke-WebRequest "https://raw.githubusercontent.com/ntumm120/paraTTT/c362bc638cd1cfa82421fa760fb9ecea4359f0cd/fla/ops/parattt/naive.py" -OutFile $src
python prova_parattt.py $src cpu
python prova_parattt.py $src cuda
~~~

## Proposta per la fase successiva

Usare come ingresso segnali di cambio già conclusi, indicatori di dati mancanti, errori di addestramento e saldo. Imparare su semi separati le proiezioni che producono query, chiavi e valori per prevedere la prossima transizione. Vietare etichette future e segnali di test in ingresso. Confrontare EARLY, memoria a strato nascosto congelato, ricorrenza esatta, Picard a due iterazioni e Picard a quattro. Mantenere comune la politica a valle e controllare il numero di parametri.

Variare durata di B, rumore, ordine e presenza del ritorno. Includere casi A → B → C, in cui il recupero è spurio. Misurare Brier, latenza, falsi ritorni, MSE successiva, memoria e joule NVML su sequenze complete con CPM01 consultivo. Separare le prove di ripresa sullo stesso flusso dal recupero di una memoria precedente dopo B. Per stimare il merito del recupero, confrontare più finestre dallo stesso stato, anche quando la prima azione coincide.
