# L31 · OOD e open world

*Lezione 31 · Antonio Carta · 26 novembre 2026*

[Versione interattiva sul sito, con videolezione](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L31) · [Indice della dispensa](README.md)

**In una frase:** una rete addestrata su un insieme chiuso di classi **risponde sempre, spesso con grande sicurezza, anche quando l'input non c'entra niente**; per sapere quando non sa servono **probabilità calibrate**, un **punteggio che separi i dati noti da quelli fuori distribuzione**, regioni di decisione limitate per le classi ignote, e per i volti un **embedding con margine angolare** su cui decidere con una soglia.

### Prima di iniziare

Slide di Antonio Carta, 61 pagine; il footer «n / 60» parte dalla seconda pagina, quindi la pagina 12 del PDF porta il numero 11; qui si usa sempre la pagina del PDF. La data sul PDF è il 19 novembre, ma la lezione corrisponde al caricamento del 26. Ti servono:

  - softmax, logit, cross-entropy; la triplet loss con margine della [L21](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L21);
  - CLIP e la classificazione zero-shot della [L24](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L24); FGSM dalla [L14](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L14);
  - il domain shift della [L30](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L30), che qui diventa uno dei due casi da distinguere.

Il visionbook non ha un capitolo su questi temi; Prince copre la parte probabilistica (cap. 5 sulla verosimiglianza, cap. 9 su ensemble e approccio bayesiano). I metodi si studiano dagli articoli e dal tutorial di ICCV 2023 qui sotto.

