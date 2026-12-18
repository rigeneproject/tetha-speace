# SPEACE-WSNE-25 · Attribuzione causale del merito, memoria controfattuale e apprendimento persistente delle strategie di consolidamento

**La memoria ereditata cambia le scelte, ma in questa prova non migliora la conservazione.** PERSIST cambia 51 decisioni su 121 rispetto alla scelta ricalcolata senza l’esperienza precedente sugli stessi contesti. Nelle dieci destinazioni il suo errore prima del rientro è superiore dello 0,66% a CF, che azzera la memoria. PERSIST vince cinque volte su dieci. Il criterio primario non è raggiunto.

[Protocollo pubblico prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/f600be6b9b6b3c6ad76a5b441a6b20511f909bf9) · [Metodo](metodo.md) · [Statistiche](risultati.json) · [Rami](rami.csv) · [Costi](costi.csv) · [Cicli](cicli.csv) · [Assenze](assenze.csv) · [CPM01](cpm25.json)

![Conservazione, costo delle copie e differenza di errore PERSIST meno CF nelle dieci destinazioni](costi.svg)

## Trasferire il credito aiuta in un ambiente diverso?

Ogni coppia comprende una sorgente e una destinazione con semi distinti. Cinque coppie passano da cambi strutturati a casuali e cinque procedono in senso inverso. La rete FG da 4.735 pesi riparte da zero a ogni esperienza. PERSIST trasferisce soltanto le statistiche di regressione degli esiti conclusi, in media 10,5 per sorgente. CF azzera anche quelle. I due metodi condividono la stessa regola decisionale.

I dati seguenti sono medie sulle **dieci destinazioni** per strategia, con 77 assenze complete per metodo. La MSE prima del rientro si misura alla fine del terzo ciclo di assenza. Valori inferiori indicano maggiore precisione.

| Strategia | MSE all’uscita | Prima del rientro | Dopo la visita | Globale | Esame bilanciato |
|---|---:|---:|---:|---:|---:|
| STEP · riserva preventiva | 0,012971 | 0,012654 | 0,011740 | 0,005893 | 0,033203 |
| HIST · esiti medi per azione | 0,012793 | **0,012645** | 0,011804 | 0,005907 | 0,033536 |
| META · stima contestuale osservazionale | 0,012912 | 0,012736 | 0,011814 | 0,005962 | 0,032896 |
| CF · due alternative, memoria azzerata | 0,012802 | 0,012709 | 0,011872 | 0,005966 | 0,032914 |
| PERSIST · due alternative, memoria ereditata | 0,012830 | 0,012793 | 0,011803 | 0,005996 | 0,033135 |

### Criterio preregistrato

| PERSIST rispetto a CF | Obiettivo | Esito |
|---|---:|---:|
| MSE prima del rientro | Riduzione ≥ 5% | +0,66% ✗ |
| Test appaiato bilaterale | p ≤ 0,05 | 784/1024 = 0,765625 ✗ |
| Passi Adam inclusi i rami | Aumento ≤ 5% | −0,55% ✓ |
| MSE globale | Aumento ≤ 0,002 | +0,000030 ✓ |

La differenza media di MSE prima del rientro è +0,000084. L’intervallo bootstrap descrittivo al 95% va da −0,000161 a +0,000419. Il risultato lascia incertezza sulla direzione dell’effetto. Anche l’oblio medio offre poco margine di miglioramento. In tutti i gruppi la MSE scende leggermente durante l’assenza.

Nel passaggio STR → IID la MSE media di PERSIST è 0,014073 contro 0,013812 di CF. In IID → STR è 0,011513 contro 0,011606. Ogni direzione comprende appena cinque coppie. I due ambienti hanno anche semi e calendari differenti.

## Quanto è attendibile il merito osservato?

Quando una funzione stabile può fermarsi prima, CF e PERSIST scelgono un’azione e calcolano anche l’alternativa a partire dallo stesso stato. Congelano le due reti dopo la singola ottimizzazione. Alla prima visita utile, da tre a sei cicli dopo, le valutano sugli stessi 16 nuovi esempi. Solo la rete scelta continua ad apprendere. La differenza fra le copie misura il beneficio **locale** di riservare 24 passi. Non misura cosa sarebbe successo facendo proseguire entrambe le traiettorie.

| Metodo e fase | Scelte | Esiti conclusi | Meglio 24 passi | Meglio arresto | Pareggi | Azione migliore scelta¹ |
|---|---:|---:|---:|---:|---:|---:|
| CF sorgente | 121 | 104 | 39 | 22 | 43 | 30/61 |
| PERSIST sorgente | 122 | 105 | 38 | 25 | 42 | 25/63 |
| CF destinazione | 119 | 106 | 28 | 27 | 51 | 29/55 |
| PERSIST destinazione | 121 | 108 | 29 | 29 | 50 | 23/58 |

¹ Fra gli esiti con beneficio diverso da zero, senza applicare al giudizio di precisione la penalità energetica usata durante la scelta.

