# SPEACE-WSNE-29 · Metapianificazione causale, apprendimento del valore temporale delle risorse e regolazione autonoma della riserva cognitiva

**META non supera il test principale.** Rispetto a RESERVE, l’errore quadratico medio (MSE) globale si riduce dello 0,26% contro il 5% richiesto. Il test esatto dà p = 0,8516. STEPS ottiene la MSE globale media più bassa. ENERGY è primo nella valutazione consultiva di CPM01. Le differenze di precisione fra i quattro metodi con riserva restano piccole.

[Manuale PDF](Manuale-WSNE-29.pdf) · [Word con equazioni modificabili](Manuale-WSNE-29.docx) · [Procedura e formule](metodo.md) · [Protocollo pubblicato prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/e686040041abd747b721c87622716e95357c588a) · [Statistiche e confronti](risultati.json)

## Disegno sperimentale

Dieci semi nuovi (3201–3210), due flussi per seme e cinque metodi, in ordine randomizzato fra blocchi ed entro ciascun blocco. Le 100 sequenze comprendono 3.700 cicli e 160 episodi completi di assenza per metodo. La rete modulare FG apprende cinque funzioni matematiche sintetiche. Tre cambiano in modo strutturato (STR) o casuale (IID), due si sospendono senza ripasso. Nessun test orienta le scelte. La prova non misura la trasferibilità a Theta-200M.

Tutti i metodi usano il filtro del valore dell’informazione (VOI), lo stesso prezzo del ramo e un massimo di 2.240 passi Adam per sequenza, inclusi i percorsi scartati. CAP applica solo il tetto. RESERVE accantona 56 passi e 4 J per ciclo futuro. STEPS adatta solo i passi e ENERGY solo i joule. META modifica congiuntamente le due riserve. I quattro metodi con riserva proteggono anche otto passi per ogni altra visita corrente. La riserva in joule limita le simulazioni facoltative.

## Precisione e conservazione

| Metodo | MSE 5–32 | MSE globale 5–37 | MSE finale 33–37 | MSE prima del rientro | Passi medi | Sequenze con visite senza passi |
|---|---:|---:|---:|---:|---:|---:|
| CAP | 0,004141 | 0,005626 | 0,013942 | 0,007764 | 2224,0 | 13/20 |
| RESERVE | 0,004937 | 0,004822 | 0,004173 | 0,008778 | 2105,6 | 0/20 |
| STEPS | 0,004902 | 0,004764 | 0,003990 | 0,008830 | 2136,4 | 0/20 |
| ENERGY | 0,004908 | 0,004779 | 0,004054 | 0,008787 | 2127,6 | 0/20 |
| META | 0,004949 | 0,004809 | 0,004027 | 0,009044 | 2162,4 | 0/20 |

Le medie provengono dai [cicli](cicli.csv), dalle [assenze](assenze.csv) e dai [costi](costi.csv). Una visita senza passi ha massimo locale nullo. CAP è più preciso fino al ciclo 32 e prima del rientro, ma la sua MSE media sale a 0,019441 al ciclo 37. Le riserve evitano le visite a disponibilità nulla. Il confronto con CAP include sia la protezione entro ciclo sia quella fra cicli.

![Precisione globale, lavoro sulle alternative e disponibilità di passi](costi.svg)

### Test preregistrato

Per ciascun seme si mediano STR e IID. Il test bilaterale usa tutte le 1.024 combinazioni di segni delle dieci differenze. I margini si applicano alle medie. Gli intervalli descrittivi ricampionano 10.000 volte i semi mantenendo le coppie. I valori sono calcolati prima dell’arrotondamento.

| Criterio META rispetto a RESERVE | Soglia | Osservato | Esito |
|---|---:|---:|---|
| Riduzione MSE globale | ≥ 5% | 0,26% | Mancato |
| Test esatto sulla MSE globale | p ≤ 0,05 | 872/1024 | Mancato |
| Incremento MSE finale | ≤ 0,0002 | −0,000146 | Rispettato |
| Incremento MSE prima del rientro | ≤ 0,0005 | +0,000267 | Rispettato |
| Incremento joule lordi | ≤ 5% | −21,88% | Rispettato |
| Tetto per tutti i metodi | ≤ 2.240 passi | Nessuno sforamento | Rispettato |

META migliora in cinque semi su dieci. La differenza globale è −0,0000124 con intervallo al 95% da −0,000132 a +0,000108. Prima del rientro peggiora in otto semi su dieci. L’intervallo da +0,000045 a +0,000556 supera all’estremo superiore il margine operativo. L’esito sulle medie non garantisce equivalenza.

### Confronti secondari sulla MSE globale

| Primo metodo rispetto al secondo | Variazione | Semi favorevoli | p descrittivo |
|---|---:|---:|---:|
| META / CAP | −14,52% | 6/10 | 0,1738 |
| META / STEPS | +0,95% | 4/10 | 0,4512 |
| META / ENERGY | +0,63% | 4/10 | 0,6895 |
| CAP / RESERVE | +16,68% | 3/10 | 0,1738 |
| STEPS / RESERVE | −1,20% | 7/10 | 0,2969 |
| ENERGY / RESERVE | −0,88% | 5/10 | 0,2344 |

Confronti esplorativi senza correzione per molteplicità. Ai cicli 2–37 STEPS prevede la domanda con errore assoluto medio di 24,06 passi contro 22,93 usando sempre 60. ENERGY stima il consumo con errore di 1,466 J contro 1,560 J usando sempre 4. Le previsioni sono confrontate sulle rispettive storie. La domanda osservata dipende dai limiti già applicati.

## Effetto temporale della scelta

