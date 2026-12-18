# SPEACE-WSNE-28 · Omeostasi prospettica, riserva energetica anticipatoria e pianificazione temporale delle risorse cognitive

**Con un tetto di 2.240 passi, accantonare risorse protegge la precisione finale.** Rispetto a CAP, PRED-HOME riduce la MSE degli ultimi cinque cicli del 52,22% e supera tutti e sei i criteri preregistrati. RESERVE ottiene una riduzione del 51,80% con una regola fissa. I dati non mostrano un vantaggio affidabile della previsione adattiva rispetto alla riserva fissa.

[Manuale PDF](Manuale-WSNE-28.pdf) · [Word con formule modificabili](Manuale-WSNE-28.docx) · [Procedura e formule](metodo.md) · [Protocollo pubblicato prima delle misure](https://github.com/rigeneproject/tetha-speace/commit/d96edf72f10d547abd92292b76745498998028fe) · [Risultati completi](risultati.json)

## Come cambia la precisione nel tempo

Dieci semi nuovi, due ambienti per seme e cinque metodi in ordine randomizzato formano 20 blocchi, 100 sequenze e 3.700 cicli. La rete modulare FG apprende cinque funzioni sintetiche. Tre cambiano secondo uno schema strutturato (STR) o casuale (IID). Due vengono sospese a intervalli, senza ripasso durante l’assenza. Ogni metodo incontra gli stessi 154 episodi completi di assenza. La prova riguarda questa rete e questo calendario. Il trasferimento a Theta-200M resta da verificare.

STEP usa una regola preventiva. VOI simula un’alternativa se il valore stimato dell’informazione supera il costo. CAP aggiunge il tetto a VOI. RESERVE protegge 56 passi e 4 J per ciclo futuro. PRED-HOME aggiorna la riserva e il costo del ramo con medie mobili. Le due riserve proteggono anche otto passi per ogni visita successiva del ciclo corrente. I joule regolano le simulazioni facoltative.

| Metodo | MSE 5–32 | MSE 33–37 | MSE 5–37 | MSE prima del rientro | Passi totali | Visite limitate | Senza passi |
|---|---:|---:|---:|---:|---:|---:|---:|
| STEP | 0,004829 | 0,004140 | 0,004724 | 0,009966 | 2164,0 | 0,0 | 0,0 |
| VOI | 0,004974 | 0,004165 | 0,004851 | 0,010657 | 2312,8 | 0,0 | 0,0 |
| CAP | 0,005020 | 0,009675 | 0,005725 | 0,010613 | 2223,2 | 9,2 | 8,5 |
| RESERVE | 0,005796 | 0,004664 | 0,005625 | 0,010985 | 2171,2 | 25,6 | 0,0 |
| PRED-HOME | 0,005648 | 0,004623 | 0,005493 | 0,010759 | 2174,8 | 27,1 | 0,0 |

Medie per sequenza dai [costi](costi.csv), dai [cicli](cicli.csv) e dalle [assenze](assenze.csv). La MSE misura l’errore quadratico medio. Le visite limitate ammettono meno di 24 passi. Una visita senza passi ha massimo locale nullo, distinto da un arresto volontario.

CAP lascia visite senza passi in 12 sequenze su 20. La MSE finale media è 0,013668 in queste 12 e 0,003686 nelle altre otto. È una suddivisione a posteriori. Entrambe le riserve evitano visite a disponibilità nulla, ma limitano più spesso il lavoro. Nei cicli 5–32 PRED-HOME aumenta la MSE del 12,52% rispetto a CAP. STEP ottiene la precisione migliore e arriva a 2.424 passi in una sequenza. VOI arriva a 2.600.

![Precisione prima del rientro, costo delle alternative ed errore finale](costi.svg)

## Test appaiato sull’errore finale

Per ogni seme si mediano STR e IID. Δ è la media del primo metodo meno il secondo. Le percentuali usano il rapporto fra medie. Il test esatto bilaterale considera 1.024 combinazioni dei segni. Gli intervalli descrittivi ricampionano 10.000 volte i dieci semi appaiati. PH indica PRED-HOME. Solo la prima riga è confermativa. Gli altri confronti sono esplorativi, senza correzione per molteplicità.

| Confronto | Δ MSE finale | Variazione | Intervallo bootstrap 95% | Semi favorevoli | p |
|---|---:|---:|---:|---:|---:|
| PH / CAP | −0,005053 | −52,22% | −0,008822 … −0,002076 | 8/10 | 0,0117 |
| RESERVE / CAP | −0,005012 | −51,80% | −0,008736 … −0,002052 | 9/10 | 0,0059 |
| PH / RESERVE | −0,000041 | −0,88% | −0,000226 … 0,000131 | 5/10 | 0,7090 |
| PH / STEP | +0,000483 | +11,66% | +0,000133 … +0,000878 | 1/10 | 0,0254 |
| PH / VOI | +0,000457 | +10,98% | +0,000112 … +0,000870 | 2/10 | 0,0273 |

La riduzione richiesta era almeno il 20% con p ≤ 0,05. Il massimo di ciascuno dei tre metodi vincolati è 2.240. Rispetto a CAP, PH registra Δ MSE globale −0,000232 (limite +0,0002), Δ prima del rientro +0,000145 (limite +0,0005) e Δ energia lorda −2,86% (limite +5%). Questi margini operativi riguardano le medie. Per la conservazione l’intervallo da −0,001052 a +0,001087 comprende peggioramenti oltre il margine.

## Come agiscono i vincoli

Nel [registro delle decisioni](rami.csv) si controlla prima il valore informativo. Per le scelte che superano questa soglia si distinguono i due vincoli, contando una sola volta le esclusioni simultanee. STEP opera senza biforcazioni.

| Metodo | Valore insufficiente | Solo passi | Solo energia | Entrambi | Aperti | Saltati |
|---|---:|---:|---:|---:|---:|---:|
| VOI | 182 | 0 | 0 | 0 | 68 | 182 |
| CAP | 176 | 3 | 0 | 0 | 68 | 179 |
| RESERVE | 41 | 101 | 13 | 13 | 79 | 168 |
| PRED-HOME | 63 | 75 | 14 | 26 | 66 | 178 |

La previsione mobile di PH sui cicli 2–37 ha errore assoluto medio di 24,39 passi contro 22,70 usando sempre 60. Per il consumo l’errore scende a 1,504 J contro 1,576 J usando sempre 4 J. Il [bilancio](bilancio.csv) confronta le previsioni con le osservazioni sulle stesse traiettorie. La domanda è stimata dal lavoro svolto e dai limiti raggiunti. Il disegno non separa l’effetto dell’accantonamento fra cicli da quello fra visite, né quello del filtro energetico da quello del prezzo adattivo.

## Energia e consultazione CPM01

| Metodo | Passi attivi | Passi alternativi | Secondi | J lordi | J netti stimati | Entro quota | Qualità |
|---|---:|---:|---:|---:|---:|---:|---:|
| STEP | 2164,0 | 0,0 | 6,386 | 137,01 | 33,71 | 18/20 | 100% |
| VOI | 2235,6 | 77,2 | 6,537 | 138,94 | 36,38 | 18/20 | 100% |
| CAP | 2149,2 | 74,0 | 6,228 | 135,29 | 36,11 | 19/20 | 98,33% |
| RESERVE | 2086,0 | 85,2 | 6,280 | 132,28 | 33,44 | 17/20 | 100% |
| PRED-HOME | 2096,8 | 78,0 | 6,316 | 131,43 | 31,03 | 17/20 | 100% |

Entro quota conta i saldi finali non negativi delle quote dinamiche. Il riferimento prospettico di 159,246638 J è distinto da queste quote. La qualità CPM01 misura la frazione di ritorni delle regole variabili con MSE dopo la visita entro 0,05. [CPM01](cpm28.json) indica **RESERVE** (0,79781), seguito da PRED-HOME (0,79722). Il punteggio include tempo e consumo. La qualità satura in quattro configurazioni.

NVML ha registrato 13.499,013 J lordi sull’intera RTX 3060 Laptop in 100 sequenze. Il fondo misurato prima e dopo ciascun blocco varia tra 12,80 e 23,89 W. In 187 cicli il contatore rimane invariato. Si mantengono due stime nette negative, segnale di incertezza della sottrazione del fondo. La misura esclude CPU, riscaldamento, esame separato, serializzazione e analisi. Sono inclusi i controlli, le copie e le valutazioni di ciclo.

**Il risparmio energetico rimane incerto.** PH registra in media 3,86 J lordi in meno di CAP (p = 0,4023, intervallo da −12,08 a +3,76 J) e 5,08 J netti stimati in meno. Sotto tetto userei RESERVE come riferimento per la sua semplicità. Per verificare l’utilità delle previsioni servirebbe variare separatamente la riserva dei passi e quella energetica.

## Replica

Dalla radice del progetto con Python 3.12 e NumPy 2.5.5 eseguire senza ottimizzazione.

~~~shell
python SPEACE-WSNE-28/test_piano.py
python SPEACE-WSNE-28/replica.py
~~~

Gli 11 test includono alterazioni deliberate dei registri. La replica ricostruisce sei CSV, grafico e statistiche dai [20 blocchi](blocchi), confronta i file byte per byte e verifica le proposte CPM01. Il [manuale](metodo.md) descrive anche la nuova raccolta GPU con CPM01 esterno. Le nuove misurazioni possono influenzare le scelte.

[Ambiente](hardware.json) · [Esperimento](esperimento28.py) · [Pianificazione](piano.py) · [Analisi](analisi.py) · [Audit delle scelte](verifica28.py) · [Audit del bilancio](bilancio.py) · [Controllo dai CSV](controlli.py) · [Replica](replica.py)
