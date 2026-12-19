# SPEACE-WSNE-31. Manuale tecnico

**Obiettivo.** Misurare se una memoria selettiva riduce le perdite rispetto al trasferimento integrale quando cambia il regime ambientale. Il [protocollo pubblico](https://github.com/rigeneproject/tetha-speace/commit/9dcc7a50f00331da9e57a8b5f15a36ab8437998d) fissa ipotesi e soglie prima della raccolta. I risultati numerici sono nel [rapporto della fase 31](../SPEACE-WSNE-31/README.md).

### 1. Preparare l’ambiente

Lavorare dalla radice di [tetha-speace](https://github.com/rigeneproject/tetha-speace). Conservare la struttura delle cartelle. La fase 31 importa moduli delle fasi precedenti. Per ricostruire i risultati pubblicati sono sufficienti Python 3.12 e NumPy 2.5.5. Da PowerShell, in una copia pulita, creare un ambiente locale e usare sempre lo stesso interprete.

~~~powershell
py -3.12 -m venv .venv-wsne
$py = (Resolve-Path .venv-wsne/Scripts/python.exe).Path
& $py -m pip install numpy==2.5.5
& $py SPEACE-WSNE-31/test_piano.py
& $py SPEACE-WSNE-31/replica.py
~~~

### Scegliere tra replica e nuova misura

| Operazione|Requisiti aggiuntivi|Controllo atteso |
| ---|---|--- |
| Replica offline|Registri e profili salvati|Stessi byte per CSV, grafico e statistiche |
| Nuova misura|GPU CUDA, NVML con contatore cumulativo e CPM01|Nuovi dati fisici e verifica delle regole |
| Pubblicazione|Git e accesso al repository|Protocollo separato, dati completi e test automatici |

Per una nuova misura usare la configurazione testata su Windows con una RTX 3060 Laptop da 6 GiB, PyTorch 2.9.1+cu128 e runtime CUDA 12.8. Verificare driver e scheda con nvidia-smi. Il modulo cpm.py rimane esterno. Il programma confronta la sua impronta SHA-256 con [hardware.json](../SPEACE-WSNE-31/hardware.json) prima di caricarlo. Le istruzioni di avvio sono nella scheda 8.

L’esperimento usa una piccola rete sintetica. MSE indica l’errore quadratico medio. Theta-200M è stato impiegato nelle prime tre fasi della serie. Per WSNE-31 non occorre scaricarne i pesi.

## 2. Generare le esperienze appaiate

L’[esecutore](../SPEACE-WSNE-31/esperimento31.py) forma 20 blocchi combinando dieci semi da 3401 a 3410 con due ambienti. Ogni blocco contiene le cinque strategie sullo stesso flusso. Il generatore Python con seme 202631 permuta i blocchi e poi l’ordine dei metodi entro blocco. Si ottengono 100 sequenze indipendentemente reinizializzate di 37 cicli, per 3.700 cicli.

### Cinque funzioni di due variabili

Per ogni visita estrarre 512 coppie uniformi nel quadrato unitario. Aggiungere alle due coordinate cinque indicatori binari, uno per funzione, con un solo elemento attivo. La risposta è l’ottava colonna dei dati. Il codice di [generazione dei lotti](../SPEACE-WSNE-24/runtime24.py) usa un generatore PyTorch inizializzato con il seme della sequenza più 5000.

$$
f_0=\frac{u+v}{2},\qquad f_1=uv,\qquad f_2=\sqrt{\frac{u^2+v^2}{2}}
$$

$$
f_3=|u-v|,\qquad f_4=\sin(\pi uv)
$$

Nei cicli 5–7 ciascuna delle prime tre funzioni cambia una volta. Un cambio sostituisce la risposta y con 1 − y. Ripetere il cambio ripristina la regola precedente. Dal ciclo 8 al 37 si inverte una funzione per ciclo. In STR si alternano dieci cambi periodici, dieci sulla stessa funzione e dieci di nuovo periodici. In IID si estrae ogni volta un indice tra 0, 1 e 2 con reinserimento.

### Sospensione e rischio di assenza

Le funzioni 3 e 4 rimangono attive da quattro a sette cicli e poi assenti per tre. Il generatore di ciascuna usa 100000 + 10 volte il seme + indice della funzione. All’inizio dell’assenza eliminare gli esempi di quella funzione dalla memoria di ripasso. Conservare separatamente le protezioni sinaptiche. Il controllore osserva solo presenze e transizioni già avvenute.

$$
H(d)=\frac{1+A_d}{5+N_d}
$$

Per una durata attiva d, A conta le transizioni verso un’assenza e N tutte le transizioni osservate dopo d visite consecutive. I conteggi sono condivisi fra le due funzioni intermittenti. Per evitare duplicazioni, previsioni.csv riporta il calendario di RANDOM in STR ai cicli 8–36.

## 3. Aggiornare rete e memoria

La [rete FG](../SPEACE-WSNE-10/esperimento10.py) ha un nucleo condiviso di 40 unità e cinque specialisti di 21 unità. Ogni testa produce una previsione scalare p. L’indicatore della funzione k instrada direttamente l’ingresso z. I pesi persistenti della rete attiva sono 320 nel nucleo e 883 per specialista, per un totale di 4.735. L’archivio può conservare due versioni aggiuntive.

$$
h=\tanh(Wz+b),\qquad p_k=a_k^\top\tanh(V_k h+d_k)+b_k
$$

All’inizio della visita confrontare le versioni sui primi 16 esempi di supporto. La [selezione contestuale](../SPEACE-WSNE-19/esperimento19.py) considera maturità, errore, utilità, frequenza e costo quando i posti sono esauriti. Le funzioni vengono visitate in ordine inverso ruotato dal seme. Ogni visita ammessa ricrea Adam con tasso 0,01 e usa al massimo tre finestre da otto passi.

### Ottimizzazione e arresto anticipato

Il lotto di aggiornamento contiene 128 esempi. Se sono disponibili altre funzioni attive, 96 provengono dal compito corrente e 32 dal ripasso. L’errore quadratico medio sul lotto di controllo si calcola prima di ogni finestra automatica. Con 64 campioni, m è la media e s indica la deviazione standard degli errori quadratici individuali.

$$
e_i=(p_i-y_i)^2,\qquad m=\frac{1}{64}\sum_{i=1}^{64}e_i,\qquad m+\frac{2s}{8}\leq 0.01
$$

Se la disuguaglianza è soddisfatta, fermarsi senza passi aggiuntivi. Il controllo completo usa 24 passi entro il massimo locale. Il [ciclo Adam](../SPEACE-WSNE-19/sforzo.py) registra controlli, passi, stato delle mappe e tipo di intervento. I controlli usano campioni generati separatamente dai test.

Per il gradiente totale G, Adam aggiorna le medie mobili del primo e del secondo momento. I simboli m e v qui indicano i momenti dell’ottimizzatore. Dopo la correzione iniziale, il passo usa i valori corretti indicati con un asterisco.

$$
m_t=0.9m_{t-1}+0.1G_t,\qquad v_t=0.999v_{t-1}+0.001G_t^2
$$

$$
m_t^*=\frac{m_t}{1-0.9^t},\qquad v_t^*=\frac{v_t}{1-0.999^t},\qquad \theta_t=\theta_{t-1}-\frac{0.01m_t^*}{\sqrt{v_t^*}+10^{-8}}
$$

### Regolazione E2

La politica E2 segue la rotazione 51, 52, 53 a partire dal seme 3401. A ogni finestra con ripasso, il massimo aumento dell’errore sulle sonde delle altre funzioni, diviso per 0,05 e limitato fra 0 e 1, fornisce D. Il potenziale diventa 0,6 volte il precedente più 0,4 D. Due valori consecutivi di D almeno pari a 0,2 e il superamento della soglia possono attivare la regolazione. Seguono due finestre refrattarie.

## 4. Proteggere le competenze e misurare il merito

**Synaptic Intelligence.** Per ciascun parametro j, accumulare lungo la visita il lavoro del gradiente del compito corrente. Il gradiente g è calcolato prima della penalità. La variazione dei pesi riflette il passo Adam effettivo, incluso il ripasso quando presente. La parte positiva del lavoro evita importanze negative.

$$
w_j=-\sum_t g_{j,t}(\theta_{j,t+1}-\theta_{j,t}),\qquad I_j=\frac{\max(0,w_j)}{(\theta_{j,f}-\theta_{j,0})^2+0.001}
$$

Normalizzare I per la sua media. Un aggiornamento con passi positivi e almeno tre visite consecutive entro MSE 0,04 consente il salvataggio. La [fusione delle mappe](../SPEACE-WSNE-08/esperimento08.py) attenua la massa precedente Ω del 20%. Il riferimento a segue la media ponderata. Se la nuova massa è nulla si usa il peso corrente.

$$
\Omega'_j=0.8\Omega_j+I_j,\qquad a'_j=\frac{0.8\Omega_ja_j+I_j\theta_{j,f}}{\Omega'_j}
$$

Per le mappe attive la penalità aggiunge al gradiente la somma di Ω per la distanza dal riferimento, scalata per 0,1 diviso la media della massa aggregata. In FG i guadagni dei gruppi di parametri sono unitari. Un allarme di cambiamento può liberare la mappa del compito. Il ripasso non usa esempi delle funzioni sospese.

### Separare azione e osservazione

Quando una funzione intermittente è matura e stabile, dalla seconda visita attiva consecutiva, il sistema può scegliere l’arresto automatico o la riserva piena. Se acquista l’osservazione, il [codice controfattuale](../SPEACE-WSNE-25/credito.py) clona lo stato e prova l’alternativa con gli stessi lotti e indici. Prosegue solo l’azione scelta prima del confronto.

$$
L(e)=\min(1,e/0.05),\qquad b=L(e_{\mathrm{auto}})-L(e_{\mathrm{pieno}})
$$

Congelare le due reti dopo la singola ottimizzazione. Valutarle sugli stessi 16 nuovi esempi alla prima visita almeno tre cicli dopo, prima del nuovo aggiornamento. Un beneficio positivo favorisce la riserva. Questo confronto misura l’effetto locale della visita. Le due traiettorie successive complete non vengono simulate.

## 5. Scegliere se pagare una simulazione

Le cinque configurazioni condividono il filtro VOI, che valuta il beneficio atteso di acquisire un’osservazione. Definire H come il rischio di assenza e P come la probabilità massima di un cambiamento concorrente. Indicare con q la quota energetica corretta e con r il rapporto tra i costi storici META e REG24 della fase 20. I profili storici servono alla stima dei costi.

### Prevedere il beneficio con una regressione ridge

Tutti i controllori usano il vettore x con sei componenti. Sono intercetta, indicatore della funzione 4, errore minimo normalizzato, H, P e q. Inizializzare la matrice M con l’identità di ordine sei e il vettore v con zeri. Per ogni esito b concluso usare il contesto salvato al momento della decisione.

$$
M\leftarrow M+xx^\top,\qquad v\leftarrow v+xb
$$

$$
\mu=x^\top M^{-1}v,\qquad h=x^\top M^{-1}x,\qquad d=\mu-0.05\max(0,r-q)
$$

Richiedere il massimo locale se d è positivo. Altrimenti usare l’arresto automatico. Il codice risolve sistemi lineari senza costruire l’inversa. La seconda decisione riguarda l’acquisto dell’osservazione alternativa.

### Incertezza e valore dell’informazione

Con rumore gaussiano ipotizzato σ = 0,03, **VOI** stima quanto potrebbe migliorare la prossima decisione nello stesso contesto. Le [regole di selezione](../SPEACE-WSNE-26/selezione.py) adottano densità φ e funzione di ripartizione Φ della normale standard.

$$
s=\frac{\sigma h}{\sqrt{1+h}},\qquad z=\frac{|d|}{s},\qquad V=s\varphi(z)-|d|\Phi(-z)
$$

V confronta il valore della scelta dopo una nuova osservazione con quello attuale. Vicino alla soglia un esito può cambiare l’azione. Il modello non garantisce che il contesto ricorra.

La regressione locale decide se richiedere i passi pieni per la funzione corrente. La regressione temporale della scheda 7.2 interviene sull’intera riserva e riceve un segnale diverso. Mantenere separati dati, coefficienti e orizzonti.

## 6. Regolare il costo della deliberazione

**Costo iniziale.** CPM01 consulta quattro profili locali per ciascuna sequenza. Dalla [fase 20](../SPEACE-WSNE-20/risultati.json) si ricavano 296,142 J su 179 visite di REG24 e 166,7912 J per META. Dalla [fase 25](../SPEACE-WSNE-25/risultati.json) si ricavano 141,8361 J per CF, 132,0349 J per META e 12 decisioni medie di CF. Il divario fra due politiche approssima il costo di un ramo con possibili effetti confondenti.

$$
J_v=\frac{296.142}{179},\qquad r=\frac{166.7912}{296.142},\qquad C_0=\frac{141.8361-132.0349}{12}
$$

### Quote energetiche

Il ciclo c con n visite dispone di una quota nominale α. Vale 1 nei cicli 1–4, 0,8 nei cicli 5–7 e poi segue blocchi di cinque cicli con quote 0,40, 0,65 e 0,50 ruotate per seme. Il saldo B parte da zero. E indica i joule lordi del ciclo. La funzione clip limita il primo argomento agli estremi indicati.

$$
B_c=B_{c-1}+\alpha_c n_c J_v-E_c
$$

$$
q_c=\alpha_c+\mathrm{clip}\left(\frac{B_{c-1}}{4n_cJ_v},-0.2,0.2\right)
$$

La correzione usa solo consumi passati. Il limite di arresti ordinari consecutivi è sei se q è sotto r − 0,07, uno se supera r + 0,07 e due altrimenti. Una visita di rientro dopo un’assenza richiede la riserva, nei limiti del budget disponibile.

### Prezzo di una simulazione

Il [regolatore](../SPEACE-WSNE-31/piano.py) esprime la spesa prevista C in unità di costo storico per visita. Mantenere C al valore iniziale per tutti i gruppi, così il prezzo del ramo rimane confrontabile. La soglia K aumenta quando la quota disponibile diminuisce.

$$
K=\frac{0.005\,C}{J_v\max(0.20,q)}
$$

Simulare solo se V supera K e le risorse lo consentono. Se il confronto viene saltato, attendere la stessa finestra temporale senza aggiornare la regressione. Una misura mancante e un beneficio osservato pari a zero hanno conseguenze diverse.

## 7. Pianificare i passi disponibili

T indica il tetto di 2.240 passi Adam. U è la somma dei passi già eseguiti sulla rete attiva e sulle alternative scartate. All’inizio del ciclo c sono noti il numero di visite presenti n e il numero di cicli futuri h = 37 − c. Il controllore ignora il calendario futuro e gli errori sui test.

| Metodo|Peso storico|Uso della memoria |
| ---|---|--- |
| RANDOM|0|Rilascio casuale con probabilità 0,5 |
| TRANSFER-META|1|Importa tutta la memoria |
| WEIGHTED-TRANSFER|S|Pesa per similarità dei segnali |
| GATED-TRANSFER|0 oppure 1|Apre solo per vantaggio positivo |
| AUTONOMOUS-META|Da 0 a S|Attenua o abbandona la memoria |

### Calcolo prima delle visite

Conservare 56 passi per ciclo futuro oppure ridurre il tasso r a 48 in caso di rilascio. Calcolare R una volta per ciclo, per difetto a multipli di otto, conservando se possibile una finestra per visita corrente.

$$
R_c=\max\left(0,\min\left(T-U-8n,8\left\lfloor\frac{h r_c}{8}\right\rfloor\right)\right)
$$

Prima di ogni visita ricalcolare la disponibilità A usando U aggiornato. Indicare con m il numero di altre visite ancora da svolgere nel ciclo dopo quella in esame.

$$
A=\max(0,T-U-R_c-8m),\qquad M=\min(24,A)
$$

Il massimo locale M limita la rete attiva. Per simulare richiedere A almeno pari a 48, così entrambi i percorsi possono usare 24 passi. Aggiungere a U solo i passi realmente svolti. Se M è zero, continuare a registrare e valutare. L’archivio può ancora selezionare un’altra versione.

## 7.1. Proteggere l’energia e controllare il confronto

Usare come riferimento storico 159,246638 J per sequenza dalla fase 24. G indica il consumo lordo fino alla fine del ciclo precedente, inclusa la regolazione. Proteggere F = 4 J per il ciclo corrente e per ciascuno degli h cicli futuri. Nei cicli con rilascio usare 3,5 J. Sottrarre il costo C per ciascuno dei b rami già aperti nel ciclo.

$$
A_J=159.246638-G-(h+1)F-bC,\qquad A_J\geq C
$$

La verifica in joule riguarda solo la possibilità di simulare un’alternativa. L’addestramento della rete attiva può proseguire anche quando il saldo è negativo. La quota energetica della scheda 6 continua a regolare l’arresto automatico in tutti i metodi.

### Come interpretare le cinque condizioni

**RANDOM** fornisce un riferimento per ciascuna coppia di seme e flusso. Il metodo usa gli stessi tassi e le stesse estrazioni degli altri gruppi. Mantiene costante la probabilità di rilascio, senza importare dati o aggiornare la regressione temporale.

**TRANSFER-META** importa dodici finestre con peso unitario. Tutti i metodi con memoria aggiornano la componente locale allo stesso modo. Il peso storico determina quanto contribuisce la sequenza importata.

**WEIGHTED-TRANSFER** confronta i segnali ambientali, mentre **GATED-TRANSFER** valuta se la memoria ha migliorato la previsione del vantaggio di rilascio. **AUTONOMOUS-META** combina i due segnali. Le schede 7.4 e 7.5 mostrano i calcoli.

### Cosa rimane misurabile

Confrontare ogni metodo con RANDOM per descrivere in quali sequenze perde precisione. Confrontare poi il danno di AUTONOMOUS-META con quello del trasferimento integrale sulle stesse sequenze. Il riferimento casuale differisce dai metodi con memoria anche per l’assenza di apprendimento locale.

Per distinguere completamente l’effetto dell’importazione da quello dell’apprendimento locale servirebbe una sesta politica che impari da zero. In questa fase la misura di danno comprende entrambi i contributi.

## 7.2. Assegnare una riserva in modo causale

**Disegno sequenziale.** Ogni metodo effettua dodici scelte per sequenza ai cicli 1, 4, 7 e così via fino al 34. Ogni finestra dura tre cicli. Nei primi due, A = 1 riduce i tassi da 56 passi e 4 J a 48 passi e 3,5 J. A = 0 li mantiene fissi. Nel terzo ciclo ripristinare i tassi fissi in entrambi i casi. Al ciclo 37 usare la riserva fissa con orizzonte futuro nullo.

| Posizione|Controllo|Dato osservato |
| ---|---|--- |
| Prima|Estrarre A una sola volta|Utilità immediata |
| Seconda|Mantenere A|Effetto della scelta mantenuta |
| Terza|Ripristinare la regola fissa|Effetto residuo e aggiornamento |

### Contesto prima dell’estrazione

Indicare con c il primo ciclo della finestra e con U i passi già usati. La seconda componente di x indica quanto tempo è trascorso. La terza quantifica il margine di passi rispetto a una spesa di 56 per ciclo residuo, incluso il corrente. Un valore negativo indica scarsità.

$$
x=\left(1,\frac{c-1}{36},\mathrm{clip}\left(\frac{2240-U-56(38-c)}{224},-1,1\right)\right)^\top
$$

Inizializzare la componente locale con identità e zeri. Per B e v combinare memoria e dati locali come nella scheda 7.4. RANDOM mantiene V = 0. Il vantaggio previsto di liberare risorse è una funzione lineare del contesto, regolarizzata per contenere le oscillazioni sui primi dati.

$$
V=x^\top B^{-1}v
$$

Se V è positivo usare probabilità p = 0,75 di liberare. Se è negativo usare 0,25. A parità usare 0,5. Estrarre un numero uniforme in [0,1) e liberare se è inferiore a p. Inizializzare il generatore Python con 310000 più due volte il seme più uno per IID o zero per STR. Registrare contesto, previsione, probabilità, estrazione e azione prima degli esiti.

Usare le stesse estrazioni nei cinque gruppi per ciascuna coppia di seme e flusso. Il contesto può divergere già dopo la prima scelta.

## 7.3. Apprendere il valore temporale della riserva

Per ogni ciclo calcolare l’utilità u dalle n visite. Usare l’errore di addestramento eᵢ misurato dopo ciascuna visita, i passi totali S comprese le alternative e i joule E fino al controllo. L’utilità premia errori piccoli e spese contenute. I coefficienti e le scale sono scelte sperimentali fissate prima della raccolta.

$$
u=0.25-\frac{1}{n}\sum_{i=1}^{n}\min(1,e_i/0.05)-0.05\frac{S}{60}-0.05\frac{E}{4}
$$

### Aggiornare solo alla chiusura

Mediare le tre utilità. RANDOM registra il bersaglio senza aggiornare le statistiche locali. Moltiplicare per l’inverso della probabilità dell’azione osservata con segno positivo se si libera, negativo se si conserva. Il valore atteso condizionato alla storia stima la differenza fra le due assegnazioni. Una singola osservazione può essere molto rumorosa.

$$
u_{123}=\frac{u_1+u_2+u_3}{3},\qquad y=u_{123}\frac{A-p}{p(1-p)}
$$

$$
B_L\leftarrow B_L+xx^\top,\qquad v_L\leftarrow v_L+xy
$$

Per distinguere gli effetti temporali sostituire la media con ciascuna utilità separatamente. Mediare i risultati delle 24 finestre per seme sui due flussi. Ricampionare i dieci semi mantenendo le sequenze intere. La stima riguarda l’assegnazione congiunta dei due tassi sulle storie incontrate. La riduzione della riserva può anche lasciare invariata la spesa effettiva.

### Separare le unità di analisi

Ogni politica con estrazione genera 240 finestre, dodici per ciascuna delle venti sequenze. Per ciascuna posizione calcolare prima la media delle 24 finestre di ogni seme, poi la media sui dieci semi. Il risultato è condizionato alle storie della politica considerata. Evitare di sommare le 1.200 finestre in un unico campione.

Il test principale riguarda il danno medio rispetto a RANDOM. L’effetto di assegnazione è un’analisi secondaria dell’utilità locale che combina addestramento e risorse.

## 7.4. Trasferire e pesare la memoria storica

Per il seme s cercare la sequenza META del seme s − 100 nel regime opposto fra i [blocchi della fase 30](https://github.com/rigeneproject/tetha-speace/tree/main/SPEACE-WSNE-30/blocchi). Per STR usare IID, per IID usare STR. Si importano le statistiche delle dodici finestre e la serie dei segnali di cambio. Rete, archivio, protezioni SI, modello VOI e contatori ripartono da zero.

### Regressione con peso storico variabile

Indicare con H e b i contributi storici dei contesti x e dei bersagli y della scheda 7.3. La matrice locale parte dall’identità di ordine tre e il vettore locale da zero. A ogni nuova finestra ricostruire B e v da questi due archivi separati. La penalità identità entra una volta sola.

$$
H=\sum_{j=1}^{12}x_j x_j^\top,\qquad b=\sum_{j=1}^{12}x_j y_j
$$

$$
B=B_L+wH,\qquad v=v_L+wb
$$

Calcolare sempre le due previsioni di controllo, con w = 0 e con w = 1. La prima usa esclusivamente l’esperienza locale e la seconda include l’intero archivio. Il peso effettivo modifica solo il contributo storico. Non riscrivere gli esempi locali o moltiplicare nuovamente un archivio già attenuato.

### Similarità dei segnali osservati

Usare i segnali dei cicli dal quinto a quello precedente la scelta, limitati ai dodici più recenti. Applicare gli stessi indici temporali alla sorgente. Con meno di quattro posizioni porre S = 0,5. Altrimenti calcolare la quota m di segnali mancanti e le frequenze di coincidenza a ritardi uno e tre.

$$
r_d=\frac{\sum_{i=d+1}^{n}\mathbf{1}(o_i=o_{i-d},\ o_i\ne\emptyset)}{n-d}
$$

$$
S=\exp\left(-2\sum_{k=1}^{3}|z_k-z'_k|\right),\qquad z=(m,r_1,r_3)
$$

La firma con apice proviene dalla sorgente. Le coppie con segnali mancanti restano nel denominatore. Segnali identici producono S = 1. Questa similarità descrive il comportamento dei segnali osservati e non garantisce che una politica sia utile.

## 7.5. Decidere quando abbandonare la memoria

All’inizio della sequenza porre D = 0. Conservare le due previsioni della scheda 7.4 prima di estrarre l’azione. Alla fine della finestra confrontare gli errori assoluti sul medesimo bersaglio y. Il pedice zero indica il modello locale, uno il modello con memoria piena. Usare il nuovo D soltanto dalla finestra successiva.

$$
D'=0.7D+0.3\left(|V_0-y|-|V_1-y|\right)
$$

Un incremento del vantaggio favorisce la memoria piena. Il segnale misura la qualità delle previsioni sul bersaglio ponderato. La MSE dei test serve soltanto alla valutazione successiva.

### Regole di selezione

GATED-TRANSFER assegna peso uno se D è positivo e zero negli altri casi. WEIGHTED-TRANSFER usa S. AUTONOMOUS-META applica la seguente regola finché la memoria è disponibile.

$$
w=S\,\mathrm{clip}\left(1+\frac{D}{0.05},0,1\right)
$$

Dopo ogni finestra incrementare il contatore di allarme quando D aggiornato è minore o uguale a −0,025. Altrimenti azzerarlo. Due allarmi consecutivi disattivano la memoria per tutte le scelte successive della sequenza. Proseguire con la regressione locale. Le previsioni di controllo rimangono nel registro a scopo diagnostico.

Un peso nullo può precedere la disattivazione definitiva. Per distinguerli consultare weight e dropped in [interventi.csv](../SPEACE-WSNE-31/interventi.csv). Un abbandono alla chiusura dell’ultima finestra non influenza altre decisioni.

### Esempio dal blocco 01, seme 3406 in STR

AUTONOMOUS-META importa il seme 3306 in IID. Al ciclo 1 il vantaggio locale è zero e quello storico pieno è −0,24162. Con S = 0,5 e D = 0, il peso è 0,5. La regressione combinata fornisce −0,18338. L’estrazione 0,22254 è inferiore alla probabilità 0,25 e avviene il rilascio.

Al ciclo 4 D vale +0,07249. Al ciclo 10 la similarità scende a 0,36788. Il vantaggio D è ancora positivo e il peso segue la similarità. Confrontare i dati con il [bilancio per ciclo](../SPEACE-WSNE-31/bilancio.csv).

## 8. Misurare il ciclo completo con CPM01 e NVML

Per avviare una campagna nuova, aggiungere PyTorch all’ambiente della scheda 1. Impostare la variabile PowerShell sulla directory che contiene cpm.py. La raccolta usa una sola GPU CUDA visibile, con indice NVML 0. Evitare carichi concorrenti e tenere stabile il profilo di alimentazione.

~~~powershell
& $py -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cu128
$cpm = Join-Path $HOME "Desktop/GenAI Lab/CPM01"
& $py SPEACE-WSNE-31/replica.py --cpm $cpm
~~~

Il programma stampa una cartella temporanea. Dopo il riscaldamento, misurare il fondo per almeno cinque secondi prima e dopo ciascun blocco. Sincronizzare CUDA prima di leggere il contatore energetico cumulativo NVML in millijoule e il tempo monotono in secondi. Il [runtime](../SPEACE-WSNE-24/runtime24.py) controlla i codici di ritorno della libreria.

### Costo stimato di un ramo

Cronometrare copia e ottimizzazione alternativa tra i primi due istanti, poi congelamento e rilascio del riferimento temporaneo fra gli ultimi due. Escludere l’addestramento del percorso attivo fra le due finestre. Per ogni ciclo con rami usare la durata media per ramo e la potenza lorda media fino alla lettura di controllo, prima di aggiornare lo stato.

$$
\Delta t=(t_1-t_0)+(t_3-t_2),\qquad S_c=P_c\frac{\sum_i\Delta t_i}{N_c}
$$

La stima S è diagnostica. La lettura di fine ciclo include anche il controllo. Il costo iniziale del ramo rimane fisso. Non sommare la stima S alla misura NVML che comprende già il ramo. Nella stima manca il lavoro differito sugli esempi futuri.

### Consumo della scheda

$$
E_g=\frac{J_f-J_i}{1000},\qquad E_n=E_g-P_{\mathrm{fondo}}(t_f-t_i)
$$

J rappresenta la lettura in millijoule. Interpolare la potenza fra i punti medi delle finestre di fondo al centro della sequenza. Mantenere anche le stime nette negative. Il contatore riguarda l’intera GPU, senza misura della CPU o della presa. Il caricamento della memoria entra nel consumo. Sono esclusi riscaldamento, esame separato, scrittura dei log e consulenza aggregata finale.

### Controllare le letture anomale

A ogni ciclo leggere anche la potenza NVML in milliwatt e dividerla per mille. Usare il contatore cumulativo per l’energia. Segnalare le sequenze sopra 250 J senza eliminarle. Riportare la mediana dei joule, le medie per metà della raccolta e il confronto con TRANSFER-META omettendo a turno un seme.

## 9. Valutare precisione, lavoro e consumo

Per ogni assenza completa registrare la MSE al termine dell’ultimo ciclo attivo, alla fine del terzo ciclo assente e dopo la visita di ritorno. Il secondo valore è la misura di conservazione. Il secondo meno il primo misura l’oblio. Un valore negativo indica una riduzione dell’errore durante l’assenza. Escludere gli episodi senza ritorno osservato.

### Calcolare il danno prima della media

M indica la MSE sulle cinque funzioni ai cicli 5–37 per seme i, flusso f e gruppo g. R indica RANDOM. Calcolare separatamente il danno in ciascun flusso. Poi mediare i due valori per seme. Un guadagno su STR non compensa una perdita su IID.

$$
H_{ifg}=\max(0,M_{ifg}-M_{ifR}),\qquad H_{ig}=\frac{H_{i,\mathrm{STR},g}+H_{i,\mathrm{IID},g}}{2}
$$

Nell’[analisi](../SPEACE-WSNE-31/analisi.py) usare come differenza per seme il danno di AUTONOMOUS-META (A) meno quello di TRANSFER-META (T). Il test bilaterale assume scambiabilità dei segni sotto l’ipotesi nulla. Enumerare tutte le combinazioni dei dieci segni.

$$
\delta_i=H_{iA}-H_{iT}
$$

$$
p=\frac{1}{1024}\sum_{\varepsilon\in\{-1,1\}^{10}}\mathbf{1}\left(\left|\sum_i\varepsilon_i\delta_i\right|\geq\left|\sum_i\delta_i\right|\right)
$$

### Criteri congiunti stabiliti prima delle misure

| Indicatore|Soglia di successo |
| ---|--- |
| Danno medio con T positivo|A ≤ 80% di T |
| Differenza MSE globale|Al massimo +0,0002 |
| Joule lordi medi|A ≤ 105% di T |
| Test esatto sul danno|p al massimo 0,05 |
| Passi di ogni metodo|Massimo 2.240 in ogni sequenza |
| Differenza MSE prima del rientro|Al massimo +0,0005 |
| Differenza MSE finale, cicli 33–37|Al massimo +0,0002 |

Tutti i criteri devono valere contemporaneamente. I margini sulle medie sono operativi. Per gli intervalli descrittivi ricampionare 10.000 volte con reinserimento i dieci semi mantenendo le coppie. Riportare i percentili 2,5 e 97,5.

## 10. Leggere i registri e diagnosticare i limiti

I [20 blocchi compressi](https://github.com/rigeneproject/tetha-speace/tree/main/SPEACE-WSNE-31/blocchi) contengono ciascuno cinque sequenze e due finestre di fondo. Per unire le tabelle usare seme, flusso e gruppo, poi aggiungere ciclo e funzione quando pertinenti. I numeri di ciclo vanno da 1 a 37. Le funzioni sono numerate da 0 a 4.

| File|Unità di lettura|Controllo principale |
| ---|---|--- |
| costi.csv|Una sequenza|Verificare passi, MSE e danno per flusso. |
| cicli.csv|Un ciclo|Sommare joule, secondi e passi per sequenza. Il saldo usa il lordo. |
| bilancio.csv|Un ciclo|Verificare passi cumulati, riserve, costi e previsioni. |
| rami.csv|Una scelta|Confrontare valore, prezzo e apertura. I campi vuoti non sono zeri. |
| assenze.csv|Un episodio completo|Confrontare uscita, conservazione e recupero dopo la visita. |
| previsioni.csv|Una previsione distinta|Controllare il rischio stimato e la presenza successiva. |
| memoria.csv|Una sequenza|Verificare seme e regime di origine. |
| interventi.csv|Una finestra|Controllare peso, esclusione, scelta e utilità. |
| risultati.json|Metodo e contrasto|Controllare la sezione primary e le differenze per seme. |

### Tre verifiche per interpretare il risultato

**Esaurimento.** Il campo limited conta le visite con meno di 24 passi disponibili. Il campo exhausted conta quelle senza passi residui. La MSE tail media le cinque funzioni ai cicli 33–37. Confrontarla con la MSE globale per rilevare un peggioramento concentrato in coda.

**Estrazioni.** Unire le finestre per seme, flusso e ciclo iniziale. Confrontare il valore estratto e le azioni assegnate. Ogni estrazione deve coincidere nei cinque metodi.

**Consulenza.** [CPM01](../SPEACE-WSNE-31/consultazione.py) restituisce proposte per il nodo locale. Il profilo medio usa tempo t in secondi, energia E in joule e quota Q di ritorni delle regole variabili con MSE dopo la visita entro 0,05. Se Q satura, il punteggio dipende soprattutto dai costi.

$$
\mathrm{score}=\frac{Q}{1+t/30+E/3000}
$$

## 11. Riprodurre, controllare e pubblicare

### Riprendere dopo un’interruzione

Ogni blocco è scritto in un file temporaneo e diventa definitivo solo dopo la finestra finale di fondo. Nella directory di lavoro stampata da replica.py, rilanciare l’esecutore con lo stesso ambiente e lo stesso CPM01. Il codice controlla la configurazione e l’ordine dei blocchi già presenti. Un blocco incompleto viene ripetuto per intero. Non mescolare configurazioni diverse. Annotare qualsiasi riavvio nel rapporto.

Dalla radice del progetto impostare $s sulla directory della fase. Impostare $lavoro sulla directory temporanea da riprendere. Usare percorsi assoluti per interprete e CPM01 come nelle schede 1 e 8.

~~~powershell
$s = (Resolve-Path SPEACE-WSNE-31).Path
Push-Location $lavoro
& $py "$s/esperimento31.py" $cpm
& $py "$s/analisi.py"
& $py "$s/controlli.py"
& $py "$s/grafico.py"
& $py "$s/consultazione.py" $cpm
Pop-Location
~~~

Eseguire una riga alla volta e controllare il codice di uscita. In caso di errore esaminare la prima verifica fallita prima di procedere. Non sostituire i dati pubblicati con una nuova raccolta.

### Catena di controllo

**1. Registri grezzi.** [verifica31.py](../SPEACE-WSNE-31/verifica31.py) ricostruisce la regressione dai soli esiti maturati. [bilancio.py](../SPEACE-WSNE-31/bilancio.py) ricontrolla tetto, tempi, riserve, interventi e arresti. Eseguire senza opzione Python di ottimizzazione, che disattiverebbe le asserzioni.

**2. Dati derivati.** [controlli.py](../SPEACE-WSNE-31/controlli.py) ricostruisce il test dai CSV. [replica.py](../SPEACE-WSNE-31/replica.py) confronta otto CSV, due grafici e statistiche byte per byte e verifica i profili. La nuova campagna può cambiare perché i tempi e il saldo fisico influenzano le scelte.

**3. Pubblicazione.** Tenere separati protocollo e risultati. Escludere ambiente virtuale, percorsi privati, credenziali e modulo CPM01. Verificare un clone con conversione automatica dei fine riga abilitata. Dopo il push confrontare gli alberi Git delle fasi, poi controllare la [replica automatica](https://github.com/rigeneproject/tetha-speace/actions) su Windows e Ubuntu.

## Appendice. Previsione e gestione delle versioni

### Dal segnale di cambio alla probabilità

Fra le funzioni 0, 1 e 2 il controllore registra l’indice con l’errore di supporto più alto se questo supera 0,08 dopo il primo ciclo. Altrimenti inserisce un’osservazione mancante. Per ogni funzione j, contare le occorrenze nelle ultime 2, 5 e 12 posizioni. Su ciascuna finestra applicare una correzione di uno per categoria. Usare poi la media delle tre distribuzioni.

$$
p_{j,n}=\frac{N_{j,n}+1}{3+\sum_{k=0}^2N_{k,n}},\qquad n\in\{2,5,12\}
$$

Tre indici uguali consecutivi indicano persistenza. In alternativa cercare il periodo più breve fra due e cinque che ricorra due volte senza osservazioni mancanti. Con una ricorrenza, REG assegna 0,90 all’elemento atteso e 0,05 agli altri. Senza ricorrenza combina in parti uguali la media delle finestre e la distribuzione uniforme.

CAL stima l’affidabilità del motivo specifico, del periodo e del tratto recente. Ogni affidabilità è il numero di successi più uno diviso per il numero di osservazioni più tre. La media pesata usa coefficienti 1, 1 e 2 rispettivamente. La probabilità del primo elemento del motivo ha minimo un terzo. Il residuo viene diviso tra le altre funzioni. Senza motivo CAL usa probabilità uniformi.

### Arbitraggio e archivio

Confrontare le previsioni con l’esito osservato j usando la perdita quadratica media sulle tre categorie. Conservare fino a sei differenze recenti fra le perdite di CAL e REG. Scegliere REG se ci sono almeno due differenze e la media supera 0,005. Altrimenti scegliere CAL.

$$
D(p,j)=\frac{1}{3}\sum_{k=0}^{2}(p_k-\mathbf{1}_{k=j})^2
$$

Quando serve una nuova versione, la competenza deve aver raggiunto almeno due visite mature. Con entrambi i posti occupati, il sistema confronta il candidato con le due versioni memorizzate. Una previsione affidabile può dare peso alla probabilità di nuova domanda. L’elemento con priorità minima viene escluso. Il test indipendente ricostruisce anche questo confronto, così una divergenza dell’archivio può essere distinta da un errore nel controllo dei passi.
