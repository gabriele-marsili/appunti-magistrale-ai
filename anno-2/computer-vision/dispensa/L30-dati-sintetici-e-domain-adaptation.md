# L30 · Dati sintetici e domain adaptation

*Lezione 30 · Donald Shenaj · 25 novembre 2026*

[Versione interattiva sul sito, con videolezione](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L30) · [Indice della dispensa](README.md)

**In una frase:** un renderer o un generatore danno immagini con **etichette esatte e gratis**, ma quelle immagini non sono identiche a quelle vere; questo **domain gap** si riduce rendendo i dati più vari, avvicinando i due domini o insegnando al modello sui dati veri non etichettati con **pseudo-etichette**, ed è così che sono addestrati i grandi modelli geometrici di oggi.

### Prima di iniziare

Slide di Donald Shenaj (25 novembre), 61 pagine; «n / 61» in basso è la pagina del PDF, e l'ultima è solo la panoramica delle miniature. Alcune pagine contengono testo nascosto di una versione precedente: si vede solo copiando, ed è stato ignorato tranne due numeri verificati. Ti servono:

  - dalla [L11](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L11): la proiezione λũ = K\[R | t\]X̃; dalla [L13](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L13): la disparità d = fB/Z;
  - dalla [L3](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L3): ampiezza e fase della trasformata di Fourier;
  - dalla [L21](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L21)–[L22](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L22): apprendimento contrastivo, insegnante e studente con la media mobile (DINO);
  - dalla [L27](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L27): i modelli di diffusione testo-immagine, e il min-max delle GAN.

