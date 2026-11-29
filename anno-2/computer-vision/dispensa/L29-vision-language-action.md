# L29 · Vision-Language-Action

*Lezione 29 · Donald Shenaj · 24 novembre 2026*

[Versione interattiva sul sito, con videolezione](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L29) · [Indice della dispensa](README.md)

**In una frase:** un robot che esegue un'istruzione deve **campionare una sequenza di comandi condizionata da ciò che vede e da ciò che gli si chiede**, poi riosservare e ripianificare; i modelli VLA lo fanno partendo da un VLM preaddestrato e aggiungendo una testa che produce azioni, come **token discreti** (RT-2, OpenVLA) o come **blocchi continui generati con diffusione o flow matching** (Diffusion Policy, π<sub>0</sub>).

### Prima di iniziare

Slide di Donald Shenaj (24 novembre), 58 pagine; il numero «n / 58» in basso è la pagina del PDF. È la terza lezione di fila sui modelli generativi, e riusa quasi tutto. Ti servono:

  - dalla [L27](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L27): il processo in avanti x<sub>k</sub> = √ᾱ<sub>k</sub>x<sub>0</sub> + √(1 − ᾱ<sub>k</sub>)ε, la loss di previsione del rumore, DDIM, e l'idea del flow matching (andare dal rumore ai dati seguendo una velocità);
  - dalla [L24](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L24): cos'è un VLM (encoder d'immagine, token proiettati in un modello linguistico); dalla [L25](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L25): LoRA;
  - dal corso di machine learning: massima verosimiglianza, cross-entropy, MSE.

