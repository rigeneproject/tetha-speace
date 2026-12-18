# SPEACE-WSNE-28. Manuale tecnico

**Obiettivo.** Verificare se accantonare risorse per i cicli futuri riduce l’errore degli ultimi cinque cicli, conservando precisione e competenze sotto un tetto di lavoro. Il [protocollo pubblico](https://github.com/rigeneproject/tetha-speace/commit/d96edf72f10d547abd92292b76745498998028fe) fissa ipotesi e soglie prima della raccolta. I risultati numerici sono nel [rapporto della fase 28](../SPEACE-WSNE-28/README.md).

### 1. Preparare l’ambiente

Lavorare dalla radice di [tetha-speace](https://github.com/rigeneproject/tetha-speace). Conservare la struttura delle cartelle. La fase 28 importa moduli delle fasi precedenti. Per ricostruire i risultati pubblicati sono sufficienti Python 3.12 e NumPy 2.5.5. Da PowerShell, in una copia pulita, creare un ambiente locale e usare sempre lo stesso interprete.

~~~powershell
py -3.12 -m venv .venv-wsne
$py = (Resolve-Path .venv-wsne/Scripts/python.exe).Path
& $py -m pip install numpy==2.5.5
& $py SPEACE-WSNE-28/test_piano.py
& $py SPEACE-WSNE-28/replica.py
~~~

### Scegliere tra replica e nuova misura

| Operazione|Requisiti aggiuntivi|Controllo atteso |
| ---|---|--- |
| Replica offline|Registri e profili salvati|Stessi byte per CSV, grafico e statistiche |
| Nuova misura|GPU CUDA, NVML con contatore cumulativo e CPM01|Nuovi dati fisici e verifica delle regole |
| Pubblicazione|Git e accesso al repository|Protocollo separato, dati completi e test automatici |

Per una nuova misura usare la configurazione testata su Windows con una RTX 3060 Laptop da 6 GiB, PyTorch 2.9.1+cu128 e runtime CUDA 12.8. Verificare driver e scheda con nvidia-smi. Il modulo cpm.py rimane esterno. Il programma confronta la sua impronta SHA-256 con [hardware.json](../SPEACE-WSNE-28/hardware.json) prima di caricarlo. Le istruzioni di avvio sono nella scheda 8.

L’esperimento usa una piccola rete sintetica. MSE indica l’errore quadratico medio. Theta-200M è stato impiegato nelle prime tre fasi della serie. Per WSNE-28 non occorre scaricarne i pesi.

## 2. Generare le esperienze appaiate

L’[esecutore](../SPEACE-WSNE-28/esperimento28.py) forma 20 blocchi combinando dieci semi da 3101 a 3110 con due ambienti. Ogni blocco contiene le cinque strategie sullo stesso flusso. Il generatore Python con seme 202628 permuta i blocchi e poi l’ordine dei metodi entro blocco. Si ottengono 100 sequenze indipendentemente reinizializzate di 37 cicli, per 3.700 cicli.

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

Per una durata attiva d, A conta le transizioni verso un’assenza e N tutte le transizioni osservate dopo d visite consecutive. I conteggi sono condivisi fra le due funzioni intermittenti. Per evitare duplicazioni, previsioni.csv riporta il calendario di STEP in STR ai cicli 8–36.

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

La politica E2 segue la rotazione 51, 52, 53 a partire dal seme 3101. A ogni finestra con ripasso, il massimo aumento dell’errore sulle sonde delle altre funzioni, diviso per 0,05 e limitato fra 0 e 1, fornisce D. Il potenziale diventa 0,6 volte il precedente più 0,4 D. Due valori consecutivi di D almeno pari a 0,2 e il superamento della soglia possono attivare la regolazione. Seguono due finestre refrattarie.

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

**STEP** usa una priorità preventiva senza biforcazioni. Quando una funzione intermittente ha almeno due visite attive consecutive, combina fragilità F, rischio di assenza H e probabilità massima P di un cambiamento concorrente. Indichiamo con q la quota energetica corretta e con r il rapporto tra i costi storici META e REG24 della fase 20.

$$
0.4F+0.4H+0.2P\geq 0.40+0.35(r-q)
$$

La fragilità media due indicatori limitati a uno, errore di supporto diviso per 0,04 e deriva quadratica dei parametri pesata da SI divisa per 0,001. Se manca la mappa, il secondo indicatore vale 0,5. Il superamento della soglia richiede la riserva piena.

### Prevedere il beneficio con una regressione ridge

Gli altri quattro controllori usano il vettore x con sei componenti. Sono intercetta, indicatore della funzione 4, errore minimo normalizzato, H, P e q. Inizializzare la matrice M con l’identità di ordine sei e il vettore v con zeri. Per ogni esito b concluso usare il contesto salvato al momento della decisione.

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

Il [regolatore](../SPEACE-WSNE-28/piano.py) esprime la spesa prevista C in unità di costo storico per visita. Solo PRED-HOME aggiorna C, con la procedura della scheda 8. La soglia K aumenta quando la quota disponibile diminuisce.

$$
K=\frac{0.005\,C}{J_v\max(0.20,q)}
$$

Per VOI, CAP, RESERVE e PRED-HOME simulare solo se V supera K e le risorse lo consentono. Se il confronto viene saltato, attendere la stessa finestra temporale senza aggiornare la regressione. Una misura mancante e un beneficio osservato pari a zero hanno conseguenze diverse.

## 7. Pianificare i passi disponibili

T indica il tetto di 2.240 passi Adam. U è la somma dei passi già eseguiti sulla rete attiva e sulle alternative scartate. All’inizio del ciclo c sono noti il numero di visite presenti n e il numero di cicli futuri h = 37 − c. Il controllore ignora il calendario futuro e gli errori sui test.

| Strategia|Come sceglie|Come protegge il futuro |
| ---|---|--- |
| STEP|Priorità preventiva|Nessun tetto e nessuna copia |
| VOI|Valore sopra il costo|Nessun tetto di passi |
| CAP|VOI con tetto T|Nessun accantonamento |
| RESERVE|VOI con tetto T|56 passi e 4 J per ciclo futuro |
| PRED-HOME|VOI con tetto T|Stime mobili di domanda, consumo e costo del ramo |

### Calcolo prima delle visite

Per RESERVE usare il tasso r = 56. Per PRED-HOME usare la domanda prevista D, inizialmente 60. La riserva R è fissa per il ciclo. Arrotondare per difetto a finestre di otto passi, lasciando quando possibile una finestra per visita corrente.

$$
r_c=\mathrm{clip}(0.9D_c,40,56)
$$

$$
R_c=\max\left(0,\min\left(T-U-8n,8\left\lfloor\frac{h r_c}{8}\right\rfloor\right)\right)
$$

Prima di ogni visita ricalcolare la disponibilità A usando U aggiornato. Indicare con m il numero di altre visite ancora da svolgere nel ciclo dopo quella in esame. Per CAP usare direttamente A = T − U.

$$
A=\max(0,T-U-R_c-8m),\qquad M=\min(24,A)
$$

Il massimo locale M limita la rete attiva. Per simulare richiedere A almeno pari a 48, così entrambi i percorsi possono usare 24 passi. Aggiungere a U solo i passi realmente svolti. Se M è zero, continuare a registrare e valutare. L’archivio può ancora selezionare un’altra versione.

## 7.1. Stimare domanda e riserva energetica

S indica i passi realmente eseguiti nel ciclo, comprese le copie. L conta le visite che consumano interamente un massimo inferiore a 24, compreso zero. La domanda osservata Y aggiunge una finestra per ciascun limite raggiunto. È una stima condizionata dalla politica, perché la domanda senza vincoli rimane ignota.

$$
Y_c=\min(120,S_c+8L_c),\qquad D_{c+1}=0.75D_c+0.25Y_c
$$

Per PRED-HOME inizializzare la previsione energetica F a 4 J. A fine ciclo leggere i joule lordi E fino all’istante di controllo, prima di aggiornare le stime. Limitare il campione usato per l’aggiornamento. Per RESERVE mantenere F a 4 J.

$$
F_{c+1}=0.75F_c+0.25\,\mathrm{clip}(E_c,2,6)
$$

### Condizione energetica per aprire un ramo

Il riferimento storico è 159,246638 J per sequenza dalla fase 24. G indica il consumo lordo fino alla fine del ciclo precedente, inclusa la regolazione. Accantonare F per il ciclo corrente e per ciascuno degli h cicli futuri. Sottrarre il costo C per ciascuno dei b rami già aperti nel ciclo.

$$
A_J=159.246638-G-(h+1)F_c-bC,\qquad A_J\geq C
$$

Questa condizione riguarda solo le simulazioni facoltative dei due metodi con riserva. Il consumo reale della scheda può superare il riferimento. Il saldo delle quote della scheda 6 continua a regolare l’arresto automatico in tutti i metodi.

### Esempio verificabile, blocco 01, seme 3106 in STR

PRED-HOME protegge 36 × 54 = 1.944 passi e 144 J per il futuro al ciclo 1. Osserva 120 passi e 6,668 J. La nuova domanda è 75 e la previsione energetica sale a 4,5 J dopo il limite a 6 J. Al ciclo 2 la riserva è di 1.960 passi e 157,5 J.

Al ciclo 13, funzione 3, il saldo di 11,687 J basterebbe, ma restano solo 32 passi utilizzabili. Al ciclo 15 la stessa funzione trova 96 passi e 20,668 J e apre il ramo. Al ciclo 19 i 264 passi disponibili basterebbero, ma il saldo è negativo. Confrontare [bilancio.csv](../SPEACE-WSNE-28/bilancio.csv) e [rami.csv](../SPEACE-WSNE-28/rami.csv).

## 8. Misurare il ciclo completo con CPM01 e NVML

Per avviare una campagna nuova, aggiungere PyTorch all’ambiente della scheda 1. Impostare la variabile PowerShell sulla directory che contiene cpm.py. La raccolta usa una sola GPU CUDA visibile, con indice NVML 0. Evitare carichi concorrenti e tenere stabile il profilo di alimentazione.

~~~powershell
& $py -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cu128
$cpm = Join-Path $HOME "Desktop/GenAI Lab/CPM01"
& $py SPEACE-WSNE-28/replica.py --cpm $cpm
~~~

Il programma stampa una cartella temporanea. Dopo il riscaldamento, misurare il fondo per almeno cinque secondi prima e dopo ciascun blocco. Sincronizzare CUDA prima di leggere il contatore energetico cumulativo NVML in millijoule e il tempo monotono in secondi. Il [runtime](../SPEACE-WSNE-24/runtime24.py) controlla i codici di ritorno della libreria.

### Costo stimato di un ramo

Cronometrare copia e ottimizzazione alternativa tra i primi due istanti, poi congelamento e rilascio del riferimento temporaneo fra gli ultimi due. Escludere l’addestramento del percorso attivo fra le due finestre. Per ogni ciclo con rami usare la durata media per ramo e la potenza lorda media fino alla lettura di controllo, prima di aggiornare il prezzo.

$$
\Delta t=(t_1-t_0)+(t_3-t_2),\qquad S_c=P_c\frac{\sum_i\Delta t_i}{N_c}
$$

$$
C'=0.75C+0.25\,\mathrm{clip}(S_c,0.1C_0,4C_0)
$$

Solo PRED-HOME aggiorna C. Senza rami mantiene il valore precedente. La lettura di fine ciclo include anche la regolazione. La stima S non si somma alla misura NVML, che comprende già il ramo. Nella stima manca il lavoro differito sugli esempi futuri.

### Consumo della scheda

$$
E_g=\frac{J_f-J_i}{1000},\qquad E_n=E_g-P_{\mathrm{fondo}}(t_f-t_i)
$$

J rappresenta la lettura in millijoule. Interpolare la potenza fra i punti medi delle finestre di fondo al centro della sequenza. Mantenere anche le stime nette negative. Il contatore riguarda l’intera GPU, senza misura della CPU o della presa. Sono esclusi riscaldamento, esame separato, scrittura dei log e consulenza aggregata finale.

## 9. Valutare precisione, lavoro e consumo

Per ogni assenza completa registrare la MSE al termine dell’ultimo ciclo attivo, alla fine del terzo ciclo assente e dopo la visita di ritorno. Il secondo valore è la misura di conservazione. Il secondo meno il primo misura l’oblio. Un valore negativo indica una riduzione dell’errore durante l’assenza. Escludere gli episodi senza ritorno osservato.

### Unità di analisi

L’[analisi](../SPEACE-WSNE-28/analisi.py) media prima gli episodi entro sequenza. Per ogni seme i calcola poi la media delle due condizioni STR e IID. Per una metrica Y, sottrarre la media di CAP da quella di PRED-HOME (PH). I dieci valori appaiati sono le repliche del test. I 3.700 cicli non sono repliche indipendenti.

$$
Y_{i,g}=\frac{Y_{i,g,\mathrm{STR}}+Y_{i,g,\mathrm{IID}}}{2},\qquad \delta_i=Y_{i,\mathrm{PH}}-Y_{i,\mathrm{CAP}}
$$

Usare la MSE sulle cinque funzioni ai cicli 33–37. Generare tutte le combinazioni di dieci segni positivi o negativi. Contare le somme con valore assoluto almeno pari a quello della somma osservata. Dividere per 1.024. Il test esatto bilaterale assume scambiabilità dei segni sotto l’ipotesi nulla.

$$
p=\frac{1}{1024}\sum_{\varepsilon\in\{-1,1\}^{10}}\mathbf{1}\left(\left|\sum_i\varepsilon_i\delta_i\right|\geq\left|\sum_i\delta_i\right|\right)
$$

### Criteri congiunti stabiliti prima delle misure

| Indicatore|Soglia di successo |
| ---|--- |
| MSE finale media|PH al massimo 80% di CAP |
| Joule lordi medi|PH al massimo 105% di CAP |
| Test esatto sulla MSE finale|p al massimo 0,05 |
| Passi di CAP, RESERVE e PH|Massimo 2.240 in ogni sequenza |
| Differenza MSE prima del rientro|Al massimo +0,0005 |
| Differenza MSE globale, cicli 5–37|Al massimo +0,0002 |

Tutti i criteri devono valere contemporaneamente. I margini sulle medie sono operativi. Per gli intervalli descrittivi ricampionare 10.000 volte con reinserimento i dieci semi mantenendo le coppie. Riportare i percentili 2,5 e 97,5.

## 10. Leggere i registri e diagnosticare i limiti

I [20 blocchi compressi](https://github.com/rigeneproject/tetha-speace/tree/main/SPEACE-WSNE-28/blocchi) contengono ciascuno cinque sequenze e due finestre di fondo. Per unire le tabelle usare seme, flusso e gruppo, poi aggiungere ciclo e funzione quando pertinenti. I numeri di ciclo vanno da 1 a 37. Le funzioni sono numerate da 0 a 4.

| File|Unità di lettura|Controllo principale |
| ---|---|--- |
| costi.csv|Una sequenza|Passi attivi più alternativi uguali al totale. Verificare anche la MSE finale. |
| cicli.csv|Un ciclo|Sommare joule, secondi e passi per sequenza. Il saldo usa il lordo. |
| bilancio.csv|Un ciclo|Verificare passi cumulati, riserve, costi e previsioni. |
| rami.csv|Una scelta|Confrontare valore, prezzo e apertura. I campi vuoti non sono zeri. |
| assenze.csv|Un episodio completo|Confrontare uscita, conservazione e recupero dopo la visita. |
| previsioni.csv|Una previsione distinta|Controllare il rischio stimato e la presenza successiva. |
| risultati.json|Metodo e contrasto|Controllare la sezione primary e le differenze per seme. |

### Tre verifiche per interpretare il risultato

**Esaurimento.** Il campo limited conta le visite con meno di 24 passi disponibili. Il campo exhausted conta quelle senza passi residui. La MSE tail media le cinque funzioni ai cicli 33–37. Confrontarla con la MSE globale per rilevare un peggioramento concentrato in coda.

**Previsioni.** Ai cicli 2–37 mediare lo scarto assoluto fra domanda prevista e Y e fra consumo previsto e joule osservati fino al controllo. Confrontare sulle stesse storie con 60 passi e 4 J. Separare le visite senza disponibilità da quelle a tetto già esaurito (hard_empty).

**Consulenza.** [CPM01](../SPEACE-WSNE-28/consultazione.py) restituisce proposte per il nodo locale. Il profilo medio usa tempo t in secondi, energia E in joule e quota Q di ritorni delle regole variabili con MSE dopo la visita entro 0,05. Se Q satura, il punteggio dipende soprattutto dai costi.

$$
\mathrm{score}=\frac{Q}{1+t/30+E/3000}
$$

## 11. Riprodurre, controllare e pubblicare

### Riprendere dopo un’interruzione

Ogni blocco è scritto in un file temporaneo e diventa definitivo solo dopo la finestra finale di fondo. Nella directory di lavoro stampata da replica.py, rilanciare l’esecutore con lo stesso ambiente e lo stesso CPM01. Il codice controlla la configurazione e l’ordine dei blocchi già presenti. Un blocco incompleto viene ripetuto per intero. Non mescolare configurazioni diverse. Annotare qualsiasi riavvio nel rapporto.

Dalla radice del progetto impostare $s sulla directory della fase. Impostare $lavoro sulla directory temporanea da riprendere. Usare percorsi assoluti per interprete e CPM01 come nelle schede 1 e 8.

~~~powershell
$s = (Resolve-Path SPEACE-WSNE-28).Path
Push-Location $lavoro
& $py "$s/esperimento28.py" $cpm
& $py "$s/analisi.py"
& $py "$s/controlli.py"
& $py "$s/grafico.py"
& $py "$s/consultazione.py" $cpm
Pop-Location
~~~

Eseguire una riga alla volta e controllare il codice di uscita. In caso di errore esaminare la prima verifica fallita prima di procedere. Non sostituire i dati pubblicati con una nuova raccolta.

### Catena di controllo

**1. Registri grezzi.** [verifica28.py](../SPEACE-WSNE-28/verifica28.py) ricostruisce la regressione dai soli esiti maturati. [bilancio.py](../SPEACE-WSNE-28/bilancio.py) ricontrolla tetto, tempi, riserve e arresti. Eseguire senza opzione Python di ottimizzazione, che disattiverebbe le asserzioni.

**2. Dati derivati.** [controlli.py](../SPEACE-WSNE-28/controlli.py) ricostruisce il test dai CSV. [replica.py](../SPEACE-WSNE-28/replica.py) confronta sei CSV, grafico e statistiche byte per byte e verifica i profili. La nuova campagna può cambiare perché i tempi e il saldo fisico influenzano le scelte.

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