Delle 483 biforcazioni, 423 maturano e 60 restano aperte al termine. Fra le 423 concluse, in 186 casi l’arresto selettivo compie comunque tutti i passi e le reti coincidono. Nei 237 casi con esiti diversi, **124 volte (52,3%)** la variazione dell’errore lungo la traiettoria attiva e il vantaggio locale dell’azione scelta hanno segni opposti. Un miglioramento osservato può quindi accompagnarsi a un’alternativa locale migliore. Le decisioni entro sequenza sono correlate.

Nelle destinazioni PERSIST riserva 24 passi in 77 scelte su 121. L’esperienza ereditata modifica il 42,1% delle scelte a parità di contesto. Un controllo esplorativo aggiunto durante la raccolta mostra una riduzione del 9,93% della MSE di previsione del beneficio normalizzato sui 108 esiti maturati, da 0,000497 a 0,000447. La riduzione riguarda la stima numerica sulla stessa storia. PERSIST seleziona l’azione localmente più precisa in appena 23 casi su 58 informativi. Per scegliere serve anche prevedere correttamente da quale parte della soglia cade il beneficio.

## Quanto costano i rami scartati?

Nelle destinazioni i passi medi e i joule per sequenza comprendono il lavoro controfattuale. Le ultime due colonne includono anche il costo di apprendere nella sorgente.

| Metodo | Passi attivi | Passi scartati | Passi totali | Secondi | J lordi | J netti stimati | Passi per coppia | J lordi per coppia |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| STEP | 2275,2 | 0 | 2275,2 | 6,217 | 135,59 | 43,76 | 4506,4 | 265,28 |
| HIST | 2333,6 | 0 | 2333,6 | 6,335 | 133,50 | 38,25 | 4655,2 | 254,36 |
| META | 2268,0 | 0 | 2268,0 | 6,321 | 139,64 | 42,22 | 4561,6 | 264,07 |
| CF | 2246,4 | 225,6 | 2472,0 | 6,626 | 141,32 | 40,77 | 4916,8 | 283,67 |
| PERSIST | 2266,4 | 192,0 | 2458,4 | 6,814 | 148,29 | 45,60 | 4915,2 | 288,29 |

Le copie scartate richiedono 7.608 passi Adam nell’intera campagna. Rispetto a META, CF riduce la MSE prima del rientro dello 0,21% con l’8,99% di passi in più nelle destinazioni. PERSIST richiede l’8,05% di passi in più di STEP. Rispetto a CF consuma in media 6,97 J lordi in più per destinazione, con intervallo descrittivo da −5,49 a +19,74 J. Il confronto non dimostra un vantaggio energetico.

**CPM01 assegna il punteggio più alto a STEP** sui profili medi delle due esperienze. STEP richiede meno passi e meno tempo per coppia. HIST mostra il consumo lordo medio più basso e la minore MSE prima del rientro nelle destinazioni, appena 0,000009 sotto STEP. La qualità usata da CPM01, ossia la quota di ritorni delle regole variabili entro MSE 0,05 dopo la visita, raggiunge il 100% in tutti i gruppi. Tempo ed energia determinano quindi la graduatoria. Manterrei STEP come riferimento computazionale e HIST come confronto per la conservazione.

Sulla [RTX 3060 Laptop](hardware.json) NVML registra **13.556,67 J lordi** nelle 100 sequenze da 37 cicli. La correlazione fra tempo e joule è 0,756. In 151 cicli il contatore rimane invariato. Si confrontano sequenze complete. La potenza di fondo varia fra 12,13 e 22,91 W e due stime nette risultano negative. I joule riguardano la scheda intera durante l’esperimento. L’energia CPU e alla presa resta sconosciuta. La prova riguarda cinque funzioni matematiche sintetiche, con trasferimento fra due sole esperienze per coppia. La generalizzazione a modelli grandi resta da verificare.

## Riproduzione

Dalla radice con Python 3.12 e NumPy 2.5.5, senza CUDA né CPM01, eseguire i test negativi sui registri e la replica in una directory temporanea.

~~~shell
python SPEACE-WSNE-25/test_credito.py
python SPEACE-WSNE-25/replica.py
~~~

La replica controlla i [20 registri compressi](blocchi), ricalcola il confronto dai CSV, verifica i profili CPM01 e confronta i byte di sei CSV, statistiche e grafico. [feedback.csv](feedback.csv) contiene le decisioni differite di HIST e META. [rami.csv](rami.csv) registra quelle di CF e PERSIST. Le [previsioni di assenza](previsioni.csv) usano un solo metodo per seme per evitare duplicazioni.

Una nuova raccolta su Windows richiede inoltre PyTorch 2.9.1+cu128, una GPU CUDA con contatore cumulativo NVML e il modulo esterno CPM01 con l’impronta indicata in hardware.json. La telemetria può modificare anche le decisioni basate sul saldo. Per riprendere una raccolta interrotta eseguire esperimento25.py dalla directory temporanea stampata all’avvio, con il percorso di CPM01 come argomento. I blocchi completi rimangono invariati.

~~~powershell
$cpm = Join-Path $HOME "Desktop/GenAI Lab/CPM01"
python SPEACE-WSNE-25/replica.py --cpm $cpm
~~~

[Simulazione](esperimento25.py) · [Credito](credito.py) · [Analisi](analisi.py) · [Audit](verifica25.py) · [Verifica dai CSV](controlli.py) · [Consultazione](consultazione.py) · [Replica](replica.py)