### Guarda prima questi video

  - [Out-of-distribution detection (ICCV 2023 tutorial)](https://www.youtube.com/watch?v=hgLC9_9ZCJI) (Video). Sharon Yixuan Li, una delle autrici di ODIN, ReAct e KNN. Il quadro del problema e i metodi post-hoc: copre le sezioni 4–5 meglio di qualunque testo.
  - [Uncertainty estimation and next generation ensembles (ICCV 2023 tutorial)](https://youtu.be/Jb_CaJpVK2Q) (Video). Andrei Bursuc. Incertezza aleatoria ed epistemica, MC dropout, deep ensembles. Per le sezioni 1–3.
  - [The Many Faces of Reliability of Deep Learning for Real-World Deployment](https://abursuc.github.io/many-faces-reliability/) (Pagina del tutorial). La pagina con tutti gli interventi (anche calibrazione e domain adaptation) e le slide.

### 1\. Il mondo chiuso è una bugia

**Il problema.** Un'auto a guida autonoma ha un segmentatore addestrato su auto, pedoni, strada, cielo. In autostrada c'è un materasso caduto da un camion. La rete non ha una classe «materasso», e risponde comunque: «strada», magari al 98%. Lo stesso per uno scanner medico di un altro produttore, o per una persona mai vista davanti a un varco con riconoscimento facciale.

**L'idea.** L'ipotesi su cui si allenano quasi tutti i modelli, «i dati di test sono come quelli di training», si rompe in due modi diversi:

  - **covariate shift**: cambiano le immagini, non le classi (neve, notte, un altro sensore). La risposta giusta è fra le classi note: serve **robustezza** e una confidenza onesta. È il caso della [L30](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L30);
  - **semantic shift**: compare una **classe nuova**. Qualunque classe la rete scelga è sbagliata per costruzione: serve **rilevare** l'input e rifiutarlo.

Fra gli OOD (out-of-distribution) quelli **vicini**, semanticamente simili (una razza di cane mai vista), sono **molto più difficili** di quelli **lontani** (cifre al posto di animali, rumore).

Conviene anche distinguere due incertezze. L'**aleatoria** è nei dati: una foto mossa resta ambigua anche con un milione di esempi. L'**epistemica** è nel modello: non ha visto abbastanza esempi lì, e con più dati sparirebbe. Gli OOD sono l'epistemica estrema, zero dati. Il guaio è che la confidenza della softmax **mescola le due e le stima male entrambe**.

Le domande sono tre e indipendenti: l'argmax è giusto (accuratezza)? Quando dice 0,9 ha ragione il 90% delle volte (calibrazione)? L'input viene dalla distribuzione di training (OOD detection)?

> **Il punto**
> 
> Una rete chiusa risponde sempre. Bisogna distinguere spostamenti dell'aspetto (classi note) da classi nuove, e incertezza dei dati da ignoranza del modello: l'OOD detection riguarda l'ignoranza.

### 2\. Calibrazione: quando 0,9 non vuol dire 90%

**Il problema.** Un medico riceve dalla rete «tumore, 96%». Se la rete fosse calibrata, su cento casi così ne sbaglierebbe quattro. Se dice 96% e ha ragione il 75% delle volte (l'esempio della slide 9), quel numero è ingannevole.

**La definizione.** Un modello è **calibrato** se fra le previsioni date con confidenza p, una frazione p è giusta:

`ℙ(ŷ = y | p̂ = p) = p   per ogni p`

**Come si vede.** Si dividono le previsioni in gruppi per confidenza (0–0,1, 0,1–0,2, …) e in ogni gruppo si confronta l'accuratezza con la confidenza media: è il **diagramma di affidabilità**. Un modello calibrato sta sulla diagonale; barre sotto la diagonale vogliono dire **sovraconfidenza**. L'**ECE** riassume il diagramma in un numero: la media, pesata per numero di campioni, delle distanze dalla diagonale.

`ECE = ∑m (|Bm| / n) · |acc(Bm) − conf(Bm)|`

**Esempio.** Tre gruppi: 50 previsioni con confidenza 0,95 e accuratezza 0,80; 30 con 0,75 e 0,70; 20 con 0,55 e 0,60. ECE = 0,5 · 0,15 + 0,3 · 0,05 + 0,2 · 0,05 = 0,10.

L'ECE però **si può ingannare**: un modello che dà sempre come confidenza la sua accuratezza media ha ECE zero ed è inutile per distinguere i casi facili dai difficili. Per questo si riportano anche NLL e punteggio di Brier, che sono **regole proprie**: il loro valore atteso è minimo solo se si prevede la distribuzione vera, quindi non si possono imbrogliare. La NLL punisce moltissimo gli errori sicuri (−log 0,01 ≈ 4,6), il Brier è limitato fra 0 e 2. Attenzione alla frase della slide 12 «ECE assumes you trained with a proper scoring rule»: è imprecisa, vedi il riquadro nella scheda.

**Perché le reti sbagliano così.** Guo e colleghi (2017) hanno trovato che le reti moderne sono **sistematicamente sovraconfidenti**, tanto più quanto sono profonde, larghe, con BatchNorm e poco weight decay. Il meccanismo: un esempio già classificato bene ha ancora loss −log p \> 0, e per abbassarla basta moltiplicare tutti i logit per un numero più grande. L'argmax non cambia, la probabilità sale verso 1. Sul training è un guadagno; sul test è sicurezza non meritata.

**Il rimedio più semplice: temperature scaling.** Dopo l'addestramento si divide tutto per un solo numero T \> 0, scelto minimizzando la NLL su un validation set:

`p̂(y = k | x) = exp(zk/T) / ∑j exp(zj/T)`

Dividere tutti i logit per lo stesso numero positivo **non cambia la classe più probabile**: l'accuratezza resta identica, cambia solo la confidenza. Logit (2, 1, 0): con T = 1 la softmax è (0,67; 0,24; 0,09); con T = 2 diventa (0,51; 0,31; 0,19).

![Figura generata su un classificatore giocattolo a 10 classi con logit «gonfiati». A sinistra la confidenza media è 0,80 ma l'accuratezza 0,55: barre sotto la diagonale, ECE 25%. A destra, con T = 2,4 scelto sulla NLL di un validation, le barre seguono la diagonale (ECE 1,2%) e l'accuratezza è la stessa.](../sito-src/L31/disp2_calibrazione.png)

Il limite: T è calibrato sul validation, quindi **sotto spostamenti di distribuzione non garantisce niente**, e un solo numero non corregge errori che dipendono dall'input. Ovadia e colleghi (2019) hanno misurato che con immagini sempre più corrotte la calibrazione di tutti i metodi peggiora, e che gli ensemble reggono meglio.

> **Il punto**
> 
> Calibrato vuol dire che la confidenza p corrisponde a una frequenza di successo p. Le reti moderne sono sovraconfidenti perché gonfiano i logit; un solo T dopo l'addestramento le ricalibra senza cambiare l'accuratezza, ma solo sulla distribuzione del validation.

### 3\. Perché le reti sono sicure lontano dai dati, e gli ensemble

**Il problema.** La sovraconfidenza è peggio dove non dovrebbe esserci: sugli input più strani.

**L'idea.** Una rete con ReLU è **lineare a tratti**: divide lo spazio in regioni in cui si comporta come f(x) = Wx + b, e alcune di queste regioni sono infinite. Se ti muovi lungo una direzione u, f(x + αu) = f(x) + αWu: la differenza fra due logit cresce con α, e la softmax va verso 1. **Più ti allontani dai dati, più la rete è sicura** (Hein et al., 2019).

![Figura generata: un MLP con ReLU addestrato su tre nuvole di punti. Da vicino (sinistra) l'incertezza è solo nelle fasce fra le classi. Da lontano (destra) quasi tutto il piano è giallo, probabilità massima vicina a 1: tre punti a distanza 30–40 dai dati ricevono una classe con confidenza 0,999 o più.](../sito-src/L31/disp2_relu.png)

**La risposta di principio** sarebbe bayesiana: invece di un solo insieme di pesi, fare la media delle previsioni su tutti i pesi plausibili, p(y | x, 𝒟) = ∫ p(y | x, θ) p(θ | 𝒟) dθ. Lontano dai dati i modelli plausibili non sono d'accordo, e la media è incerta. È intrattabile, ma si approssima:

  - **MC dropout**: si lascia attivo il dropout al test e si fa la media di più passaggi. Economico, approssimazione grossolana.
  - **Deep ensembles**: si addestrano circa 5 reti con inizializzazioni diverse e si fa la media delle softmax. I membri finiscono in minimi diversi e sbagliano in modo diverso; il loro **disaccordo** segnala l'ignoranza. Se uno dice (0,9; 0,1) e l'altro (0,1; 0,9), la media (0,5; 0,5) è onestamente incerta. Costo: 5 volte training e inferenza.

Una strada che sembra ovvia e non funziona: imparare la densità p(x) dei dati e rifiutare gli input poco probabili. Un modello Glow addestrato su CIFAR-10 dà **verosimiglianza più alta alle cifre di SVHN** che alle immagini di CIFAR-10 stesso.

![Dalla slide 19 (Choi et al., 2018): verosimiglianza di un Glow addestrato su CIFAR-10 (più a destra = più probabile). SVHN (verde) sta a destra di CIFAR-10 (blu).](../sito-src/L31/disp2_slide_glow.png)

La verosimiglianza misura soprattutto statistiche di basso livello: un'immagine liscia e semplice, come una cifra su sfondo uniforme, è «facile da comprimere» e ottiene un punteggio alto, qualunque cosa rappresenti.

> **Il punto**
> 
> Le reti ReLU diventano più sicure allontanandosi dai dati perché i logit crescono linearmente. Gli ensemble danno incertezza utile tramite il disaccordo; i modelli di densità, per quanto eleganti, ingannano.

### 4\. Rilevare gli OOD: un punteggio e una soglia

**Il problema.** Vogliamo una regola che, prima di classificare, dica «questo input non è roba mia».

**L'idea.** Una funzione punteggio s(x), alta per gli ID (in-distribution) e bassa per gli OOD, e una soglia δ: se s(x) ≥ δ si classifica, altrimenti si rifiuta. δ si sceglie di solito per accettare il 95% degli ID.

**Come si valuta.** Due numeri. L'**AUROC** è l'area sotto la curva ROC: la probabilità che un ID scelto a caso abbia punteggio più alto di un OOD scelto a caso (0,5 = a caso, 1 = perfetto). L'**FPR@95TPR** è la frazione di OOD che passano quando la soglia accetta il 95% degli ID.

![Figura generata: con questi punteggi l'AUROC è 0,85, che sembra buono, ma alla soglia che accetta il 95% degli ID (linea tratteggiata, punto arancione) passa la metà degli OOD. Per un sistema di sicurezza conta questo secondo numero.](../sito-src/L31/disp2_roc.png)

**La baseline: MSP.** Hendrycks e Gimpel (2017) hanno osservato che basta la **probabilità massima della softmax**: anche in un modello mal calibrato, gli ID tendono ad averla più alta degli OOD. Conta l'ordine, non il valore. È gratuita e post-hoc (si applica a qualunque rete già addestrata). Il suo difetto: la softmax è **invariante se si somma una costante a tutti i logit**, quindi butta via la loro grandezza. Logit (10, 9, 0) e (2, 1, −8) danno la stessa softmax, ma il primo input «accende» la rete molto più del secondo. Il **max logit** conserva quell'informazione.

**ODIN** (Liang et al., 2018) migliora la MSP con due trucchi. Una temperatura enorme (T = 1000), non per calibrare ma perché così il punteggio misura quanto il logit massimo domina gli altri. E un piccolo ritocco dell'input nella direzione che *aumenta* la confidenza:

`x̃ = x − ε sign(−∇x log Sŷ(x; T))`

È un FGSM ([L14](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L14)) al contrario: invece di confondere la rete la rende più sicura. Gli ID rispondono di più del ritocco, gli OOD meno, quindi la distanza fra i due cresce. Su DenseNet con CIFAR-10 contro TinyImageNet, l'FPR@95TPR scende dal 34,7% al 4,3%. Ma c'è un trucco nascosto: **T ed ε sono scelti su dati OOD dello stesso tipo del test**, e nella realtà non si sa quale OOD arriverà. Molti risultati degli articoli sono gonfiati così.

> **Il punto**
> 
> OOD detection = punteggio più soglia al 95% degli ID, valutato con AUROC e FPR@95TPR. La MSP è una baseline forte; il max logit e ODIN recuperano informazione che la softmax butta, ma occhio agli iperparametri scelti vedendo l'OOD.

### 5\. Guardare dentro la rete: feature, attivazioni, outlier

**Il problema.** I logit sono un riassunto; le feature del penultimo strato hanno più informazione. Un input nuovo dovrebbe finire «lontano» dai dati noti in quello spazio.

**Mahalanobis.** Si modella ogni classe come una gaussiana sulle feature h(x), con media μ<sub>c</sub> e una covarianza Σ comune, e il punteggio è la distanza dalla classe più vicina:

`s(x) = maxc −(h(x) − μc)⊤ Σ−1 (h(x) − μc)`

Σ<sup>−1</sup> serve a misurare la distanza «nelle unità dei dati»: lungo le direzioni in cui le feature variano molto, una differenza grande è normale.

![Figura generata: il punto A (verde) sta lungo l'asse della nuvola, B (rosso) di traverso. In distanza euclidea A sembra il più lontano (15,5 contro 3,8); in distanza di Mahalanobis è B l'anomalo (11,8 contro 3,3), perché nessun dato va in quella direzione.](../sito-src/L31/disp2_mahalanobis.png)

**KNN.** Se le classi non sono gaussiane (le feature contrastive non lo sono quasi mai), si normalizzano le feature sull'ipersfera e si usa la distanza dal k-esimo vicino fra i dati di training: **nessuna ipotesi sulla forma**, al costo di tenere in memoria le feature e cercare i vicini.

**ReAct.** Molti OOD producono attivazioni anormalmente grandi in poche unità del penultimo strato. Basta **tagliarle** a un valore alto, per esempio il 90° percentile delle attivazioni sugli ID: sugli ID non cambia quasi niente, sugli OOD i logit si sgonfiano. Poi si usa l'energy score log ∑<sub>k</sub> exp f<sub>k</sub>(x), una versione morbida del max logit.

**Outlier Exposure.** Se si hanno immagini «a caso» (un grande dataset generico), le si usa in addestramento chiedendo alla rete di dare su di esse probabilità **uniformi**:

`ℒ = 𝔼in[−log p̂(y | x)] + λ 𝔼out[H(𝒰, p̂(· | x))]`

La rete impara a essere incerta sugli sconosciuti generici, e questo **si generalizza a OOD mai visti**; il rischio è adattarsi allo stile degli outlier usati. La tabella della slide 33 mette tutti i metodi a confronto per spazio (logit o feature), riaddestramento, dati extra e costo.

> **Il punto**
> 
> Nello spazio delle feature un OOD è lontano dai dati: Mahalanobis lo misura con gaussiane, KNN senza ipotesi; ReAct taglia le attivazioni anomale; Outlier Exposure insegna l'incertezza con esempi di sconosciuti.

### 6\. Il mondo aperto: limitare lo spazio

**Il problema.** Anche con un buon punteggio resta un fatto geometrico: un classificatore standard **assegna una classe a ogni punto dello spazio**, anche infinitamente lontano dai dati.

![Dalla slide 38 (Scheirer et al., 2013): una SVM con il solo piano A dà alla classe «cane» un semispazio intero, quasi tutto vuoto, dove cadono anche procione e gufo («?»). Il secondo piano Ω chiude la regione.](../sito-src/L31/disp2_slide_openspace.png)

**L'idea.** Si chiama **open space risk** la parte di spazio etichettata come una classe ma lontana da ogni dato. Il riconoscimento open set chiede di minimizzare sia l'errore sui dati sia questo rischio. Conviene dividere gli sconosciuti in due tipi:

  - **known unknowns**: esempi di «nessuna delle precedenti» visti in training (lo sfondo nella detection, gli outlier di Outlier Exposure);
  - **unknown unknowns**: mai visti. **Il caso pericoloso**, spesso classificato con alta confidenza come una classe nota.

**Con known unknowns: Objectosphere** (Dhamija et al., 2018). Gli sconosciuti tendono ad avere feature di norma più piccola. La loss lo rende una regola: per i noti ‖h(x)‖ ≥ ξ, per gli sconosciuti di training ‖h(x)‖ → 0 e probabilità uniformi. Al test una norma piccola segnala un ignoto. Limite: si impara a rifiutare solo ignoti che somigliano agli esempi di sfondo.

**Senza known unknowns: OpenMax** (Bendale e Boult, 2016). Per ogni classe si calcola il vettore medio delle attivazioni degli esempi giusti, e si modella con una distribuzione di **Weibull** la coda delle distanze più grandi da quel vettore. È la teoria dei valori estremi, quella che stima la probabilità di un terremoto più forte di tutti quelli visti finora. Al test, un input troppo lontano dal centro di ogni classe sposta probabilità verso una classe «sconosciuta».

E un risultato che ridimensiona tutto: Vaze e colleghi (2022) hanno trovato che le prestazioni open set sono **fortemente correlate con l'accuratezza chiusa**, e che un classificatore ben addestrato con il max logit eguaglia o batte i metodi dedicati. Prima di inventare un detector, si addestri bene il classificatore.

> **Il punto**
> 
> Un classificatore etichetta tutto lo spazio. Si limita lo spazio con le known unknowns (Objectosphere, norme piccole) o senza (OpenMax, code di Weibull); e un buon classificatore chiuso è già una buona baseline aperta.

### 7\. Il mondo aperto nei compiti di visione

**Detection.** Un detector addestrato tratta come sfondo tutto ciò che non è etichettato, quindi un oggetto nuovo scompare o diventa una classe sbagliata. L'**open-world object detection** chiede di localizzarlo come «unknown», di farlo etichettare a un umano e di impararlo senza dimenticare le classi vecchie.

![Dalla slide 44 (ORE, Joseph et al., 2021): dopo il primo compito, elefante, mela, banana e zebra non sono ancora classi note e vengono rilevati come «unknown»; una giraffa invece è scambiata per un cavallo.](../sito-src/L31/disp2_slide_ore.png)

**Segmentazione.** Sulle strade ci sono oggetti fuori da qualunque insieme di etichette (carichi persi, animali, detriti). Si chiede, oltre alla segmentazione, un **punteggio di anomalia per pixel**: le baseline sono MSP, max logit ed energy calcolati pixel per pixel, valutati con AUPR, FPR95 e il numero di oggetti anomali trovati.

**Scoperta di categorie.** Il passo dopo il rifiuto: raggruppare gli ignoti in classi nuove. Novel Class Discovery assume che i dati non etichettati contengano solo classi nuove; Generalized Category Discovery, più realistica, che ce ne siano di nuove e di note, e usa feature contrastive più un k-means semi-supervisionato.

**Open vocabulary.** I VLM come CLIP ([L24](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L24)) classificano per similarità con frasi, quindi l'elenco delle classi si cambia al test. Ma al momento dell'uso l'elenco è comunque finito: **un oggetto non in lista finisce nella frase più simile**, e la domanda «non è nessuna delle mie classi?» resta. I VLM danno però buone feature per l'OOD, per esempio usando come punteggio la massima similarità coseno con le frasi delle classi.

> **Il punto**
> 
> Le stesse idee valgono per detection (oggetti «unknown» da imparare dopo), segmentazione (punteggio di anomalia per pixel) e scoperta di classi; l'open vocabulary allarga l'elenco ma non lo apre davvero.

### 8\. Riconoscimento facciale: classificare senza classi

**Il problema.** Il telefono deve riconoscerti, ma non c'eri fra le migliaia di persone del dataset di addestramento. Ogni persona al test è una classe sconosciuta, e se ne aggiungono di continuo. È il problema open set per eccellenza. Tre compiti: **verifica** 1:1 (sono la stessa persona?), **identificazione chiusa** 1:N (quale degli N?), **identificazione aperta** (è uno degli N, e chi, oppure nessuno?).

**L'idea.** Non si classificano identità: si impara un **embedding** f(x) in cui foto della stessa persona sono vicine e di persone diverse lontane, e si decide con una soglia sulla similarità coseno. In addestramento si classificano comunque le identità note, ma al test **lo strato di classificazione si butta via**: per iscrivere una persona nuova basta salvare l'embedding di una sua foto, senza riaddestrare. La qualità dipende da quanto sono compatte le classi: servono **margini vuoti** fra le identità.

**Dalla softmax all'ipersfera.** Un logit è W<sub>j</sub><sup>⊤</sup>x = ‖W<sub>j</sub>‖ ‖x‖ cos θ<sub>j</sub>. Se si normalizzano pesi e feature, conta solo l'**angolo** θ<sub>j</sub> fra la feature e il «centro» W<sub>j</sub> della classe, e gli embedding vivono su un'ipersfera. Si moltiplica per una scala s (altrimenti i coseni, fra −1 e 1, non bastano a dare probabilità vicine a 1 con mille classi) e si ottiene la NormFace.

**Il margine.** Per rendere le classi compatte si rende più difficile la vita alla classe giusta, sostituendo il suo logit cos θ<sub>y</sub> con qualcosa di più piccolo. Tre modi: SphereFace cos(mθ), CosFace cos θ − m, e **ArcFace cos(θ + m)**, che somma il margine direttamente all'angolo:

`LArcFace = −(1/N) ∑i log [es cos(θyi + m) / (es cos(θyi + m) + ∑j≠yi es cos θj)]`

![Figura generata: il logit della classe giusta in funzione dell'angolo. Tutte e tre le varianti stanno sotto il coseno (nero), cioè penalizzano la classe giusta; a θ = 30° ArcFace e CosFace danno entrambe circa 0,52 invece di 0,87. Per vincere comunque, la rete deve avvicinare θ a zero.](../sito-src/L31/disp2_logit_margine.png)

Perché proprio sull'angolo: sull'ipersfera di raggio 1 l'angolo è la lunghezza dell'arco, cioè la **distanza geodetica**. Il margine di ArcFace è quindi **una fascia di larghezza costante** fra le classi, mentre quelle di SphereFace e CosFace cambiano larghezza a seconda di dove ci si trova (slide 56). È lo stesso margine della triplet loss della L21, ma dentro una normale cross-entropy, senza dover scegliere coppie o triplette.

![Dalla slide 56: le zone delle due classi (blu e rosa) e il margine (bianco) nel piano degli angoli. Solo in ArcFace (a destra) la fascia bianca ha la stessa larghezza ovunque.](../sito-src/L31/disp2_slide_geometria.png)

![Dalla slide 53: con la softmax normalizzata (sinistra) le classi si toccano al confine; con il margine angolare additivo (destra) resta una fascia vuota, quella che permette di mettere una soglia.](../sito-src/L31/disp2_slide_margine.png)

Due estensioni: con dataset presi dal web e pieni di errori di etichetta, **sub-center ArcFace** usa più centri per classe, così gli esempi sbagliati finiscono in un centro secondario; **MagFace** e **AdaFace** usano la norma della feature come misura della qualità del volto (sfocato, di profilo) e adattano il margine. Torna l'idea di Objectosphere: **norma piccola = la rete riconosce poco**, probabilmente un OOD.

E un limite che chiude il cerchio: una soglia unica sulla similarità dà **tassi di falso riconoscimento diversi per gruppi demografici diversi** (NIST, 2019). È di nuovo un problema di calibrazione: lo stesso punteggio non significa la stessa probabilità per tutti. Rimedi: dati bilanciati, calibrazione per gruppo, riportare gli errori per gruppo.

> **Il punto**
> 
> Nei volti non si classifica: si impara un embedding normalizzato e si decide con coseno e soglia. ArcFace somma un margine all'angolo della classe giusta, imponendo una separazione geodetica costante e classi compatte.

### Il riassunto in 10 righe

1.  Due spostamenti: covariate (stesse classi, aspetto diverso) e semantic (classi nuove, da rifiutare).
2.  Incertezza aleatoria (nei dati) ed epistemica (nel modello); gli OOD sono epistemica estrema.
3.  Calibrazione: confidenza p = frequenza di successo p. Si misura con diagramma di affidabilità, ECE, NLL, Brier.
4.  Le reti sono sovraconfidenti; il temperature scaling ricalibra senza cambiare l'accuratezza, ma non sotto shift.
5.  Le reti ReLU diventano più sicure lontano dai dati; gli ensemble stimano l'ignoranza dal disaccordo; la densità di Glow inganna.
6.  OOD detection = punteggio + soglia al 95% degli ID; AUROC e FPR@95TPR.
7.  MSP, max logit, ODIN sui logit; Mahalanobis, KNN, ReAct sulle feature; Outlier Exposure in training.
8.  Open space risk: limitare lo spazio con Objectosphere (known unknowns) o OpenMax (Weibull); un buon classificatore chiuso è già forte.
9.  In visione: detection open world, anomalie per pixel, scoperta di categorie; l'open vocabulary non chiude la domanda.
10. Volti: embedding sull'ipersfera, coseno e soglia; ArcFace cos(θ + m) dà un margine geodetico costante.

### Verifica di aver capito

**1. Un modello dice 0,9 sul 40% dei campioni e su quelli ha ragione il 70% delle volte. È calibrato? Cosa fa il temperature scaling?**

No, è sovraconfidente: dice 0,9 e ha ragione nel 70% dei casi. Il temperature scaling sceglie un T \> 1 che abbassa queste confidenze verso 0,7 minimizzando la NLL sul validation; l'argmax, quindi l'accuratezza, non cambia.

**2. Perché un ECE vicino a zero non basta a dire che un modello è buono?**

Perché un modello che dà a tutti la stessa confidenza, uguale alla sua accuratezza media, ha ECE zero ma non distingue i casi facili dai difficili. L'ECE non è una regola propria; NLL e Brier sì, e vanno riportati insieme.

**3. Logit (10, 9, 0) e (2, 1, −8): quale punteggio li distingue, MSP o max logit? Perché conta?**

Il max logit (10 contro 2). La MSP è identica perché i due vettori differiscono di una costante e la softmax non la vede. La grandezza dei logit dice quanto l'input attiva la rete: un input OOD tende ad attivarla meno.

**4. AUROC 0,92 e FPR@95TPR 34%: il detector è buono?**

Dipende dall'uso. In media separa bene (92% delle coppie ID-OOD ordinate correttamente), ma se si vuole accettare il 95% degli ID si lascia passare un OOD su tre. Per un'auto a guida autonoma è troppo.

**5. Che differenza c'è fra Objectosphere e OpenMax?**

Objectosphere usa known unknowns in training e impone norme delle feature grandi per i noti e piccole per gli sconosciuti. OpenMax non ha esempi di sconosciuti: modella con una Weibull la coda delle distanze dal centro di ogni classe e sposta probabilità verso «sconosciuto» per gli input troppo lontani.

**6. Con θ = 30° e m = 0,5 rad, quanto vale il logit bersaglio di ArcFace rispetto alla softmax normalizzata, e perché si butta lo strato di classificazione al test?**

cos 30° ≈ 0,87 contro cos(30° + 28,6°) ≈ 0,52 (per s). Il margine abbassa il logit della classe giusta, quindi la rete deve stringere gli angoli: classi compatte. Al test le persone sono diverse da quelle del training, quindi lo strato con un vettore per identità di training non serve: si confrontano gli embedding con il coseno e una soglia.

### Come proseguire

Guarda l'intervento di Sharon Li sull'OOD detection, poi leggi Prince § 5.5 e § 9.3 (ensemble, dropout, bayesiano) e il § 30.10 del [visionbook](https://visionbook.mit.edu/representation_learning.html) per il margine nelle loss contrastive. Per ArcFace, l'articolo (arXiv 1801.07698), sezione 2. Ora ripassa con le schede qui sotto, slide per slide; la guida allo studio in fondo ha le domande tipo orale.