Nessuno dei libri parla di robot. Il visionbook dà la cornice ([cap. 32](https://visionbook.mit.edu/generative_models.html) sui generativi, [cap. 37](https://visionbook.mit.edu/transfer_learning.html) sul transfer learning), Prince la matematica (cap. 5 sulla verosimiglianza, cap. 18 sulla diffusione, cap. 19 sulle decisioni sequenziali). I modelli specifici si studiano dagli articoli; i numeri qui sotto sono quelli delle slide, controllati sulle pagine dei progetti dove possibile.

### Guarda prima queste pagine

  - [Diffusion Policy: Visuomotor Policy Learning via Action Diffusion](https://diffusion-policy.cs.columbia.edu/) (Pagina del progetto). Chi et al. I video del Push-T e dei compiti reali mostrano meglio di qualunque testo cosa vuol dire «gestire azioni multimodali» e «impegnarsi in un solo modo per tutta la prova». Per le sezioni 4–6.
  - [OpenVLA: An Open-Source Vision-Language-Action Model](https://openvla.github.io/) (Pagina del progetto). Kim et al. Schema dell'architettura, dati (970 mila traiettorie) e fine-tuning con LoRA. Per le sezioni 7–8.
  - [π0: Our First Generalist Policy](https://www.pi.website/blog/pi0) (Articolo divulgativo). Physical Intelligence. Il post che presenta π 0 , con i video del robot che piega il bucato e sparecchia. Per la sezione 9.

### 1\. Dal generare immagini al generare movimenti

**Il problema.** Dici a un braccio robotico «prendi la tazza rossa e mettila accanto alla ciotola». Il robot vede la scena con una camera e deve produrre, decine di volte al secondo, comandi per i motori. Nessuno gli ha scritto un programma per quella tazza in quella posizione: deve imparare dagli esempi.

![Dalla slide 12: un compito semplice è già una sequenza di fasi (avvicinarsi, chiudere la pinza, sollevare, posare), e ogni fase sono molti comandi.](../sito-src/L29/disp2_slide12_robot.png)

**L'idea.** Le ultime lezioni ti hanno insegnato a generare immagini condizionate: x ∼ p<sub>θ</sub>(x | c). La lezione fa una sostituzione: al posto dell'immagine x mette una **sequenza di azioni**, al posto della condizione c mette ciò che il robot vede e l'istruzione.

`At = (at, …, at+H−1) ∼ pθ(At | ot, ℓ)`

Simbolo per simbolo: t è il passo temporale del robot; o<sub>t</sub> è l'osservazione (immagini delle camere e **propriocezione**, cioè le misure interne: angoli e velocità dei giunti); ℓ è l'istruzione in linguaggio; a<sub>t</sub> è un'azione, un vettore di d<sub>a</sub> numeri (per esempio 7); H è quante azioni si generano insieme, il **chunk**. I dati di addestramento sono **dimostrazioni**: un esperto (di solito un umano che guida il robot a distanza, la teleoperazione) esegue il compito e si registrano osservazioni e comandi.

**Un esempio con i numeri.** Un comando tipico è a<sub>t</sub> = (Δx, Δy, Δz, Δr<sub>x</sub>, Δr<sub>y</sub>, Δr<sub>z</sub>, g): tre numeri per spostare la pinza, tre per ruotarla, uno per aprirla o chiuderla. Con H = 16 il modello genera 16 × 7 = 112 numeri. Un'immagine 512 × 512 a colori ne ha circa 786 mila: il problema è minuscolo in dimensione, ma **ogni errore ha conseguenze fisiche** e la qualità si misura solo eseguendo.

La lezione mostra anche una strada scartata, **UniPi** (slide 8): generare un video del compito e ricavare da ogni coppia di fotogrammi il comando con un modello di «dinamica inversa». Elegante, ma un video richiede circa un minuto e i fotogrammi generati **non sono necessariamente fisicamente coerenti**. Da qui in poi si generano direttamente le azioni.

> **Il punto**
> 
> Generare azioni è generazione condizionata con un'altra variabile: un chunk di H azioni di d<sub>a</sub> numeri, condizionato da osservazione e istruzione, imparato da dimostrazioni.

### 2\. Osservare, agire, riosservare

**Il problema.** Un'immagine generata si guarda e basta. Un'azione cambia il mondo: dopo averla eseguita, la scena è diversa, e il robot deve decidere di nuovo.

**L'idea.** Si distinguono due cose. Lo **stato s<sub>t</sub>** è com'è davvero il mondo (dove sono il braccio e la tazza, con che velocità). L'**osservazione o<sub>t</sub>** è ciò che i sensori ne vedono: una o più immagini, gli angoli dei giunti. La politica vede solo o<sub>t</sub>. Il ciclo è:

`at ∼ πθ(· | ot, ℓ),   st+1 ∼ p(st+1 | st, at),   ot+1 ∼ p(ot+1 | st+1)`

A parole: la politica sceglie un'azione da ciò che vede; il mondo cambia stato; i sensori producono una nuova osservazione. È il **controllo a ciclo chiuso**: se la tazza scivola o qualcuno la sposta, l'osservazione successiva lo mostra e la politica corregge.

Un dettaglio pratico è *come* si comanda il braccio. Si può dire dove deve andare la pinza nello spazio (spazio cartesiano) oppure dare l'angolo di ogni giunto (spazio dei giunti). La cinematica diretta passa dagli angoli alla posa della pinza; quella inversa fa il contrario, e può avere più soluzioni o nessuna.

![Dalla slide 13: a sinistra il comando nello spazio cartesiano (assi colorati sulla pinza), a destra nello spazio dei giunti (j0…j5). La freccia in alto è la cinematica inversa, quella in basso la diretta.](../sito-src/L29/disp2_slide13_cinematica.png)

Perché i dati sono il collo di bottiglia: ogni dimostrazione costa il tempo di una persona al joystick, e robot diversi hanno camere e spazi d'azione diversi. Per questo si costruiscono dataset **cross-embodiment** che uniscono molti robot: Open X-Embodiment (slide 15) mette insieme 60 dataset, 22 tipi di robot, 527 abilità. Restano comunque **molti meno e molto meno vari** delle coppie immagine-testo del web.

> **Il punto**
> 
> La politica vede osservazioni, non lo stato; ogni azione cambia ciò che vedrà dopo. Si osserva, si agisce, si riosserva: il ciclo chiuso è ciò che permette di correggere gli errori.

### 3\. La prima politica end-to-end e lo spatial softmax

**Il problema.** Nel 2016 Levine e colleghi vollero una rete che andasse direttamente dai pixel ai motori (le coppie, cioè lo sforzo rotazionale di ogni giunto), per compiti come appendere una gruccia o avvitare un tappo.

![Dalla slide 17: tre convoluzioni, lo spatial softmax che trasforma ognuna delle 32 mappe in un punto (64 numeri), la concatenazione con gli angoli dei giunti, due strati pieni, 7 coppie in uscita. Circa 92 000 parametri in tutto.](../sito-src/L29/disp2_slide17_levine.png)

**L'idea.** Per muovere un braccio non serve sapere «c'è un martello»: serve sapere *dove* sono le cose. Lo **spatial softmax** trasforma ogni mappa di attivazione in un'unica coordinata: la posizione media pesata dalle attivazioni.

`Pc(i, j) = exp(Fc(i, j)) / ∑i′, j′ exp(Fc(i′, j′)),   xc = ∑i,j Pc(i, j) xij,   yc = ∑i,j Pc(i, j) yij`

F<sub>c</sub>(i, j) è l'attivazione del canale c nel pixel (i, j). La softmax qui non è sulle classi ma **sulle posizioni**: trasforma la mappa in una distribuzione di probabilità sui pixel. (x<sub>ij</sub>, y<sub>ij</sub>) sono le coordinate fisse del pixel, e (x<sub>c</sub>, y<sub>c</sub>) è il loro valore atteso.

![Figura generata: una mappa con una macchia di attivazione (a sinistra) diventa una distribuzione concentrata (a destra). Il cerchio è la posizione attesa, che può cadere fra due pixel (qui circa 7,8; 15,2); la croce è l'argmax, sempre su un pixel intero.](../sito-src/L29/disp2_softmax.png)

**Esempio piccolo.** In 1D con posizioni 0, 1, 2 e attivazioni (0, 0, 2): gli esponenziali sono (1; 1; 7,39), la somma 9,39, le probabilità (0,106; 0,106; 0,787), la posizione attesa 0,106 + 2 · 0,787 ≈ 1,68. Vicina al picco, ma **liscia e differenziabile**: se l'attivazione in 2 cresce, la posizione si sposta di poco verso 2. Un argmax darebbe sempre 2 e gradiente zero. Così la rete impara da sola dove mettere i suoi punti, senza annotazioni di keypoint.

I dati venivano da una procedura chiamata guided policy search: controllori che conoscevano la posizione esatta degli oggetti producevano i comandi, e la CNN imparava a imitarli vedendo solo i pixel. Decine di minuti di robot bastavano, ma la politica sapeva fare **un compito solo, senza linguaggio**. I VLA moderni ribaltano entrambe le cose.

> **Il punto**
> 
> Per il controllo conta dove sono le cose. Lo spatial softmax trasforma ogni mappa in un punto (x<sub>c</sub>, y<sub>c</sub>) con una media pesata differenziabile, e la rete impara i punti utili senza annotazioni.

### 4\. Imitare un esperto e la trappola della media

**Il problema.** Abbiamo dimostrazioni (o, ℓ, a). Il modo più naturale di usarle è trattarle come un problema supervisionato: dato o, prevedi a. Si chiama **behavioral cloning**, e la loss è la log-verosimiglianza negativa delle azioni dell'esperto:

`ℒBC = −𝔼(o, ℓ, a)∼𝒟 log πθ(a | o, ℓ)`

**La matematica.** Scegli come politica una gaussiana centrata sull'uscita della rete, con varianza fissa: π<sub>θ</sub>(a | o, ℓ) = 𝒩(a; f<sub>θ</sub>(o, ℓ), σ<sup>2</sup>I). Il logaritmo della densità è −‖a − f<sub>θ</sub>‖<sup>2</sup>/(2σ<sup>2</sup>) più una costante che non dipende da θ. Quindi

`−log πθ(a | o, ℓ) = ‖a − fθ(o, ℓ)‖2 / (2σ2) + C`

e minimizzarla è la stessa cosa che minimizzare l'MSE. È la derivazione di Prince (§ 5.3): scegliere una gaussiana in uscita equivale a fare i minimi quadrati.

**Dove si rompe.** L'ottimo dell'MSE è la **media condizionata** f\*(o, ℓ) = 𝔼\[A | o, ℓ\]. Se gli esperti fanno cose diverse nella stessa situazione, la media non è nessuna di loro.

![Figura generata con 40 dimostrazioni giocattolo: metà aggira l'ostacolo da sopra (rosso), metà da sotto (verde). La previsione che minimizza l'MSE è la media (blu) e passa esattamente nell'ostacolo.](../sito-src/L29/disp2_media.png)

**Con i numeri.** Metà delle dimostrazioni dice Δy = +1, metà Δy = −1. Prevedere 0 costa in media ½ · 1 + ½ · 1 = 1; prevedere +1 costa ½ · 0 + ½ · 4 = 2. L'MSE sceglie 0: **la scelta fisicamente peggiore ha la loss più bassa**. La gaussiana ha un picco solo, quindi non può rappresentare due modi. Il visionbook mostra lo stesso fenomeno sulle immagini (§ 32.3): la regressione diretta produce immagini sfocate perché fa la media di tutte le risposte possibili.

![Dalla slide 25 (Lei et al., 2026): le dimostrazioni a sinistra hanno due modi. A destra i difetti tipici: la regressione collassa su una traiettoria che non è nessuno dei due (a), una politica discreta salta fra passi (b), una generativa può rimbalzare fra i modi (c).](../sito-src/L29/disp2_slide25_multimodale.png)

> **Il punto**
> 
> Con una gaussiana a varianza fissa la behavioral cloning è l'MSE, e l'MSE impara la media. Con azioni multimodali la media è sbagliata: serve un modello che sappia campionare uno dei modi.

### 5\. Gli errori si accumulano: prevedere a blocchi

**Il problema.** Anche con un modello perfetto sui dati di training c'è un secondo guaio. In addestramento la politica vede solo le osservazioni prodotte dall'esperto. In esecuzione vede quelle prodotte da *sé stessa*. Un piccolo errore porta il braccio in una posizione che l'esperto non ha mai attraversato; lì la politica non ha dati e sbaglia di più; e così via.

`dπE(o) ≠ dπθ(o)`

d<sup>π</sup>(o) è la distribuzione delle osservazioni incontrate seguendo la politica π. È uno **spostamento di distribuzione creato dalla politica stessa** (il tema del [cap. 35](https://visionbook.mit.edu/bias_and_shift.html)).

![Schema, non un esperimento: se gli errori fossero indipendenti l'errore totale crescerebbe come ε·T (verde); se ogni errore porta in stati non visti, dove si sbaglia di più, cresce come ε·T² (rosso). Per questo l'accuratezza a un passo non garantisce il successo su compiti lunghi.](../sito-src/L29/disp2_deriva.png)

**Una contromisura: l'action chunking.** Invece di un comando alla volta la politica prevede H azioni insieme, ne esegue le prime h, riosserva e genera un nuovo chunk.

![H = 16 azioni previste, h = 8 eseguite (blu scuro), le altre scartate (azzurro). A ogni triangolo arancione il robot riosserva e genera un nuovo chunk.](../sito-src/L29/disp2_chunk.png)

Cosa si guadagna: le 16 azioni nascono insieme, quindi sono **coerenti fra loro** e non saltano da un modo all'altro a ogni passo; e la politica viene chiamata meno spesso (con controllo a 10 Hz e h = 8, 1,25 volte al secondo invece di 10), cosa utile quando è un modello lento. Il prezzo: con h grande si reagisce meno spesso. h piccolo dà feedback frequente, h grande meno chiamate.

> **Il punto**
> 
> In esecuzione la politica genera le proprie osservazioni, quindi gli errori si accumulano. Prevedere chunk di H azioni ed eseguirne h prima di riosservare dà movimenti coerenti e mantiene il ciclo chiuso.

### 6\. Diffusion Policy: diffusione sulle traiettorie

**Il problema.** Servono due cose insieme: un modello che rappresenti più modi (sezione 4) e che produca un chunk coerente (sezione 5). La [L27](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L27) ha già la risposta: i modelli di diffusione campionano da distribuzioni con tanti modi, e generano un oggetto intero alla volta.

**L'idea.** Si prende la diffusione per immagini e si sostituisce l'immagine con il chunk. Tutto il resto resta uguale.

`A(k) = √ᾱk A(0) + √(1 − ᾱk) ε,   ℒDP = 𝔼‖ε − εθ(A(k), k, o)‖2`

A<sup>(0)</sup> è un chunk dimostrato; k è il passo di diffusione (attenzione: **k non è il tempo del robot t**); ᾱ<sub>k</sub> va da quasi 1 (poco rumore) a quasi 0 (solo rumore); la rete ε<sub>θ</sub> vede il chunk rumoroso, il livello di rumore e l'osservazione, e deve indovinare il rumore. Per generare si parte da rumore puro e si applicano i passi inversi di DDPM o, più in fretta, di DDIM: nel setup reale di Diffusion Policy 100 passi in training e 10 in inferenza.

![Figura generata con il denoiser ideale sulle 40 dimostrazioni giocattolo: quattro campioni partono da rumore puro (sinistra) e dopo 10 passi DDIM (destra) sono traiettorie pulite. Due vanno sopra, due sotto; nessuno attraversa l'ostacolo, a differenza della media della sezione 4.](../sito-src/L29/disp2_diffusione.png)

L'architettura originale è una **U-Net 1D**: le convoluzioni scorrono lungo l'asse temporale del chunk invece che sull'immagine. L'osservazione entra con **FiLM**: le sue feature producono, per ogni canale, un fattore di scala e uno spostamento, FiLM(x, o) = γ(o) ⊙ x + β(o). È un modo economico di dire alla rete «in questa scena, amplifica questi canali».

![Dalla slide 32: il compito Push-T. Righe A e B, Diffusion Policy: la T finisce sul bersaglio (spunta verde). Righe C e D, LSTM-GMM e IBC: falliscono (croce rossa). L'ultima colonna è la media degli stati finali: nitida solo quando la politica riesce sempre.](../sito-src/L29/disp2_slide32_pusht.png)

> **Il punto**
> 
> Diffusion Policy è la diffusione della L27 applicata a un chunk H × d<sub>a</sub>, condizionata sull'osservazione con FiLM. Campiona un modo alla volta, quindi non cade nella trappola della media.

### 7\. I modelli VLA: un VLM che impara ad agire

**Il problema.** Diffusion Policy funziona, ma ogni politica è addestrata per un compito, senza linguaggio. Vogliamo dire al robot «metti la banana sulla Germania» e che capisca, anche se nei suoi dati robotici non c'è mai stata una bandiera.

**L'idea.** Esiste già un modello che sa cos'è una banana e una bandiera: un VLM addestrato sul web. Un **modello Vision-Language-Action** parte da un VLM e gli insegna a produrre azioni con le dimostrazioni robotiche.

`et = fVLM(It, ℓ),    At ∼ pθ(· | et, qt)`

Il VLM legge l'immagine I<sub>t</sub> e l'istruzione ℓ e produce feature e<sub>t</sub>; un decoder di azioni le trasforma in azioni, eventualmente usando anche lo stato del robot q<sub>t</sub> (angoli dei giunti, apertura della pinza). È transfer learning nel senso del [cap. 37](https://visionbook.mit.edu/transfer_learning.html): si riusano feature imparate dove i dati sono tanti (il web) per un compito dove sono pochi (il robot).

Il decoder può essere di due tipi, ed è la scelta che divide la lezione:

  - **token discreti**: l'azione diventa una parola in più del vocabolario, e il VLM la produce come produrrebbe un testo (RT-2, OpenVLA);
  - **testa continua**: un modulo separato genera il chunk con regressione, diffusione o flow matching (π<sub>0</sub>).

> **Il punto**
> 
> Un VLA è un VLM preaddestrato più un modo di produrre azioni. La conoscenza del web serve a capire istruzioni e oggetti nuovi; le dimostrazioni insegnano solo il movimento.

### 8\. Azioni come parole: RT-2 e OpenVLA

**Il problema.** Un modello linguistico produce token da un vocabolario finito. Un'azione è fatta di numeri reali. Come la si fa «dire» al modello?

**L'idea.** Si discretizza. Ogni componente dell'azione si taglia in B = 256 cestini e diventa un intero:

`b = clip(⌊B (a − amin)/(amax − amin)⌋, 0, B − 1)`

Esempio: a<sub>min</sub> = −0,1 m, a<sub>max</sub> = 0,1 m, a = 0,03. (0,03 + 0,1)/0,2 = 0,65, per 256 fa 166,4, quindi b = 166. Un cestino è largo 0,2/256 ≈ 0,78 mm, quindi l'errore di quantizzazione è al massimo circa 0,4 mm. Un'azione a 7 dimensioni diventa 7 token, e la loss è la cross-entropy dei modelli linguistici, token dopo token:

`ℒAR = −∑j=1da log pθ(bj | b<j, I, ℓ)`

La softmax sui 256 cestini può avere **più picchi**: a differenza della gaussiana, rappresenta azioni multimodali.

![Figura generata: 5000 valori di un'azione più quattro valori estremi. Se l'intervallo dei cestini andasse dal minimo al massimo (rosso) sarebbe largo il doppio, e metà dei 256 cestini resterebbe quasi vuota. OpenVLA usa il 1° e il 99° percentile (arancio): cestini più fini dove stanno i dati.](../sito-src/L29/disp2_cestini.png)

**RT-2** (Brohan et al., 2023) fa così con PaLI-X da 55 miliardi di parametri. Il trucco in più è il **co-fine-tuning**: si rifinisce mescolando dati robotici e dati visivo-linguistici del web, ℒ = λ<sub>robot</sub>ℒ<sub>robot</sub> + λ<sub>web</sub>ℒ<sub>web</sub>, così il modello non dimentica ciò che sapeva.

![Dalla slide 38: la stessa rete risponde «A grey donkey walks down the street» a una domanda sul web e «132 114 128 5 25 156» a un'istruzione robotica; la seconda stringa viene detokenizzata in uno spostamento \[0,1, −0,2, 0\] e una rotazione \[10°, 25°, −7°\].](../sito-src/L29/disp2_slide38_rt2.png)

Il risultato che conta (slide 42): sui compiti visti RT-1 e RT-2 fanno circa il 92%; su oggetti, sfondi e ambienti nuovi RT-1 scende al 32%, RT-2 resta al 62%. **Il guadagno è tutto sulla generalizzazione**, ed è quello che la conoscenza del web dovrebbe dare.

![Dalla slide 43: OpenVLA (7 miliardi). L'immagine passa per DINOv2 e SigLIP, un MLP proietta le feature fra i token di Llama 2, che produce i token d'azione; il de-tokenizer li trasforma in un'azione a 7 dimensioni.](../sito-src/L29/disp2_slide43_openvla.png)

**OpenVLA** (Kim et al., 2024) è la versione aperta: 7B parametri, due encoder visivi (SigLIP sa «cosa» c'è perché è addestrato con il testo, DINOv2 conserva meglio la geometria), circa 970 mila traiettorie di Open X-Embodiment. Per adattarlo a un robot nuovo basta LoRA sull'**1,4% dei parametri**, con prestazioni comparabili al fine-tuning completo.

**Il limite.** **Ogni token è un passaggio completo del backbone**. OpenVLA ne fa 7 per un'azione; RT-2 da 55B va a 1–3 Hz. Un chunk di 50 azioni a 7 dimensioni sarebbe 350 passaggi in sequenza. Per un robot che deve reagire in decimi di secondo è troppo.

> **Il punto**
> 
> Discretizzando ogni componente in 256 cestini l'azione diventa testo, e un VLM la produce con la sua cross-entropy senza cambiare architettura. Funziona e generalizza, ma costa un passaggio del backbone per ogni numero.

### 9\. Il flow matching e π<sub>0</sub>

**Il problema.** Vogliamo azioni continue (niente cestini), un chunk intero alla volta (niente 350 passaggi) e la conoscenza di un VLM.

**L'idea.** π<sub>0</sub> (Black et al., 2024) mette accanto al VLM PaliGemma (3B) un **action expert** da 300M parametri: un transformer piccolo che genera il chunk di H = 50 azioni con il **flow matching**. Il VLM si esegue una volta; l'action expert, leggero, fa 10 passi.

![Dalla slide 47: il VLM (SigLIP 400M + Gemma 2,6B) legge le immagini e «fold shirt»; l'action expert (300M) riceve lo stato q<sub>t</sub> e un chunk di rumore e produce a<sub>t</sub> … a<sub>t+H</sub>. A destra i robot: bimanuali, mobili, a un braccio.](../sito-src/L29/disp2_slide47_pi0.png)

**La matematica.** Prendi un chunk dimostrato A e del rumore ε della stessa forma, e uniscili con una retta:

`Aτ = (1 − τ) A + τ ε,   v* = dAτ/dτ = ε − A`

Con la convenzione delle slide τ = 0 è il dato e τ = 1 il rumore. La derivata di una retta è costante: la «velocità» che porta dal dato al rumore è ε − A, la stessa in ogni punto della retta. Attenzione: è la velocità del **processo generativo, non la velocità fisica del robot**. La rete impara a indovinarla vedendo solo il punto intermedio:

`ℒFM = 𝔼‖vθ(Aτ, τ, o, ℓ) − (ε − A)‖2`

Per generare si fa il percorso al contrario: si parte da rumore A<sup>1</sup> e si va verso τ = 0 a piccoli passi di Eulero, A<sup>τ−Δτ</sup> ≈ A<sup>τ</sup> − Δτ · v<sub>θ</sub>(A<sup>τ</sup>, τ, o, ℓ). π<sub>0</sub> usa 10 passi.

**Esempio a una dimensione.** A = 2, ε = −1. A τ = 0,25 il punto è 0,75 · 2 + 0,25 · (−1) = 1,25, e il bersaglio è −1 − 2 = −3. All'indietro con Δτ = 0,1 e una rete perfetta: ogni passo fa A ← A − 0,1 · (−3) = A + 0,3; dopo 10 passi −1 + 3 = 2. Si torna esattamente al dato.

![Figura generata, azioni a una dimensione con due modi (+1 e −1). A sinistra il training: ogni dato è collegato al suo rumore da una retta. A destra la generazione con la velocità ideale e 10 passi di Eulero: ogni campione parte dal rumore e finisce su uno dei due modi, mai a metà.](../sito-src/L29/disp2_flusso.png)

Con molti dati la velocità ideale è una media su tutte le rette che passano da quel punto, quindi le traiettorie di generazione si curvano (figura a destra) e decidono un modo strada facendo. Ecco perché anche il flow matching, come la diffusione, **gestisce le azioni multimodali**.

Confronto con Diffusion Policy (slide 51): entrambi producono un chunk continuo; Diffusion Policy prevede il rumore e campiona con la diffusione inversa, π<sub>0</sub> prevede la velocità e integra un'equazione differenziale; e soprattutto π<sub>0</sub> ha un VLM, linguaggio e dati di molti robot. Per un robot nuovo, si rifinisce sulle sue dimostrazioni con la stessa loss, completa o con LoRA.

> **Il punto**
> 
> Flow matching in tre righe: retta A<sup>τ</sup> = (1 − τ)A + τε, bersaglio ε − A, generazione con passi di Eulero da τ = 1 a 0. π<sub>0</sub> lo usa in un action expert accanto a un VLM: azioni continue, chunk di 50, 10 passi.

### 10\. Come si valuta, e cosa non funziona ancora

**Il problema.** Una politica può avere un errore di previsione piccolo e fallire, oppure fare un'azione diversa dall'esperto e riuscire (multimodalità). **L'errore di previsione non misura il successo**.

**L'idea.** Si conta: il tasso di successo SR̂ = (1/N) ∑<sub>i</sub> 1\[compito riuscito nella prova i\], su prove ripetute, separando oggetti, scene, istruzioni e robot visti e non visti, con perturbazioni e cambi di punto di vista, riportando quante prove, quali fallimenti, che latenza. Con N = 20 e 14 successi SR̂ = 0,7, ma l'errore standard è √(0,7 · 0,3/20) ≈ 0,10: due metodi a 0,70 e 0,80 su 20 prove non si distinguono.

![Dalla slide 55: LIBERO separa cosa cambia fra addestramento e test. Object: stessi oggetti, layout diversi; Spatial: oggetti diversi, stesso layout; Goal: obiettivi diversi; 100: tutto vario.](../sito-src/L29/disp2_slide55_libero.png)

La simulazione dà prove ripetibili e perturbazioni controllate, ma un buon risultato simulato non garantisce il trasferimento al mondo reale, dove contano calibrazione, contatti e percezione (è il tema della [L30](https://gabriele-marsili.github.io/appunti-magistrale-ai/anno-2/computer-vision/sito/#L30)). I limiti aperti (slide 56): **precisione** (un perno in un foro), **compiti lunghi** in cui un errore iniziale si propaga, oggetti e ambienti nuovi, latenza e sicurezza, geometria 3D da poche viste.

> **Il punto**
> 
> Una politica si giudica eseguendola: tasso di successo su molte prove, separando visto e non visto, con il numero di prove dichiarato. La simulazione aiuta ma non basta.

### Il riassunto in 10 righe

1.  Generare azioni è generazione condizionata: A<sub>t</sub> ∼ p<sub>θ</sub>(A<sub>t</sub> | o<sub>t</sub>, ℓ), un chunk H × d<sub>a</sub> imparato da dimostrazioni.
2.  Il robot vede osservazioni, non lo stato; il ciclo chiuso osserva, agisce, riosserva.
3.  Levine 2016: CNN end-to-end dai pixel alle coppie; lo spatial softmax trasforma ogni mappa in un punto differenziabile.
4.  Behavioral cloning con gaussiana a varianza fissa = MSE = media condizionata.
5.  Con dimostrazioni multimodali la media è un'azione sbagliata: servono modelli che campionano.
6.  Gli errori si accumulano perché la politica genera le proprie osservazioni; l'action chunking (H previste, h eseguite) aiuta.
7.  Diffusion Policy: diffusione della L27 sul chunk, U-Net 1D con FiLM, 100 passi in training e 10 DDIM in inferenza.
8.  VLA: VLM preaddestrato più testa d'azione; la conoscenza del web dà la generalizzazione.
9.  RT-2 e OpenVLA: 256 cestini per dimensione, token e cross-entropy; co-fine-tuning; LoRA sull'1,4%; lenti, un passaggio per token.
10. π<sub>0</sub>: action expert da 300M con flow matching (retta, velocità ε − A, 10 passi di Eulero), chunk di 50, fino a 50 Hz.

### Verifica di aver capito

**1. Perché minimizzare l'MSE sulle azioni è la stessa cosa che massimizzare la verosimiglianza, e con quale ipotesi?**

Se la politica è una gaussiana 𝒩(a; f<sub>θ</sub>(o, ℓ), σ<sup>2</sup>I) con σ fisso, −log π = ‖a − f<sub>θ</sub>‖<sup>2</sup>/(2σ<sup>2</sup>) + C con C indipendente da θ. Minimizzare l'una o l'altra dà lo stesso θ. L'ipotesi è la gaussiana unimodale a varianza fissa, ed è proprio quella che fallisce con azioni multimodali.

**2. Metà degli esperti gira a sinistra (Δy = −1) e metà a destra (Δy = +1). Cosa impara una rete addestrata con MSE, e un modello di diffusione?**

La rete con MSE impara la media, Δy = 0, che va contro l'ostacolo: la sua loss media è 1, contro 2 per una scelta netta. Il modello di diffusione impara la distribuzione e campiona −1 o +1, ognuno con probabilità circa ½: ogni campione è una traiettoria valida.

**3. Con H = 16 e h = 4, quante azioni vengono scartate a ogni chiamata, e cosa cambia rispetto a h = 12?**

Se ne scartano 12. Con h = 4 si riosserva ogni 4 passi: più reattivo, ma 3 volte più chiamate alla politica che con h = 12. Con h = 12 si scartano solo 4 azioni e si chiama meno spesso, ma si eseguono 12 comandi «alla cieca» prima di correggere.

**4. Discretizza a = −0,05 con amin = −0,1, amax = 0,1, B = 256. Perché OpenVLA usa i percentili invece di minimo e massimo?**

(−0,05 + 0,1)/0,2 = 0,25, per 256 = 64, quindi b = 64. Con i percentili pochi valori estremi non allargano l'intervallo: i cestini restano fini dove stanno quasi tutti i dati, e gli estremi vengono tagliati dal clip al primo o all'ultimo cestino.

**5. Nel flow matching, A = 1, ε = 3, τ = 0,5. Quanto vale Aτ e qual è il bersaglio della rete? Come si torna ad A?**

A<sup>τ</sup> = 0,5 · 1 + 0,5 · 3 = 2; bersaglio ε − A = 2. Partendo da A<sup>1</sup> = 3 con Δτ = 0,1 e la velocità giusta (2), ogni passo sottrae 0,2: dopo 10 passi 3 − 2 = 1.

**6. Perché RT-2 generalizza meglio di RT-1, e perché π0 è più veloce di OpenVLA a generare un chunk?**

RT-2 parte da un VLM addestrato sul web e continua ad allenarsi anche sui dati del web (co-fine-tuning): riconosce oggetti e concetti che nei dati robotici non ci sono (62% contro 32% su condizioni non viste). π<sub>0</sub> esegue il VLM una volta e poi 10 passi di un action expert piccolo che produce tutto il chunk; OpenVLA farebbe un passaggio del backbone da 7B per ognuno dei numeri del chunk.

### Come proseguire

Leggi Prince § 5.3 e il [cap. 32](https://visionbook.mit.edu/generative_models.html) del visionbook (§ 32.3, 32.7, 32.8) per la parte matematica, poi le pagine dei progetti Diffusion Policy, OpenVLA e π<sub>0</sub> con i video. La sezione Studia dal libro elenca tutto in ordine. Ora ripassa con le schede qui sotto, slide per slide; la guida allo studio in fondo ha le domande tipo orale.