META compie 12 scelte per sequenza. In ogni finestra di tre cicli può abbassare i tassi a 48 passi e 3,5 J per due cicli, poi ripristina i tassi fissi. Una regressione regolarizzata usa tempo trascorso e margine di passi per stimare il vantaggio della riduzione. Il modello si aggiorna solo a finestra conclusa. Nel ciclo 37 si applica la regola fissa.

Nei [240 interventi](interventi.csv) META ha liberato risorse 135 volte. Con probabilità di rilascio del 25%, 50% e 75% le frequenze osservate sono rispettivamente 23/80, 6/20 e 106/140. Il filtro VOI ha aperto 65 rami in META, 63 in RESERVE, 64 in STEPS, 70 in ENERGY e 68 in CAP. Le [scelte locali](rami.csv) sono separate dagli interventi sulla riserva.

![Effetti ponderati delle assegnazioni di META](effetti.svg)

| Posizione nella finestra | Effetto stimato sull’utilità | Intervallo bootstrap 95% |
|---|---:|---:|
| Primo ciclo | +0,03285 | −0,01089 … +0,07322 |
| Secondo ciclo | +0,01351 | −0,00743 … +0,03696 |
| Terzo ciclo, tassi ripristinati | +0,00782 | −0,01295 … +0,02644 |
| Media della finestra | +0,01806 | −0,00058 … +0,03842 |

L’utilità combina errore di addestramento, passi e consumo. La ponderazione per probabilità inversa stima l’effetto dell’assegnazione randomizzata sulle storie incontrate. Tutti gli intervalli includono zero. Il profilo decrescente rimane incerto. L’esperimento non separa il valore marginale di un passo da quello di un joule. Per isolare quanto aggiunge l’apprendimento rispetto alla sola esplorazione occorre un controllo che estragga le stesse azioni a probabilità fissa.

## Energia GPU e CPM01

| Metodo | Secondi | J lordi medi | J lordi mediani | J netti stimati | J blocchi 01–10 | J blocchi 11–20 | Punteggio CPM01 |
|---|---:|---:|---:|---:|---:|---:|---:|
| CAP | 6,394 | 132,55 | 138,12 | 27,53 | 144,01 | 121,09 | 0,77546 |
| RESERVE | 6,554 | 173,74 | 136,80 | 60,77 | 169,59 | 177,89 | 0,78346 |
| STEPS | 6,261 | 151,53 | 142,70 | 45,32 | 161,29 | 141,78 | 0,79414 |
| ENERGY | 6,357 | 136,80 | 142,23 | 30,31 | 155,68 | 117,92 | 0,79523 |
| META | 6,496 | 135,72 | 134,22 | 24,90 | 148,86 | 122,58 | 0,79253 |

**Ripresa della raccolta.** I blocchi 01–10 sono stati salvati il 18 dicembre 2026. Dopo l’interruzione il 19 dicembre è stato ripetuto il riscaldamento e la raccolta è ripartita dal blocco 11 con lo stesso [ambiente registrato](hardware.json). Ogni blocco contiene tutti e cinque i metodi. Le due metà includono calendari differenti, quindi le variazioni fra sessioni non isolano un effetto della data.

NVML misura 14.606,836 J lordi sull’intera RTX 3060 Laptop da 6 GiB. La potenza di fondo varia da 12,98 a 39,12 W. In 197 cicli il contatore non avanza. La sottrazione del fondo produce cinque stime nette negative, mantenute nei dati. La misura include controllore, addestramento, copie e test di ciclo. Esclude CPU, riscaldamento, esame separato, scrittura dei log e classifica finale.

**Il risparmio di META è incerto.** La differenza lorda media rispetto a RESERVE è −38,02 J (p = 0,3535, intervallo da −98,65 a +4,98 J). Solo quattro semi su dieci favoriscono META. Le mediane differiscono di 2,57 J. RESERVE registra tre picchi da 379,71 a 452,40 J e STEPS due da 317,94 a 348,83 J. Il contatore di scheda non permette di stabilirne la causa.

Le analisi successive al protocollo mantengono tutte le osservazioni nel test principale. Omettendo a turno ciascun seme, la variazione lorda di META rispetto a RESERVE va da −24,42% a −7,15% e quella della MSE globale da −1,01% a +0,50%. Le sezioni `leave_one_seed_out` e `block_halves` contengono i risultati dettagliati.

[CPM01](cpm29.json) assegna il miglior punteggio a ENERGY considerando qualità, tempo ed energia. La quota di ritorni delle regole variabili con MSE dopo la visita entro 0,05 è 97,5% in CAP e 100% negli altri quattro metodi. Il punteggio consultivo e il test principale rispondono a domande diverse.

## Riproduzione

Dalla radice del progetto con Python 3.12 e NumPy 2.5.5 eseguire senza ottimizzazione.

~~~shell
python SPEACE-WSNE-29/test_piano.py
python SPEACE-WSNE-29/replica.py
~~~

I 14 test includono alterazioni deliberate di probabilità, utilità, riserve e tempi. La replica ricostruisce sette CSV, due grafici e le statistiche dai [20 blocchi](blocchi), confronta i file byte per byte e verifica i profili CPM01. Il [manuale](metodo.md) spiega come avviare una nuova campagna con CPM01 esterno. Le decisioni dipendono anche dalle nuove letture fisiche.

[Esperimento](esperimento29.py) · [Regolatore](piano.py) · [Bilancio](bilancio.csv) · [Analisi](analisi.py) · [Verifica delle scelte](verifica29.py) · [Verifica delle riserve](bilancio.py) · [Controllo dai CSV](controlli.py) · [Replica](replica.py)
