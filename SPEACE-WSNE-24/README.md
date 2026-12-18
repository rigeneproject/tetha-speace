# SPEACE-WSNE-24 · Metaplasticità temporale, valutazione differita e apprendimento autonomo delle strategie di consolidamento

**META non supera il criterio primario.** Imparando dagli esiti a distanza di 3–6 cicli, META ottiene una MSE prima del rientro superiore del 2,50% a STEP. Vince in 5 semi su 10. HIST registra il minimo errore medio e STEP il minor numero di passi e il minor consumo lordo. La differenza fra HIST e STEP sull’errore è appena 0,000023. Per questo carico manterrei STEP come riferimento.

[Protocollo pubblicato prima delle prove](https://github.com/rigeneproject/tetha-speace/commit/793731fe8b52a334ce0e5b22b175f015eda06dae) · [Metodo](metodo.md) · [Revisione esterna](revisione.md) · [Statistiche](risultati.json) · [Decisioni](feedback.csv) · [Assenze](assenze.csv) · [Costi](costi.csv) · [Cicli](cicli.csv)

![MSE prima del rientro, passi e consumo GPU per metodo. Il grafico inferiore mostra il rapporto fra durata ed energia delle 100 sequenze.](costi.svg)

## Quanto si conserva dopo tre cicli di assenza?

Sulla rete FG da 4.735 pesi, ogni strategia affronta gli stessi 160 episodi completi di assenza di due funzioni matematiche. Sono 10 semi × 2 flussi × 5 strategie × 37 cicli, per un totale di 3.700 cicli. La MSE prima del rientro è rilevata alla fine dell’ultimo ciclo assente. I risultati sono medie per sequenza, poi per seme. Una MSE minore è preferibile.

| Strategia | MSE all’uscita | Prima del rientro | Dopo la visita | Globale | Al cambio | Esame bilanciato |
|---|---:|---:|---:|---:|---:|---:|
| SEL · arresto selettivo | 0,010678 | 0,010278 | 0,009647 | 0,004966 | 0,059440 | 0,028230 |
| STEP · riserva preventiva | 0,010481 | 0,010008 | 0,009404 | 0,004896 | 0,056829 | 0,028829 |
| DELAY · ultimo esito | 0,010383 | 0,010053 | 0,009464 | 0,004902 | 0,058849 | 0,029248 |
| HIST · medie per azione e funzione | 0,010407 | **0,009985** | 0,009384 | 0,004884 | 0,058186 | 0,027901 |
| META · politica contestuale LinUCB | 0,010660 | 0,010258 | 0,009636 | 0,004991 | 0,057159 | 0,029179 |

L’errore medio scende leggermente durante l’assenza in ogni gruppo. Per STEP la variazione è −0,000473 e per META −0,000402. Parte della differenza al rientro è già presente all’uscita. Il test offre quindi poco margine per evidenziare una riduzione dell’oblio medio.

### Confronto primario di META con STEP

| Criterio fissato | Osservazione | Esito |
|---|---:|---|
| Ridurre la MSE prima del rientro di almeno il 5% | +2,50% | Mancato |
| Test bilaterale appaiato con p ≤ 0,05 | 216/1024 = 0,21094 | Mancato |
| Aumento dei passi entro il 5% | +1,61% | Rispettato |
| Aumento della MSE globale entro 0,002 | +0,000095 | Rispettato |

La differenza META meno STEP è +0,000250 con intervallo bootstrap descrittivo al 95% da −0,000012 a +0,000610. Nei flussi strutturati la MSE è 0,010222 contro 0,010002 e nei casuali 0,010295 contro 0,010015. Il confronto esplorativo STEP rispetto a SEL mostra −2,63% con p = 0,148. Il vantaggio esplorativo del 9,92% nella [fase 23](../SPEACE-WSNE-23/README.md) si ridimensiona sui nuovi semi.

## Che cosa ha imparato il controllore?

Una scelta può lasciare l’arresto a SEL o riservare 24 passi. La prima visita utile dopo almeno tre cicli produce un esito basato su 16 nuovi esempi. Fra due visite possono intervenire altri aggiornamenti. L’esito combina i loro effetti e la variabilità del campione. Non identifica l’effetto causale della riserva.

| Politica | Decisioni | Riserve | Esiti osservati | Ancora aperte | Ritardo di 3 / 4 / 5 / 6 cicli |
|---|---:|---:|---:|---:|---|
| DELAY | 244 | 137 | 214 | 30 | 92 / 32 / 39 / 51 |
| HIST | 248 | 135 | 216 | 32 | 90 / 36 / 38 / 52 |
| META | 244 | 124 | 212 | 32 | 96 / 34 / 37 / 45 |

META ha aggiornato le regressioni 10,6 volte in media per sequenza prima di ripartire da zero. Sulle 244 scelte registrate, dimezzare o raddoppiare l’esplorazione cambia rispettivamente 16 e 42 azioni. Azzerare o raddoppiare il peso del costo ne cambia una in ciascun caso. Il saldo continua a influire anche tramite l’ammissibilità. Sulle 796 valutazioni di STEP, abbassare o alzare la soglia di 0,05 cambia 62 e 37 candidature. Spostare dieci punti di peso fra fragilità e rischio ne cambia 16 e 20. Si riutilizzano le stesse storie senza stimare gli esiti alternativi.

Le [369 previsioni distinte](previsioni.csv) sulle assenze hanno punteggio di Brier 0,1159 contro 0,1445 del tasso di base. La soglia 0,25 intercetta 35 assenze su 62 con 86 allarmi. La previsione delle assenze e la scelta dell’azione migliore sono due problemi distinti.

## Costo sulla RTX 3060 Laptop da 6 GiB

| Strategia | Passi Adam | Secondi | W medi | J lordi | J netti stimati | Entro budget |
|---|---:|---:|---:|---:|---:|---:|
| SEL | 2269,6 | 6,365 | 21,35 | 136,19 | 35,46 | 18/20 |
| STEP | **2232,4** | **6,161** | 21,54 | **132,72** | 37,57 | 19/20 |
| DELAY | 2282,4 | 6,563 | 21,67 | 141,64 | 40,33 | 17/20 |
| HIST | 2301,6 | 6,377 | 21,50 | 137,11 | 38,94 | 18/20 |
| META | 2268,4 | 6,419 | 21,40 | 137,26 | 37,21 | 18/20 |

NVML registra 13.698,53 J lordi nelle 100 sequenze, inclusi controllore, apprendimento e test di ciclo. Sono esclusi riscaldamento, esame separato, scrittura dei log e tempi tra le sequenze. [CPM01](cpm24.json) assegna il punteggio maggiore a STEP sui profili medi. Tutte le strategie raggiungono il 100% di successi entro MSE 0,05 dopo l’aggiornamento delle regole variabili. Questo indicatore di qualità saturo lascia che siano tempo ed energia a determinare la graduatoria.

**Il risultato energetico dipende dalla correzione di fondo.** META richiede 4,53 J lordi in più di STEP (+3,42%), mentre la stima netta è inferiore di 0,36 J. Entrambi gli intervalli appaiati includono zero. Il [fondo](fondo.jsonl) varia fra 12,31 e 24,64 W e tre stime nette sono negative, segno dell’incertezza della sottrazione. La correlazione fra tempo e joule lordi è 0,680. In 195 cicli il contatore resta invariato. Usare le sequenze intere per il confronto.

La raccolta si è svolta in [due sessioni](metodo.md#interruzione-della-raccolta-e-controllo-per-sessione) dopo un’interruzione. Il blocco incompleto è stato ripetuto integralmente. META supera l’errore medio di STEP in entrambe le sessioni. La differenza energetica netta cambia segno fra sessioni.

Nel [confronto CPU](cpu.json) a un thread, ripetere i passi GPU del solo blocco STR 2701 richiede 18,36 s complessivi contro 28,16 s sulla GPU. Le decisioni interne di ammissibilità divergono in 22 visite, dove si impone il percorso GPU. Le proposte iniziali sono lette dal registro. Il risultato riguarda questo piccolo carico. Mancano misure di energia CPU e alla presa. Non si può estrapolare a Theta-200M.

## Replica

Dalla radice del repository con Python 3.12 e NumPy 2.5.5, senza GPU o CPM01, eseguire i controlli seguenti.

~~~shell
python SPEACE-WSNE-24/verifica_allegato.py
python SPEACE-WSNE-24/test_feedback.py
python SPEACE-WSNE-24/replica.py
~~~

La replica ricostruisce statistiche, cinque CSV e grafico dal [registro completo](sequenze.jsonl.gz) in una cartella temporanea e confronta i byte. Controlla inoltre i profili e i passi del confronto CPU. Per una nuova raccolta su Windows con PyTorch 2.9.1+cu128 e GPU dotata di contatore cumulativo NVML, usare la directory di CPM01 contenente il file cpm.py con [impronta verificata](hardware.json).

~~~powershell
$cpm = Join-Path $HOME "Desktop/GenAI Lab/CPM01"
python SPEACE-WSNE-24/replica.py --cpm $cpm
~~~

In mancanza di CPM01, l’opzione `--local` avvia una nuova raccolta GPU con la sola formula a nodo singolo senza coda. La formula riproduce i punteggi dei cinque profili salvati. Una nuova misura fisica può cambiare anche le scelte dipendenti dal saldo.

[Esperimento](esperimento24.py) · [Politiche](politica.py) · [Analisi](analisi.py) · [Audit](verifica24.py) · [Riscontro dai CSV](controlli.py) · [Replica](replica.py)