Questa volta il libro aiuta davvero: il visionbook ha un capitolo sullo spostamento di distribuzione ([cap. 35](https://visionbook.mit.edu/bias_and_shift.html)), uno sulla data augmentation e la domain randomization ([cap. 36](https://visionbook.mit.edu/data_augmentation.html)) e i paragrafi su domain adaptation, dati generati e insegnanti nel [cap. 37](https://visionbook.mit.edu/transfer_learning.html). I metodi specifici (FDA, DANN, DAFormer, Depth Anything) sono solo negli articoli.

### Guarda prima queste pagine e video

  - [Playing for Data: Ground Truth from Computer Games](https://download.visinf.tu-darmstadt.de/data/from_games/) (Pagina del dataset). Richter et al. Le immagini di GTA5 con le loro etichette, e il video dell'articolo: in due minuti capisci perché un videogioco è una miniera di dati. Per la sezione 1.
  - [Depth Anything V2](https://depth-anything-v2.github.io/) (Pagina del progetto). Yang et al. Confronti visivi fra profondità addestrata su reale e su sintetico, e la pipeline insegnante-studente con i numeri (595 mila sintetiche, 62 milioni reali). Per la sezione 9.
  - [Setting the stage: reliability in the real world (ICCV 2023 tutorial)](https://www.youtube.com/watch?v=nbzSt_Hp0ZQ) (Video). Patrick Pérez. Il primo intervento del tutorial di ICCV 2023 sull'affidabilità delle reti nel mondo reale, dove i dati di uso non somigliano a quelli di addestramento. Facoltativo, utile anche per la L31.

### 1\. Il problema delle etichette e l'idea del sintetico

**Il problema.** Per addestrare una rete che segmenta una scena stradale servono immagini con un'etichetta per ogni pixel. Annotarne una al livello di Cityscapes richiede circa un'ora e mezza. Per la profondità o il flusso ottico è peggio: **nessun umano sa scrivere la distanza esatta di ogni pixel**, e i sensori danno misure rumorose e piene di buchi.

**L'idea.** Un programma che disegna una scena *sa* cosa sta disegnando. Se generiamo le immagini al computer, le etichette sono un sottoprodotto:

`zi ∼ p(z),   (xi, yi) = 𝒢(zi),   𝒟syn = {(xi, yi)}`

z sono i **parametri di generazione** (quali oggetti, dove, che luce, che camera), 𝒢 è il generatore (un renderer, una formula, un modello di diffusione), y l'etichetta che 𝒢 produce insieme all'immagine. La loss e l'addestramento non cambiano: cambiano solo i dati.

Il primo esempio famoso è un videogioco. Richter e colleghi (2016) hanno estratto immagini da GTA V. Il codice del gioco non è pubblico, quindi hanno intercettato i comandi grafici fra gioco e scheda video: ogni pixel è disegnato da una combinazione di mesh, texture e shader, riconoscibile con un hash. Un umano etichetta la combinazione una volta («questa è un'auto») e l'etichetta vale in tutti i fotogrammi in cui ricompare. Risultato: **quasi 25 mila fotogrammi etichettati densamente**, il dataset GTA5.

![Dalla slide 6: fotogrammi di GTA V e le loro etichette per pixel (strada viola, auto blu, vegetazione verde, cielo azzurro).](../sito-src/L30/disp2_slide_gta5.png)

Il libro dà una ragione in più (§ 37.7): i dati generati non sono solo una copia economica. Sono *di più*, perché se ne campionano quanti se ne vuole, e *controllabili*, perché si può chiedere al generatore proprio le situazioni rare che mancano.

> **Il punto**
> 
> Un generatore conosce la scena che produce, quindi dà etichette esatte, dense e gratuite. È decisivo per i compiti densi e geometrici, che a mano non si possono annotare.

### 2\. Il prezzo: il domain gap

**Il problema.** Addestri un segmentatore su GTA5 e lo provi su foto vere di Cityscapes: **funziona molto peggio**. Le auto sono sempre auto, ma luce, texture, colori, composizione delle scene sono diversi.

![Dalla slide 9 (CyCADA): sorgente, sorgente adattata, bersaglio. In alto da GTA5 a Cityscapes, in basso da cifre fotografate (SVHN) a cifre scritte a mano (MNIST). L'adattata conserva il contenuto e prende l'aspetto del bersaglio.](../sito-src/L30/disp2_slide_gap.png)

**L'idea.** Una rete impara bene dove ha visto dati, e nessuno le garantisce niente altrove. Il visionbook lo mostra con una regressione (§ 35.2): se il training viene da una zona e il test da un'altra, l'errore può essere grande quanto si vuole.

![Figura generata, nello spirito del § 35.2: la retta stimata sui punti blu va benissimo dove ci sono i dati di training e sbaglia di molto sui triangoli rossi del test, presi da un'altra zona.](../sito-src/L30/disp2_shift.png)

**La matematica.** Si chiama **sorgente** S il dominio con etichette e **bersaglio** T quello dove vogliamo funzionare. Ci interessa il rischio sul bersaglio R<sub>T</sub>(θ) = 𝔼<sub>p<sub>T</sub></sub> ℒ(f<sub>θ</sub>(x), y), ma abbiamo etichette solo per la sorgente. L'ipotesi tipica è il **covariate shift**:

`pS(x) ≠ pT(x),   pS(y | x) = pT(y | x)`

A parole: le immagini cambiano, la regola che le etichetta no. Un'auto di GTA e una di Monaco sono entrambe auto. Il problema non è imparare cos'è un'auto, ma riconoscerla con un aspetto diverso.

> **Il punto**
> 
> Il sintetico ha un costo: il domain gap. Sotto covariate shift cambia la distribuzione delle immagini, non la regola che le etichetta, e una rete addestrata solo sulla sorgente non sa cosa fare dove non ha visto dati.

### 3\. Preaddestrare senza immagini vere: frattali e contorni

**Il problema.** A volte non si possono raccogliere immagini: privacy, licenze, dati che restano negli ospedali o sui telefoni. Si può preaddestrare una rete senza nessuna foto?

**L'idea.** Si inventano categorie con delle formule e si allena la rete a distinguerle. Le categorie non c'entrano niente con il compito finale: servono a far imparare bordi, texture, forme, le stesse cose che una rete impara nei primi strati su ImageNet.

**Frattali.** Un sistema di funzioni iterate (IFS) è un insieme di mappe affini T<sub>k</sub>(x) = A<sub>k</sub>x + b<sub>k</sub>. Si parte da un punto, si sceglie a caso una mappa, la si applica, e si ripete. Se le mappe sono **contrattive** (avvicinano i punti) il punto finisce su una forma precisa, l'**attrattore**, e i punti visitati la disegnano.

![Figura generata con il «gioco del caos»: a sinistra tre mappe che dimezzano le distanze (triangolo di Sierpinski), a destra quattro mappe (felce di Barnsley). Bastano 6 numeri per mappa per una forma intera.](../sito-src/L30/disp2_ifs.png)

FractalDB definisce ogni categoria come un insieme di coefficienti dell'IFS e ogni istanza come una piccola perturbazione. Le prime versioni erano silhouette bianche su nero; le successive le hanno rese più simili a foto, con più frattali per immagine, colori e sfondi.

![Dalla slide 13 (Anderson e Farrell, 2022): da sinistra binario, a patch, colorato, colorato con sfondo. Più il rendering si avvicina alle statistiche delle immagini vere, meglio trasferisce.](../sito-src/L30/disp2_slide_frattali.png)

**Contorni.** Kataoka e colleghi (2022) si sono chiesti se serve davvero la ricorsione frattale. Hanno provato semplici contorni chiusi descritti da una funzione radiale, r(φ) = r<sub>0</sub> + a cos(kφ): la distanza dal centro oscilla k volte in un giro. La condizione r<sub>0</sub> \> |a| tiene il raggio positivo.

![Figura generata: r(φ) = 1 + a cos(kφ) con k = 3, 5, 8, 20. k conta le onde, a ne regola la profondità.](../sito-src/L30/disp2_contorni.png)

Il risultato (slide 16): rifinendo un Vision Transformer su ImageNet-1k, partire da ExFractalDB-21k dà l'82,7%, da contorni radiali l'82,4%, da ImageNet-21k vero l'81,8%. Attenzione a cosa significa: **il fine-tuning usa comunque ImageNet-1k vero**; quello che si sostituisce è solo il punto di partenza. Ma **partire da formule è buono quanto partire da 14 milioni di foto**.

Un'applicazione naturale è il **federated learning**: K client tengono i loro dati e mandano al server solo i pesi, che il server media pesando per il numero di esempi (FedAvg: con 100 e 300 esempi e pesi locali 2 e 6, la media è 0,25 · 2 + 0,75 · 6 = 5). Se i dati dei client sono molto diversi fra loro, i modelli locali divergono. Il server, che non può vedere i dati, preaddestra sui frattali con una loss contrastiva (due istanze dello stesso frattale sono una coppia positiva) e dà a tutti la stessa inizializzazione: Chen e colleghi (2023) riportano miglioramenti con client eterogenei.

> **Il punto**
> 
> Categorie definite da formule (frattali, contorni) danno un preaddestramento supervisionato senza nessuna immagine vera, utile quando i dati non si possono raccogliere. Trasferisce bene perché insegna bordi, texture e forme.

### 4\. Il renderer come fabbrica di etichette

**Il problema.** Per la geometria (profondità, stereo, flusso) servono etichette che nessun annotatore può dare. Serve un generatore che conosca la geometria.

**L'idea.** Il rendering è la formazione dell'immagine fatta al contrario e al computer: data la scena 3D 𝒮, la camera C = (K, R, t), le luci L e i materiali μ, calcola l'immagine I = ℛ(𝒮, C, L, μ). Il modello fisico è l'**equazione del rendering**:

`Lo(x, ωo) = Le(x, ωo) + ∫Ω+ fr(x, ωi, ωo) Li(x, ωi) (n⊤ωi) dωi`

A parole: la luce che esce da un punto x verso di noi è quella che il punto emette, più la somma, su tutte le direzioni da cui arriva luce, della luce in arrivo, moltiplicata per la **BRDF** f<sub>r</sub> (quanto il materiale rimanda verso di noi) e per il coseno fra normale e direzione d'arrivo. Per una superficie **lambertiana** (§ 5.2 del libro) la BRDF è costante e resta solo il coseno: è il modello di ombreggiatura più semplice. La luce in arrivo è a sua volta luce uscente da altri punti, ed è per questo che l'equazione descrive ombre e riflessi.

Il punto per noi è un altro: il renderer, per disegnare, deve sapere quale oggetto colpisce ogni raggio e a che distanza. Quindi produce **gratis e allineati pixel per pixel** profondità, maschere semantiche e di istanza, e da due fotogrammi il flusso ottico.

![Figura generata con un mini renderer di 40 righe (raggi, intersezioni, ombreggiatura lambertiana): da una sola scena escono l'immagine, la profondità esatta di ogni pixel e la segmentazione. Nessuna annotazione.](../sito-src/L30/disp2_render.png)

Su questa idea sono costruiti molti dataset (parte 3 delle slide): SYNTHIA e CARLA per la guida, con meteo e luce variabili a piacere; FlyingThings3D e Kubric per stereo e flusso; SynLiDAR per le nuvole di punti, dove un raggio r(s) = o + sd si ferma alla prima superficie e il punto eredita la classe dell'oggetto; SELMA con più camere e LiDAR sincronizzati dalla stessa scena. Un conto che mostra perché servono: con f = 700 px e baseline 0,12 m, un punto a 4 m ha disparità 21 px e uno a 20 m solo 4,2 px. Per imparare a stimarla al pixel servono milioni di esempi esatti.

> **Il punto**
> 
> Il renderer deve calcolare per ogni pixel quale oggetto si vede e a che distanza, quindi profondità, maschere, flusso e LiDAR etichettati sono un sottoprodotto esatto del rendering.

### 5\. Coprire invece di imitare: domain randomization e immagini generate

**Il problema.** Rendere le immagini sintetiche identiche a quelle vere è difficilissimo. C'è un'altra strada?

**L'idea.** Invece di imitare il reale, lo si circonda. Si campionano i parametri della scena (texture assurde, luci, camere, sfondi, oggetti di disturbo) da una distribuzione larghissima, e si addestra su tutto:

`z ∼ prand(z),   minθ 𝔼z∼prand ℒ(fθ(ℛ(z)), y(z))`

Se la variabilità è abbastanza, il mondo reale per la rete è **solo un'altra variazione**, e non c'è più niente da adattare. Il libro (§ 36.2) la presenta come la data augmentation dei simulatori: invece di trasformare immagini esistenti, si randomizza il simulatore, e l'effetto è lo stesso, allargare la distribuzione di training finché quella di test ci cade dentro.

![Dalla slide 23 (Tobin et al., 2017): in training tavoli con colori e texture innaturali, sempre diversi; a destra la foto del test. Nessuna immagine di training è realistica, ma il test cade dentro la loro varietà.](../sito-src/L30/disp2_slide_randomization.png)

**Immagini dai modelli di diffusione.** Un'altra fonte: chiedere a Stable Diffusion «a photo of a lorikeet» mille volte. Si filtra con CLIP, tenendo le immagini con similarità coseno sopra una soglia. Ma attenzione: **un'alta similarità CLIP non garantisce un'etichetta giusta**.

![Dalla slide 24 (Sariyildiz et al., 2023): prima riga foto vere; seconda riga prompt col solo nome della classe. «Papillon» è un cane, ma il generatore disegna farfalle (papillon in francese); «pirate ship» tende al cartone animato. Le righe successive aggiungono iperonimo, definizione, sfondo.](../sito-src/L30/disp2_slide_papillon.png)

In medicina le immagini generate servono a riempire classi e gruppi di pazienti sottorappresentati, con una loss R<sub>real</sub> + λR<sub>gen</sub>; il rischio è introdurre caratteristiche clinicamente false o ripetere i bias dei dati di partenza.

> **Il punto**
> 
> Domain randomization: rendere la sorgente così varia che il bersaglio ci cade dentro. Immagini generate: molte e controllabili, ma l'etichetta va verificata, perché il prompt può essere frainteso.

### 6\. Adattare l'aspetto: Fourier Domain Adaptation

**Il problema.** Abbiamo un modello sorgente con etichette e immagini del bersaglio senza etichette (è l'**UDA**, unsupervised domain adaptation, il caso più comune fra quelli della tabella della slide 37). Come le usiamo?

**L'idea.** Se il gap è soprattutto di «stile» (colore, luce), si può trasportare lo stile del bersaglio sulle immagini della sorgente e allenare su quelle, con le etichette originali. Yang e Soatto (2020) lo fanno con la trasformata di Fourier, senza addestrare nessuna rete. Dalla [L3](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L3) sai che la **fase** porta la struttura (dove sono i bordi) e l'**ampiezza alle basse frequenze** porta l'aspetto globale (luminosità, tinta).

`A′ = M ⊙ A(xT) + (1 − M) ⊙ A(xS),   xS→T = ℱ−1(A′ eiΦ(xS))`

A e Φ sono ampiezza e fase della trasformata ℱ; M è una maschera che vale 1 in un quadratino centrale (le basse frequenze, dopo aver centrato lo spettro); ⊙ è il prodotto elemento per elemento. Si prende l'ampiezza bassa del bersaglio, il resto della sorgente, la fase della sorgente, e si antitrasforma.

![FDA calcolata sulle immagini della slide 9. Con β = 0,01 (quadratino minuscolo) la scena di GTA prende i toni grigio-verdi di Cityscapes senza perdere niente; con β = 0,05 compaiono macchie, perché si copiano frequenze che non sono più solo «stile».](../sito-src/L30/disp2_fda.png)

In numpy sono poche righe: `np.fft.fft2`, `fftshift`, sostituire `np.abs` in un quadrato centrale, ricomporre con la fase, `ifft2`. La separazione struttura/aspetto è **empirica, non esatta**: β troppo grande rovina l'immagine.

> **Il punto**
> 
> FDA scambia l'ampiezza alle basse frequenze fra sorgente e bersaglio e tiene la fase della sorgente: la scena resta, l'aspetto diventa quello del bersaglio, e le etichette della sorgente valgono ancora.

### 7\. Adattare le feature: il gioco avversario

**Il problema.** Lo stile non è tutto. Vorremmo che la rete «vedesse» sorgente e bersaglio allo stesso modo, internamente.

**L'idea.** Si aggiunge un **discriminatore** D che guarda le feature e cerca di indovinare da che dominio vengono. L'estrattore di feature g viene addestrato a **ingannarlo**. Se alla fine D non ci riesce più, le feature dei due domini hanno la stessa distribuzione, e la testa h addestrata sulla sorgente funziona anche sul bersaglio.

`V(g, D) = 𝔼S log D(g(x)) + 𝔼T log(1 − D(g(x))),   ming,h maxD RS(h ∘ g) + λV(g, D)`

D(g(x)) è la probabilità che x venga dalla sorgente; V è alto quando D indovina. D lo massimizza, g lo minimizza; h impara il compito sulla sorgente; λ pesa le due cose. È lo stesso gioco delle GAN ([L27](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L27)), con le feature del bersaglio al posto delle immagini false.

![Dalla slide 39 (Ganin et al., 2016): estrattore verde, predittore di etichette blu, classificatore di dominio rosa. Il gradient reversal layer moltiplica per −λ il gradiente che torna dal rosa al verde.](../sito-src/L30/disp2_slide_dann.png)

Il trucco pratico è il **gradient reversal layer**: in avanti non fa niente, all'indietro cambia segno al gradiente. Così una sola discesa del gradiente fa scendere D sulla sua loss e salire g sulla stessa. AdaptSegNet (slide 40) applica la stessa idea alle **mappe di segmentazione in uscita**: lì i due domini si somigliano di più (strada in basso, cielo in alto) anche quando le feature interne sono molto diverse.

> **Il punto**
> 
> Allineamento avversario: un discriminatore cerca di distinguere i domini, l'estrattore impara a renderli indistinguibili. Si realizza con un gradient reversal layer, sulle feature o sulle uscite.

### 8\. Imparare dal bersaglio: pseudo-etichette e mean teacher

**Il problema.** Le immagini del bersaglio sono lì, ma senza etichette. Non si potrebbe farsele da soli?

**L'idea.** Il **self-training**: un insegnante (il modello stesso, o una sua copia) etichetta il bersaglio, si tengono solo le previsioni di cui è **sicuro**, e lo studente impara su sorgente e pseudo-etichette.

`ŷj = arg maxc pθ̄(c | xjT),  mj = 1[maxc pθ̄(c | xjT) > τ],  ℒ = (1/NS)∑ℒS + (λ/NT)∑ mj ℒT(fθ(xjT), ŷj)`

θ̄ è l'insegnante, θ lo studente; m<sub>j</sub> vale 1 solo se la confidenza supera la soglia τ. Perché la soglia funziona: le previsioni sicure sono più spesso giuste.

![Figura generata: confidenza dell'insegnante per 4000 pixel, giusti in verde e sbagliati in rosso. In tutto le previsioni giuste sono il 74%; sopra τ = 0,9 si tiene il 26% dei pixel, e di quelli il 96% è giusto.](../sito-src/L30/disp2_pseudo.png)

Il rischio è il **confirmation bias**: se l'insegnante sbaglia con sicurezza, lo studente impara l'errore e lo rinforza. Tre rimedi: la soglia; il bilanciamento per classe (strada e cielo sono sempre sicuri, i pedoni quasi mai, e senza correzione le classi rare spariscono: è il class-balanced self-training, e in DAFormer il campionamento delle classi rare); un insegnante stabile. Il **mean teacher** usa come insegnante la media mobile esponenziale dello studente:

`θ̄ ← α θ̄ + (1 − α) θ,   α vicino a 1 (per esempio 0,999)`

A ogni passo l'insegnante si sposta solo di un millesimo verso lo studente: segue i miglioramenti ma ignora le oscillazioni. È lo stesso trucco di DINO ([L22](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L22)), e il libro lo inquadra nel § 37.4 «imparare da un insegnante».

**Senza sorgente, o al volo.** Se i dati della sorgente non si possono più usare, SHOT congela il classificatore e adatta l'estrattore perché le previsioni sul bersaglio siano sicure e varie. Se si deve adattare durante l'uso, TENT minimizza l'**entropia** delle previsioni aggiornando solo i parametri delle normalizzazioni.

![Entropia con due classi: 0,69 per (0,5; 0,5), 0,33 per (0,9; 0,1), zero per una previsione certa. TENT spinge le previsioni verso gli estremi.](../sito-src/L30/disp2_entropia.png)

Minimizzare l'entropia aiuta solo se le previsioni sono già quasi giuste: altrimenti le rende **sbagliate con sicurezza**. Per questo TENT tocca pochissimi parametri.

> **Il punto**
> 
> Self-training: l'insegnante etichetta il bersaglio, si tengono le previsioni sicure, lo studente impara. Il mean teacher stabilizza l'insegnante con la media mobile; soglia e bilanciamento per classe limitano il rinforzo degli errori.

### 9\. Come sono addestrati i foundation model geometrici

**Il problema.** Un modello che stimi la profondità di qualunque foto. Il reale etichettato ha profondità grossolane e piene di buchi; il sintetico ha profondità perfette ma poca varietà e un domain gap.

**L'idea.** **Depth Anything V2** (Yang et al., 2024) usa le due cose in sequenza, con le pseudo-etichette in mezzo.

![Dalla slide 51: il sintetico è preciso ma con spostamento di distribuzione e poca varietà (a sinistra, in rosso i difetti); l'insegnante etichetta immagini reali (al centro); le reali pseudo-etichettate sono varie, precise e della distribuzione giusta (a destra) e addestrano lo studente.](../sito-src/L30/disp2_slide_dav2.png)

1.  Un insegnante grande impara la profondità su **595 mila immagini sintetiche**, con contorni e dettagli fini esatti.
2.  L'insegnante stima la profondità di **62 milioni di immagini reali** non etichettate.
3.  Uno studente impara su queste pseudo-etichette.

Il sintetico porta la precisione, il reale la varietà, e nessun pixel è annotato a mano. Il backbone è DINOv2, il decoder è DPT ([L17](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L17)). Una sottigliezza: le etichette sintetiche sono metriche, ma il modello generale prevede una profondità **relativa**, perché da una sola foto la scala assoluta è ambigua (un modellino vicino e una casa lontana possono dare la stessa immagine, cap. 43 del libro).

Per usare una mappa di profondità in 3D si **retroproietta**: dal pixel (u, v) con profondità D si ottiene X = (u − c<sub>x</sub>)D/f<sub>x</sub>, Y = (v − c<sub>y</sub>)D/f<sub>y</sub>, Z = D. Con f = 500, centro (320, 240), pixel (420, 240) e D = 2 m: X = 0,4 m, Y = 0, Z = 2 m. Con più viste si porta tutto nel sistema mondo con X<sub>w</sub> = R<sup>⊤</sup>(X<sub>c</sub> − t).

La stessa ricetta torna negli altri modelli della slide 59: **FoundationStereo** impara lo stereo da un milione di coppie sintetiche (filtrando automaticamente quelle ambigue, come texture ripetute e riflessi) e parte dalle feature di Depth Anything; **VGGT** prevede in un passaggio camere, profondità e mappe di punti da molte immagini, addestrato su scene reali e sintetiche annotate in 3D; **SAM** usa immagini vere ma lascia al modello produrre le maschere, in un ciclo modello → annotazione → dati → modello, fino a 1,1 miliardi di maschere su 11 milioni di immagini.

> **Il punto**
> 
> Sintetico per la precisione, reale per la varietà, pseudo-etichette per collegarli: un insegnante addestrato sul sintetico etichetta milioni di immagini vere, e lo studente impara da quelle.

### Il riassunto in 10 righe

1.  Un generatore conosce la scena, quindi dà etichette esatte, dense e gratuite: decisivo per i compiti geometrici.
2.  GTA5: etichette ricavate intercettando la grafica di un videogioco, quasi 25 mila fotogrammi.
3.  Il prezzo è il domain gap; sotto covariate shift cambia p(x) ma non p(y | x).
4.  Frattali (IFS) e contorni radiali danno un preaddestramento senza immagini vere, buono quanto ImageNet-21k come punto di partenza.
5.  Il renderer (equazione del rendering, BRDF) produce insieme immagine, profondità, maschere, flusso, LiDAR.
6.  Domain randomization: variare tutto finché il reale cade dentro la distribuzione di training.
7.  Immagini generate: tante e controllabili, ma CLIP non garantisce l'etichetta (papillon).
8.  FDA scambia l'ampiezza bassa di Fourier; l'allineamento avversario rende indistinguibili le feature con un gradient reversal.
9.  Self-training con soglia e mean teacher (EMA); SHOT e TENT quando la sorgente non c'è.
10. Depth Anything V2: insegnante su 595 mila sintetiche, pseudo-etichette su 62 milioni di reali, studente.

### Verifica di aver capito

**1. Perché per la profondità e il flusso i dati sintetici sono quasi obbligatori, mentre per la classificazione no?**

Profondità e flusso servono per ogni pixel e con precisione al pixel: nessuno li sa annotare a mano, e i sensori sono rumorosi e incompleti. Il renderer li calcola esatti. Per la classificazione basta un'etichetta per immagine, che un umano dà in un secondo, quindi i dati reali sono abbondanti.

**2. Cosa vuol dire covariate shift? Fai un esempio in cui l'ipotesi è falsa.**

p<sub>S</sub>(x) ≠ p<sub>T</sub>(x) ma p(y | x) uguale: cambia l'aspetto, non la regola. È falsa se la stessa immagine va etichettata diversamente nei due domini, per esempio un dataset che chiama «auto» anche i furgoni e uno che li separa, oppure «papillon» che in un dominio è un cane e nell'altro una farfalla.

**3. Rifinendo un ViT su ImageNet-1k, partire dai contorni radiali dà 82,4% e da ImageNet-21k 81,8%. Vuol dire che le immagini vere non servono?**

No. Il fine-tuning usa comunque 1,28 milioni di immagini vere etichettate di ImageNet-1k; la tabella confronta solo il punto di partenza. Dice che come preaddestramento le formule possono valere quanto 14 milioni di foto.

**4. In FDA, perché si tiene la fase della sorgente e cosa succede se β è troppo grande?**

La fase porta la struttura della scena, cioè dove sono bordi e oggetti, quindi le etichette della sorgente restano valide. L'ampiezza bassa porta l'aspetto globale. Con β grande si copiano anche frequenze medie del bersaglio, che non sono più solo stile: compaiono macchie e artefatti (figura della sezione 6).

**5. Un pixel ha previsione (0,7; 0,2; 0,1) e un altro (0,95; 0,03; 0,02). Con τ = 0,9, quali entrano nel self-training? Qual è il rischio?**

Solo il secondo, con pseudo-etichetta classe 1. Il rischio è che una previsione sicura ma sbagliata venga imparata e rinforzata (confirmation bias); per questo si usano la soglia, il bilanciamento per classe e un insegnante lento (media mobile).

**6. Perché Depth Anything V2 non si addestra direttamente su tutto il sintetico e basta?**

Il sintetico è preciso ma poco vario e ha un domain gap: lo studente andrebbe bene su scene simili a Hypersim e peggio sulle foto vere. Pseudo-etichettando 62 milioni di foto reali con un insegnante addestrato sul sintetico si ottengono etichette quasi altrettanto precise su immagini della distribuzione giusta.

### Come proseguire

Leggi il [cap. 35](https://visionbook.mit.edu/bias_and_shift.html) (§ 35.1–35.4), il § 36.2 del [cap. 36](https://visionbook.mit.edu/data_augmentation.html) e i § 37.4, 37.6, 37.7 del [cap. 37](https://visionbook.mit.edu/transfer_learning.html); poi la pagina di Depth Anything V2. La sezione Studia dal libro elenca anche i ripassi di geometria. Ora ripassa con le schede qui sotto, slide per slide; la guida allo studio in fondo ha le domande tipo orale.
