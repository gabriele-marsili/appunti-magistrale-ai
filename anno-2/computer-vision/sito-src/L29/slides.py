VB = 'https://visionbook.mit.edu/'
def L(slug, txt): return f'<a href="{VB}{slug}" target="_blank">{txt}</a>'
LK = {
 '{C32}': L('generative_models.html', 'cap. 32'),
 '{C34}': L('conditional_generative_models.html', 'cap. 34'),
 '{C37}': L('transfer_learning.html', 'cap. 37'),
 '{C51}': L('VLMs.html', 'cap. 51'),
 '{C35}': L('bias_and_shift.html', 'cap. 35'),
 '{C39}': L('imaging_geometry.html', 'cap. 39'),
 '{C26}': L('transformers.html', 'cap. 26'),
 '{C24}': L('convolutional_neural_nets.html', 'cap. 24'),
}
def P(n): return f' <em>· pag. {n}/58</em>'
def R(t):
    for k, v in LK.items(): t = t.replace(k, v)
    return t

# ===================== INTRODUZIONE =====================

s(1, "Vision-Language-Action Models: copertina", R("""
<p>Lezione del 24 novembre 2026, ancora di <b>Donald Shenaj</b>. Chiude il blocco sui modelli generativi: dopo immagini (<a href="#L27">L27</a>) e soggetti personalizzati (<a href="#L28">L28</a>), qui si generano <b>azioni di un robot</b>. Servono la diffusione e il flow matching della L27, i VLM della <a href="#L24">L24</a> e LoRA della <a href="#L25">L25</a>.</p>
<p>Il PDF ha 58 pagine e il footer stampa «n / 58» con n = pagina del PDF, copertina compresa. Le divisorie (3, 22, 34, 46, 53) non hanno footer.</p>
<div class="box k"><b>Il filo della lezione in una frase</b><p>Un robot che esegue un'istruzione deve campionare una <b>sequenza di comandi</b> condizionata da ciò che vede e da ciò che gli si chiede, poi riosservare e ripianificare; i modelli VLA lo fanno partendo da un VLM preaddestrato e aggiungendo una testa che produce azioni, come token discreti (RT-2, OpenVLA) o come blocchi continui generati con diffusione o flow matching (Diffusion Policy, π<sub>0</sub>).</p></div>
"""), sec=("l29-intro", "Introduzione", "slide 1–2"), printed=P(1))

s(2, "Lecture Outline", R("""
<p>Cinque parti:</p>
<ol>
<li><b>Embodied Vision Fundamentals</b>: dal generare immagini al generare azioni, osservazioni, stati, comandi, ciclo chiuso, dataset, le prime politiche visuomotorie. Slide 3–21.</li>
<li><b>Imitation Learning and Diffusion Policy</b>: behavioral cloning, perché l'MSE fallisce, errori che si accumulano, action chunking, diffusione sulle azioni. Slide 22–33.</li>
<li><b>Vision-Language-Action Models</b>: architettura, azioni discrete o continue, RT-2, OpenVLA. Slide 34–45.</li>
<li><b>Flow Matching for Action Generation</b>: π<sub>0</sub>, interpolazione lineare, loss di velocità, campionamento con Eulero. Slide 46–52.</li>
<li><b>Evaluation and Generalization</b>: tasso di successo, benchmark in simulazione, limiti, riassunto. Slide 53–58.</li>
</ol>
"""), printed=P(2))

# ===================== PARTE 1 =====================

s(3, "Embodied Vision Fundamentals", R("""<p>Divisoria della prima parte: cosa cambia quando la visione serve a <b>agire</b> nel mondo fisico (visione «incarnata», embodied).</p>"""),
  kind='div', sec=("l29-embodied", "Parte 1 · Fondamenti di visione incarnata", "slide 3–21"), printed='')

s(4, "Conditional Image Generation", R("""
<p>Il punto di partenza è la generazione condizionata della <a href="#L27">L27</a>: data una condizione c (testo, immagine di riferimento, mappa spaziale), campionare un'immagine coerente.</p>
<span class="f">x ∼ p<sub>θ</sub>(x | c),   x ∈ 𝒳 ⊆ ℝ<sup>H<sub>img</sub>×W<sub>img</sub>×3</sup></span>
<ul>
<li><b>dati</b>: coppie (x, c);</li>
<li><b>apprendimento</b>: approssimare la distribuzione condizionata dei dati;</li>
<li><b>inferenza</b>: campionare, di solito con denoising iterativo.</li>
</ul>
<p>La lezione riusa esattamente questo schema cambiando <i>cosa</i> si genera.</p>
<div class="box b"><b>Dal libro · {C34}, § 34.4.4</b><p>Il libro presenta la diffusione condizionata come un denoiser che riceve la condizione come ingresso in più: f<sub>θ</sub>(x<sub>t</sub>, t, c). Tutto ciò che segue (Diffusion Policy, π<sub>0</sub>) è lo stesso meccanismo con un'altra variabile al posto di x.</p></div>
"""), printed=P(4))

s(5, "Conditional Action Generation", R("""
<p>Stesso problema, nuova variabile: date le osservazioni o<sub>t</sub> e un'istruzione ℓ, campionare una <b>sequenza di comandi</b>.</p>
<span class="f">A<sub>t</sub> = (a<sub>t</sub>, …, a<sub>t+H−1</sub>) ∼ p<sub>θ</sub>(A<sub>t</sub> | o<sub>t</sub>, ℓ),   A<sub>t</sub> ∈ 𝒜<sup>H</sup> ⊆ ℝ<sup>H d<sub>a</sub></sup></span>
<ul>
<li>t: passo temporale del robot; H: quante azioni si prevedono insieme (lunghezza del <b>chunk</b>); d<sub>a</sub>: dimensione di un'azione (per esempio 7); 𝒜 ⊆ ℝ<sup>d<sub>a</sub></sup>: azioni valide.</li>
<li><b>Condizionamento</b>: immagini delle camere, misure interne del robot (<b>propriocezione</b>: posizioni e velocità dei giunti) e, se c'è, il linguaggio.</li>
<li><b>Dati</b>: dimostrazioni di un esperto (o<sub>t</sub>, ℓ, A<sub>t</sub>).</li>
<li><b>Inferenza</b>: eseguire, riosservare, ripianificare.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Contare le dimensioni: con H = 16 e d<sub>a</sub> = 7 il modello genera un vettore di 112 numeri, contro i 512 × 512 × 3 ≈ 786 mila di un'immagine. Il problema è piccolo in dimensione ma difficile perché ogni errore ha conseguenze fisiche.</p></div>
"""), printed=P(5))

s(6, "Image, Video, and Action Generation", R("""
<p>Tre generatori a confronto, con figure:</p>
<ul>
<li><b>immagine</b>: x ∼ p<sub>θ</sub>(x | c);</li>
<li><b>video</b>: una sequenza di osservazioni generata da un'istruzione. La striscia di 5 fotogrammi (Du et al., 2023) mostra un braccio che prende una spugna e pulisce un piatto, da «Pick up sponge and wipe plate»;</li>
<li><b>azioni</b>: una sequenza di comandi. La figura di Diffusion Policy (Chi et al., 2023) mostra un braccio che spinge un blocco a T; le traiettorie colorate sovrapposte sono i passi di denoising del chunk di azioni, dal rumore sparso alla traiettoria finale.</li>
</ul>
"""), printed=P(6))

s(7, "Image, Video, and Action Generation (tabella)", R("""
<table>
<tr><th></th><th>Immagine</th><th>Video</th><th>Azioni</th></tr>
<tr><td>Variabile</td><td>x</td><td>V = (x<sub>1</sub>, …, x<sub>T</sub>)</td><td>A<sub>t</sub></td></tr>
<tr><td>Dimensioni</td><td>H × W × 3</td><td>T × H × W × 3</td><td>H × d<sub>a</sub></td></tr>
<tr><td>Condizione</td><td>prompt, riferimenti</td><td>prompt, primo fotogramma</td><td>osservazione, istruzione</td></tr>
<tr><td>Dati</td><td>coppie immagine-condizione</td><td>coppie video-condizione</td><td>traiettorie dimostrate</td></tr>
<tr><td>Struttura temporale</td><td>un fotogramma</td><td>T fotogrammi</td><td>H azioni</td></tr>
<tr><td>Valutazione</td><td>fedeltà, allineamento</td><td>fedeltà, coerenza temporale</td><td><b>successo fisico del compito</b></td></tr>
</table>
<p>Video e chunk di azioni hanno in comune la dipendenza temporale. La differenza decisiva è l'ultima riga: un'immagine si giudica guardandola, un'azione solo eseguendola.</p>
"""), printed=P(7))

s(8, "Video Generation as a Policy: UniPi", R("""
<p>Prima idea storica (Du et al., 2023, <b>UniPi</b>): usare un generatore video come politica.</p>
<ol>
<li>un modello di diffusione video condizionato dal testo genera i fotogrammi futuri: V = (v<sub>1</sub>, …, v<sub>T</sub>) ∼ p<sub>θ</sub>(V | v<sub>0</sub>, ℓ);</li>
<li>un <b>modello di dinamica inversa</b> ricava l'azione fra due fotogrammi consecutivi: a<sub>t</sub> = f<sub>inv</sub>(v<sub>t</sub>, v<sub>t+1</sub>).</li>
</ol>
<ul>
<li>Pregio: il video è comune a robot e ambienti, solo f<sub>inv</sub> dipende dal robot.</li>
<li>Limiti: generare un video richiede circa un minuto, e i fotogrammi generati possono essere <b>fisicamente incoerenti</b>, quindi l'azione dedotta non è eseguibile.</li>
</ul>
<p>Lo schema mostra: testo e primo fotogramma, diffusione video con super-risoluzione temporale, dinamica inversa che produce comandi come «Move Joint = [Δx, Δy]», «Rotate = Δw».</p>
<p>Conclusione della slide: nel resto della lezione si generano <b>direttamente le azioni</b>, non i pixel.</p>
"""), printed=P(8))

s(9, "Action Generation: Key Differences", R("""
<p>Cosa rende le azioni diverse dalle immagini:</p>
<ul>
<li><b>Struttura temporale</b>: le azioni si eseguono in sequenza.</li>
<li><b>Vincoli fisici</b>: il robot può fare solo movimenti fattibili nel suo spazio di lavoro.</li>
<li><b>Multimodalità</b>: traiettorie diverse raggiungono lo stesso obiettivo.</li>
<li><b>Ciclo chiuso</b>: nuove osservazioni aggiornano le azioni.</li>
</ul>
<span class="f">a<sub>t</sub> ∼ π<sub>θ</sub>(· | o<sub>t</sub>, ℓ),   s<sub>t+1</sub> ∼ p(s<sub>t+1</sub> | s<sub>t</sub>, a<sub>t</sub>),   o<sub>t+1</sub> ∼ p(o<sub>t+1</sub> | s<sub>t+1</sub>)</span>
<p>s<sub>t</sub> è lo <b>stato fisico</b> vero (robot e ambiente), o<sub>t</sub> ciò che i sensori ne vedono. La politica π<sub>θ</sub> vede solo o<sub>t</sub>; ogni azione cambia lo stato e quindi le osservazioni successive.</p>
<div class="box x"><b>Approfondimento</b><p>È lo schema di un processo decisionale di Markov parzialmente osservabile: lo stato evolve con p(s<sub>t+1</sub> | s<sub>t</sub>, a<sub>t</sub>) ma l'agente vede solo o<sub>t</sub>. Prince, cap. 19, § 19.1 introduce stati, azioni, politiche e transizioni nel caso dell'apprendimento per rinforzo; qui però non c'è ricompensa: si impara copiando un esperto (§ 19.7 distingue proprio l'RL offline dall'imitation learning).</p></div>
"""), printed=P(9))

s(10, "VLA Foundation Models: Definition", R("""
<p><b>Definizione</b>: un modello <b>Vision-Language-Action</b> (VLA) prende osservazioni visive e un'istruzione in linguaggio e prevede azioni del robot.</p>
<ul>
<li>Una <b>politica specifica</b> è addestrata per pochi compiti.</li>
<li>Un <b>robot foundation model</b> è addestrato su molti compiti e ambienti, spesso su più robot diversi.</li>
<li>Molti VLA partono da un <b>VLM preaddestrato</b> (<a href="#L24">L24</a>); le dimostrazioni robotiche insegnano a prevedere azioni.</li>
</ul>
<span class="f">θ<sub>VLM</sub> (conoscenza visivo-linguistica) —adattamento / co-training con dati robotici→ θ<sub>VLA</sub> (previsione di azioni)</span>
<div class="box b"><b>Dal libro · {C37}, § 37.3</b><p>È un caso di transfer learning: si parte dai pesi di un modello addestrato su un compito ricco di dati (testo e immagini dal web) e li si rifinisce su un compito povero di dati (azioni robotiche). Il libro spiega perché funziona: le feature preaddestrate contengono già concetti (oggetti, relazioni, parole) che il compito nuovo non avrebbe dati per imparare da zero.</p></div>
"""), printed=P(10))

s(11, "Visual Grounding and Affordances", R("""
<p>Istruzione: «Grasp the mug by its handle». Quattro passi:</p>
<ol>
<li><b>Riconoscimento</b>: trovare la tazza nell'immagine.</li>
<li><b>Grounding</b>: localizzare il manico (collegare le parole a una regione).</li>
<li><b>Affordance</b>: capire se e come il manico si può afferrare (regione afferrabile, larghezza, orientazione).</li>
<li><b>Controllo</b>: portare la pinza sul manico e chiuderla.</li>
</ol>
<p><b>Affordance</b>: un'azione che un oggetto o una sua parte rende possibile, come prendere la tazza per il manico.</p>
<p>Il punto: <b>riconoscere e localizzare non basta</b> per sapere quale movimento fare. Un detector (<a href="#L19">L19</a>) dà il riquadro della tazza, non dove e come chiudere la pinza.</p>
"""), printed=P(11))

s(12, "Observations, States, and Actions", R("""
<ul>
<li><b>Stato</b> s<sub>t</sub>: stato fisico di robot e ambiente (non osservato direttamente).</li>
<li><b>Osservazione</b> o<sub>t</sub>: immagini, profondità e propriocezione (posizioni e velocità dei giunti); può includere una breve storia.</li>
<li><b>Azione</b> a<sub>t</sub>: obiettivi dei giunti, spostamento dell'end-effector (la pinza) o comando della pinza.</li>
<li><b>Istruzione</b> ℓ: descrizione del compito in linguaggio naturale.</li>
</ul>
<span class="f">a<sub>t</sub> ∼ π<sub>θ</sub>(· | o<sub>t</sub>, ℓ)</span>
<p>Le quattro foto mostrano un braccio bianco con una tazza rossa: 1. avvicinamento, 2. chiusura della pinza, 3. sollevamento, 4. posa accanto a una ciotola blu. Ogni fase corrisponde a molti passi di controllo.</p>
"""), printed=P(12))

s(13, "Cartesian-Space and Joint-Space Control", R("""
<p>Esempio di comando a 7 dimensioni dell'end-effector:</p>
<span class="f">a<sub>t</sub> = (Δx, Δy, Δz, Δr<sub>x</sub>, Δr<sub>y</sub>, Δr<sub>z</sub>, g)</span>
<p>tre numeri di traslazione, tre di rotazione, uno per la pinza (aperta o chiusa).</p>
<p>La figura confronta due modi di comandare lo stesso braccio:</p>
<ul>
<li><b>spazio cartesiano</b> (a sinistra): si dice dove deve andare la pinza nello spazio;</li>
<li><b>spazio dei giunti</b> (a destra): si dà l'angolo di ogni giunto (θ<sub>1</sub>…θ<sub>n</sub>).</li>
</ul>
<p>La <b>cinematica diretta</b> passa dagli angoli dei giunti alla posa della pinza; la <b>cinematica inversa</b> fa il contrario (e può avere più soluzioni o nessuna). Le frecce in alto e in basso della figura sono queste due trasformazioni.</p>
<div class="box b"><b>Dal libro · {C39}</b><p>Posizione e orientazione della pinza sono un moto rigido, la stessa coppia rotazione più traslazione (R, t) dei parametri estrinseci di una camera (<a href="#L11">L11</a>). Δr<sub>x</sub>, Δr<sub>y</sub>, Δr<sub>z</sub> sono una piccola rotazione scritta con tre numeri invece che con una matrice 3 × 3.</p></div>
"""), printed=P(13))

s(14, "Closed-Loop Robot Control", R("""
<p>Il ciclo:</p>
<ol>
<li>osservare l'ambiente;</li>
<li>prevedere un'azione o una breve sequenza;</li>
<li>eseguire i comandi;</li>
<li>acquisire una nuova osservazione e ripetere.</li>
</ol>
<span class="f">o<sub>t</sub> —π<sub>θ</sub>→ a<sub>t</sub> —ambiente→ o<sub>t+1</sub> —π<sub>θ</sub>→ a<sub>t+1</sub></span>
<p>Il <b>feedback visivo</b> permette di correggere quando l'ambiente cambia o un'azione fallisce (un oggetto scivola, qualcuno lo sposta). La figura (Black et al., 2024, π<sub>0</sub>) riassume la pipeline: dataset multi-robot, VLM preaddestrato, post-training su compiti difficili, esecuzione a ciclo chiuso.</p>
"""), printed=P(14))

s(15, "Robot Demonstration Datasets", R("""
<ul>
<li>Una dimostrazione contiene osservazioni sincronizzate e azioni dell'esperto; l'annotazione in linguaggio dice qual è il compito.</li>
<li>Fonti comuni: <b>teleoperazione</b> (un umano guida il robot) e politiche scritte a mano.</li>
<li>I dati robotici sono <b>costosi e poco vari</b> rispetto alle coppie immagine-testo del web.</li>
<li>Robot diversi hanno spazi d'azione e punti di vista diversi: i dataset <b>cross-embodiment</b> uniscono dimostrazioni di più piattaforme.</li>
</ul>
<span class="f">𝒟 = {(o<sub>t</sub><sup>(i)</sup>, ℓ<sup>(i)</sup>, a<sub>t</sub><sup>(i)</sup>)}<sub>i,t</sub></span>
<p>La figura è il mosaico di Open X-Embodiment (2023): 22 tipi di robot, 527 abilità, 60 dataset riuniti.</p>
"""), printed=P(15))

s(16, "End-to-End Visuomotor Control", R("""
<p>Levine et al. (2016): imparare una mappa <b>diretta</b> dalle immagini e dalle misure del robot ai <b>coppie dei motori</b> u<sub>t</sub> (lo sforzo rotazionale di ogni giunto).</p>
<span class="f">u<sub>t</sub> ∼ π<sub>θ</sub>(u<sub>t</sub> | o<sub>t</sub>)</span>
<p>Le foto mostrano i compiti sul robot PR2: appendere una gruccia (hanger), inserire un cubo in una forma, usare un martello per estrarre un chiodo, avvitare il tappo di una bottiglia.</p>
<p><b>Nota della slide</b>: i VLA moderni prevedono comandi dell'end-effector o obiettivi dei giunti, spesso a blocchi (action chunk), non coppie motrici.</p>
"""), printed=P(16))

s(17, "Early Deep Visuomotor Policies", R("""
<p>L'architettura di Levine et al. (figura):</p>
<ul>
<li><b>3 strati convoluzionali</b> (64, 32, 32 filtri) sull'immagine RGB 240 × 240;</li>
<li><b>spatial softmax</b>: ogni mappa di feature diventa una sola coordinata 2D, un «punto feature» (32 punti, quindi 64 numeri);</li>
<li><b>concatenazione</b> con la configurazione dei giunti;</li>
<li><b>strati completamente connessi</b> fino alle 7 coppie motrici.</li>
</ul>
<p>Rete minuscola, ma tutta differenziabile: si addestra end-to-end dalla perdita sulle coppie.</p>
<div class="box b"><b>Dal libro · {C24}</b><p>Ogni strato convoluzionale produce mappe di attivazione allineate all'immagine (canale c, posizione i, j). Lo spatial softmax sfrutta proprio questa disposizione spaziale, che un pooling globale o uno strato completamente connesso butterebbero via.</p></div>
"""), printed=P(17))

s(18, "Guided Policy Search", R("""
<p>Come si ottenevano i dati di addestramento nel 2016:</p>
<ol>
<li>durante il training si ottimizzano controllori specifici per il compito, che <b>conoscono lo stato</b> vero di robot e ambiente (posizioni esatte degli oggetti);</li>
<li>si raccolgono osservazioni e comandi corrispondenti;</li>
<li>si addestra una CNN a prevedere i comandi <b>dalle sole osservazioni</b>;</li>
<li>al momento dell'uso basta la camera.</li>
</ol>
<p>Numeri della slide: CNN di circa <b>92 000 parametri</b>, addestrata con <b>decine di minuti</b> di interazione col robot. È un «insegnante» con informazioni privilegiate che istruisce uno «studente» che vede solo pixel.</p>
"""), printed=P(18))

s(19, "Spatial Softmax and Feature Points", R("""
<p>Sia F<sub>c</sub>(i, j) l'attivazione del canale c nella posizione (i, j) dell'ultimo strato convoluzionale. Invece di tenere la mappa intera se ne estrae la <b>posizione attesa</b>:</p>
<span class="f">P<sub>c</sub>(i, j) = exp(F<sub>c</sub>(i, j)) / ∑<sub>i′, j′</sub> exp(F<sub>c</sub>(i′, j′))</span>
<span class="f">x<sub>c</sub> = ∑<sub>i,j</sub> P<sub>c</sub>(i, j) x<sub>ij</sub>,   y<sub>c</sub> = ∑<sub>i,j</sub> P<sub>c</sub>(i, j) y<sub>ij</sub></span>
<ul>
<li>P<sub>c</sub>: una distribuzione di probabilità sulle posizioni dell'immagine, una per canale (softmax sulle posizioni, non sulle classi);</li>
<li>(x<sub>ij</sub>, y<sub>ij</sub>): coordinate fisse del pixel (i, j) nel piano immagine;</li>
<li>(x<sub>c</sub>, y<sub>c</sub>): la posizione media sotto P<sub>c</sub>, un «punto feature» <b>differenziabile</b>.</li>
</ul>
<p>La rete impara da sola dove mettere i punti, senza annotazioni di keypoint.</p>
<div class="box k"><b>Da saper fare</b><p>Esempio 1D con tre posizioni x = 0, 1, 2 e attivazioni F = (0, 0, 2): exp = (1, 1, 7,39), somma 9,39, P = (0,106, 0,106, 0,787), posizione attesa 0 · 0,106 + 1 · 0,106 + 2 · 0,787 ≈ 1,68. Il punto cade vicino al picco ma resta una funzione liscia delle attivazioni, quindi il gradiente passa (un argmax darebbe 2 e gradiente nullo).</p></div>
"""), printed=P(19))

s(20, "Evolution of VLA Architectures", R("""
<p>La figura (Kawaharazuka et al., 2025) è una linea del tempo per famiglie: CNN (CLIPort), Transformer (Gato, VIMA), backbone VLM (RT-1, RT-2, RT-X, OpenVLA), diffusion policy (Octo), DiT (RDT-1B), flow matching (π<sub>0</sub>), azioni latenti (LAPA), architetture gerarchiche (GR00T N1, π<sub>0.5</sub>).</p>
<p>Quattro tappe:</p>
<ol>
<li>politiche visuomotorie CNN (Levine);</li>
<li>politiche robotiche con transformer;</li>
<li>VLM preaddestrati come backbone (RT-2, OpenVLA);</li>
<li>diffusione e flow matching per generare le azioni (Diffusion Policy, π<sub>0</sub>).</li>
</ol>
"""), printed=P(20))

s(21, "Visuomotor Policies vs. VLA Foundation Models", R("""
<table>
<tr><th></th><th>Levine et al., 2016</th><th>RT-2 / OpenVLA / π<sub>0</sub></th></tr>
<tr><td>Condizionamento</td><td>immagine + propriocezione</td><td>immagine + istruzione</td></tr>
<tr><td>Preaddestramento</td><td>CNN specifica</td><td>VLM + dati robotici</td></tr>
<tr><td>Uscita</td><td>coppie motrici</td><td>token discreti o chunk continui</td></tr>
<tr><td>Supervisione</td><td>guided policy search</td><td>imitation learning su larga scala</td></tr>
</table>
<p>Le politiche visuomotorie classiche servono per compiti specifici; i VLA usano il linguaggio e l'addestramento su larga scala per fare <b>molti compiti</b> con un solo modello.</p>
"""), printed=P(21))

# ===================== PARTE 2 =====================

s(22, "Imitation Learning and Diffusion Policy", R("""<p>Divisoria: come si impara una politica copiando un esperto, e perché serve un modello generativo.</p>"""),
  kind='div', sec=("l29-imit", "Parte 2 · Imitation learning e Diffusion Policy", "slide 22–33"), printed='')

s(23, "Imitation Learning and Behavioral Cloning", R("""
<ul>
<li>La previsione di azioni diventa <b>apprendimento supervisionato</b>.</li>
<li>L'esperto fornisce l'azione bersaglio in ogni stato dimostrato.</li>
<li>La politica viene ottimizzata per dare alta probabilità alle azioni dimostrate.</li>
</ul>
<span class="f">ℒ<sub>BC</sub> = −𝔼<sub>(o, ℓ, a)∼𝒟</sub> log π<sub>θ</sub>(a | o, ℓ)</span>
<p>È la <b>behavioral cloning</b>: massima verosimiglianza sulle azioni dell'esperto, come la cross-entropy della classificazione ma con le azioni al posto delle etichette.</p>
"""), printed=P(23))

s(24, "Maximum Likelihood as Action Regression", R("""
<p>La behavioral cloning massimizza la verosimiglianza: θ* = arg max<sub>θ</sub> ∑ log π<sub>θ</sub>(a | o, ℓ).</p>
<p>Con una politica <b>gaussiana a varianza fissa</b> π<sub>θ</sub>(a | o, ℓ) = 𝒩(a; f<sub>θ</sub>(o, ℓ), σ<sup>2</sup>I):</p>
<span class="f">−log π<sub>θ</sub>(a | o, ℓ) = ‖a − f<sub>θ</sub>(o, ℓ)‖<sub>2</sub><sup>2</sup> / (2σ<sup>2</sup>) + C</span>
<p>con C che non dipende da θ. Quindi, a σ fisso, la massima verosimiglianza <b>è</b> la regressione MSE: ℒ<sub>MSE</sub> = 𝔼‖a − f<sub>θ</sub>(o, ℓ)‖<sub>2</sub><sup>2</sup>.</p>
<p><b>Nota</b>: la gaussiana ha un solo picco, quindi modella una distribuzione <b>unimodale</b>.</p>
<div class="box k"><b>Da saper fare</b><p>La derivazione: la densità gaussiana in d<sub>a</sub> dimensioni è (2πσ<sup>2</sup>)<sup>−d<sub>a</sub>/2</sup> exp(−‖a − f‖<sup>2</sup>/(2σ<sup>2</sup>)); il logaritmo dà −‖a − f‖<sup>2</sup>/(2σ<sup>2</sup>) − (d<sub>a</sub>/2) log(2πσ<sup>2</sup>), e il secondo pezzo è la costante C. Cambiando segno e moltiplicando per 2σ<sup>2</sup> (che non sposta il minimo) resta l'MSE.</p></div>
<div class="box b"><b>Dal libro · Prince, cap. 5, § 5.3</b><p>Prince fa la stessa derivazione per la regressione univariata: scegliere la gaussiana come distribuzione d'uscita e minimizzare la log-verosimiglianza negativa porta ai minimi quadrati. Il visionbook usa lo stesso argomento nel {C32} (§ 32.3) per mostrare perché la regressione diretta produce immagini sfocate: è la media di tutte le risposte possibili.</p></div>
"""), printed=P(24))

s(25, "Multimodal Action Distributions", R("""
<ul>
<li>Più traiettorie raggiungono lo stesso obiettivo: un robot può aggirare un ostacolo <b>a sinistra o a destra</b>.</li>
<li>Con la regressione a errore quadratico la previsione ottima è la <b>media condizionata</b>:</li>
</ul>
<span class="f">f*(o, ℓ) = 𝔼[A | o, ℓ]</span>
<p>Figura (Lei et al., 2026). A sinistra le dimostrazioni umane: tratteggi rossi che girano sopra l'ostacolo (Mode 1) e verdi che girano sotto (Mode 2). A destra quattro politiche imparate: (a) behavioral cloning: «Mode Collapse», una sola traiettoria che non rispetta nessuno dei due modi; (b) politica discreta: «Temporal Discontinuities», salti fra un passo e l'altro; (c) politica generativa: «Mode Bouncing», a volte rimbalza fra i due modi; (d) il metodo degli autori: «Consistent &amp; Fine-Grained», segue un solo modo in modo pulito.</p>
<p>La media delle due traiettorie buone <b>collide con l'ostacolo</b>: serve un modello generativo che rappresenti entrambe e ne scelga una.</p>
<div class="box k"><b>Da saper fare</b><p>Numeri: metà delle dimostrazioni dice Δy = +1 (sopra l'ostacolo), metà Δy = −1 (sotto). Prevedere Δy = 0 dà errore quadratico medio ½ · 1 + ½ · 1 = 1; prevedere +1 dà ½ · 0 + ½ · 4 = 2. L'MSE preferisce quindi 0, cioè dritto contro l'ostacolo, la scelta fisicamente peggiore. Un modello generativo invece campiona +1 o −1 con probabilità ½ ciascuno, e ogni campione è una traiettoria valida.</p></div>
"""), printed=P(25))

s(26, "Compounding Errors in Behavioral Cloning", R("""
<ul>
<li>In addestramento le osservazioni vengono dalle traiettorie dell'esperto.</li>
<li>In esecuzione il robot segue le <b>proprie</b> azioni.</li>
<li>Un'azione sbagliata porta in un'osservazione mai vista; lì la politica sbaglia di più, e gli errori <b>si accumulano</b>.</li>
</ul>
<span class="f">d<sup>π<sub>E</sub></sup>(o) ≠ d<sup>π<sub>θ</sub></sup>(o)</span>
<p>d<sup>π</sup>(o) è la distribuzione delle osservazioni che si incontrano seguendo la politica π (π<sub>E</sub> = esperto).</p>
<p><b>Conseguenza</b>: un'alta accuratezza a un passo non garantisce il successo su un compito lungo.</p>
<div class="box b"><b>Dal libro · {C35}, § 35.2</b><p>È uno spostamento di distribuzione (distribution shift) fra addestramento e uso, il tema del capitolo 35, ma con un'aggravante: qui è la politica stessa a creare lo spostamento, perché le sue azioni decidono quali osservazioni vedrà. Rimedi classici: dati di correzione raccolti dove il robot sbaglia (DAgger), dimostrazioni con piccole perturbazioni, e il ciclo chiuso con chunk brevi.</p></div>
"""), printed=P(26))

s(27, "Action Chunking", R("""
<p>Invece di un solo comando si prevede un orizzonte di H azioni:</p>
<span class="f">A<sub>t</sub> = (a<sub>t</sub>, a<sub>t+1</sub>, …, a<sub>t+H−1</sub>) ∈ ℝ<sup>H d<sub>a</sub></sup></span>
<ul>
<li><b>Orizzonte di previsione</b> H: quante azioni genera la politica.</li>
<li><b>Orizzonte di esecuzione</b> h ≤ H: quante se ne eseguono davvero.</li>
<li>Dopo h comandi si osserva o<sub>t+h</sub> e si genera un nuovo chunk A<sub>t+h</sub> ∼ p<sub>θ</sub>(A | o<sub>t+h</sub>, ℓ).</li>
<li>Esempio: H = 16, h = 8.</li>
</ul>
<p>h grande: meno chiamate alla politica (utile se è lenta). h piccolo: feedback più frequente.</p>
<div class="box k"><b>Da saper fare</b><p>Con un controllo a 10 Hz, H = 16 e h = 8, la politica viene chiamata 10/8 = 1,25 volte al secondo invece di 10, e ogni chunk «copre» 1,6 s di futuro ma ne esegue 0,8. Il chunk impone anche coerenza: le 16 azioni nascono insieme, quindi non saltano fra un modo e l'altro a ogni passo.</p></div>
"""), printed=P(27))

s(28, "Diffusion Policy", R("""
<p><b>Training</b>: prendere un chunk di azioni da una dimostrazione, aggiungere rumore gaussiano, addestrare una rete a prevedere il rumore condizionata sulle osservazioni.</p>
<p><b>Inferenza</b>: partire da un chunk di rumore gaussiano, togliere il rumore iterativamente, eseguire le prime h azioni, riosservare.</p>
<p>La figura (Chi et al., 2023, variante CNN) è una <b>U-Net 1D</b> lungo l'asse temporale del chunk (blocchi Conv1D). L'osservazione entra in ogni blocco con <b>FiLM</b>:</p>
<span class="f">FiLM(x, o) = γ(o) ⊙ x + β(o)</span>
<p>Le feature dell'osservazione producono un fattore di scala γ e uno spostamento β per canale, che modulano le attivazioni x della U-Net.</p>
<div class="box x"><b>Approfondimento</b><p>FiLM (feature-wise linear modulation) è un modo economico di condizionare: invece di concatenare o fare attenzione, la condizione decide <i>quanto</i> amplificare e spostare ogni canale. È parente dell'adaLN dei DiT visto in <a href="#L27">L27</a>, dove il passo di diffusione genera scala e spostamento della normalizzazione.</p></div>
"""), printed=P(28))

s(29, "Diffusion of Action Sequences", R("""
<p><b>Prima</b> (immagini): x<sub>0</sub> è un'immagine, il denoiser prevede il rumore da x<sub>k</sub> e dalla condizione c:</p>
<span class="f">x<sub>k</sub> = √ᾱ<sub>k</sub> x<sub>0</sub> + √(1 − ᾱ<sub>k</sub>) ε,   ℒ<sub>image</sub> = 𝔼‖ε − ε<sub>θ</sub>(x<sub>k</sub>, k, c)‖<sub>2</sub><sup>2</sup></span>
<p><b>Ora</b> (azioni): si sostituisce x<sub>0</sub> con A<sup>(0)</sup> = (a<sub>t</sub>, …, a<sub>t+H−1</sub>) e si condiziona sull'osservazione:</p>
<span class="f">A<sup>(k)</sup> = √ᾱ<sub>k</sub> A<sup>(0)</sup> + √(1 − ᾱ<sub>k</sub>) ε,   ℒ<sub>DP</sub> = 𝔼‖ε − ε<sub>θ</sub>(A<sup>(k)</sup>, k, o)‖<sub>2</sub><sup>2</sup></span>
<p><b>Notazione</b>: t è il tempo del robot, k il passo di diffusione (livello di rumore). Non confonderli.</p>
<div class="box b"><b>Dal libro · {C32}, § 32.8 e Prince, cap. 18</b><p>Formula chiusa del processo in avanti e loss di previsione del rumore sono esattamente quelle della <a href="#L27">L27</a> (Prince § 18.2 ed eq. 18.39–18.40, dove ᾱ si chiama α). Cambia solo la forma del tensore: H × d<sub>a</sub> invece di H × W × 3.</p></div>
"""), printed=P(29))

s(30, "Diffusion Policy: Reverse Sampling", R("""
<p>Si parte da A<sup>(K)</sup> ∼ 𝒩(0, I) e si applica il passo inverso di DDPM:</p>
<span class="f">A<sup>(k−1)</sup> = (1/√α<sub>k</sub>) (A<sup>(k)</sup> − (β<sub>k</sub>/√(1 − ᾱ<sub>k</sub>)) ε<sub>θ</sub>(A<sup>(k)</sup>, k, o)) + σ<sub>k</sub> z</span>
<ul>
<li>ε<sub>θ</sub>: rumore previsto, condizionato dall'osservazione;</li>
<li>z ∼ 𝒩(0, I): rumore nuovo, omesso all'ultimo passo;</li>
<li>σ<sub>k</sub>: scala del rumore del processo inverso;</li>
<li>si ripete fino ad A<sup>(0)</sup>, il chunk pulito.</li>
</ul>
<p>Configurazione reale riportata: <b>100 passi</b> di diffusione in training, <b>10 passi DDIM</b> in inferenza (DDIM, <a href="#L27">L27</a>, permette di saltare passi).</p>
"""), printed=P(30))

s(31, "Sampling and Executing a Policy", R("""
<ol>
<li>Inizializzare un chunk di azioni con rumore gaussiano.</li>
<li>Applicare i passi di denoising condizionati sull'ultima osservazione.</li>
<li>Eseguire solo una parte del chunk.</li>
<li>Riosservare e ripetere.</li>
</ol>
<p>La figura (Chi et al., formulazione generale): in ingresso una sequenza di osservazioni O<sub>t</sub> (immagini e posa del robot), la Diffusion Policy ε<sub>θ</sub>(O, A, k) genera la sequenza A<sub>t</sub> sull'orizzonte di previsione T<sub>p</sub>; se ne eseguono T<sub>a</sub> azioni, poi si riparte da O<sub>t+T<sub>a</sub></sub>. In basso le tre immagini mostrano il chunk che si forma: punti sparsi (rumore), traiettoria abbozzata, traiettoria pulita.</p>
<p>Corrispondenza di notazione: nella figura T<sub>p</sub> = H e T<sub>a</sub> = h.</p>
"""), printed=P(31))

s(32, "Diffusion Policy: Experimental Results", R("""
<ul>
<li>Compito <b>Push-T</b>: spingere un oggetto a forma di T fino a una posa bersaglio.</li>
<li>Più traiettorie raggiungono lo stesso bersaglio (multimodale).</li>
</ul>
<p>La figura ha quattro righe di prove nel tempo e una colonna finale con la media degli stati finali: A) Diffusion Policy end-to-end e B) Diffusion Policy con feature R3M finiscono con la T sovrapposta al bersaglio (spunta verde); C) LSTM-GMM e D) IBC (implicit behavior cloning) lasciano la T storta o lontana (croce rossa), e la media degli stati finali è sfocata.</p>
<p>Messaggio: la diffusione raggiunge la configurazione bersaglio in modo più costante.</p>
"""), printed=P(32))

s(33, "Diffusion Policy and VLA Models", R("""
<p><b>Diffusion Policy</b> originale: chunk condizionati solo dalle osservazioni, A<sub>t</sub> ∼ p<sub>θ</sub>(· | o<sub>t</sub>).</p>
<p><b>VLA</b>: condizionati anche dall'istruzione, A<sub>t</sub> ∼ p<sub>θ</sub>(· | o<sub>t</sub>, ℓ).</p>
<ul>
<li>Diffusion Policy si può estendere al linguaggio.</li>
<li>Un VLM preaddestrato può fornire le feature visive e linguistiche a un generatore di azioni basato sulla diffusione.</li>
</ul>
<p>È il ponte verso la terza parte: il VLM capisce scena e istruzione, una testa generativa produce i movimenti.</p>
"""), printed=P(33))

# ===================== PARTE 3 =====================

s(34, "Vision-Language-Action Models", R("""<p>Divisoria: modelli che partono da un VLM e imparano a produrre azioni.</p>"""),
  kind='div', sec=("l29-vla", "Parte 3 · Modelli Vision-Language-Action", "slide 34–45"), printed='')

s(35, "VLA Architecture", R("""
<p>Due stadi:</p>
<span class="f">e<sub>t</sub> = f<sub>VLM</sub>(I<sub>t</sub>, ℓ)     A<sub>t</sub> ∼ p<sub>θ</sub>(· | e<sub>t</sub>, q<sub>t</sub>)</span>
<ul>
<li><b>Encoder visivo</b>: estrae feature dall'immagine I<sub>t</sub>.</li>
<li><b>Backbone multimodale</b>: elabora feature visive e istruzione ℓ, produce e<sub>t</sub>.</li>
<li><b>Stato del robot</b> q<sub>t</sub> (facoltativo): posizioni dei giunti, apertura della pinza.</li>
<li><b>Decoder di azioni</b>: prevede le azioni da e<sub>t</sub> e, se c'è, q<sub>t</sub>.</li>
</ul>
<div class="box b"><b>Dal libro · {C51}, § 51.3–51.4</b><p>L'encoder visivo e il backbone sono quelli della L24: un encoder d'immagine (ViT, SigLIP) i cui token vengono proiettati nello spazio dei token del modello linguistico, che li legge insieme alle parole. Il libro lo chiama «tradurre fra modalità»; qui la traduzione va da immagine più testo ad azioni.</p></div>
"""), printed=P(35))

s(36, "VLA Architectures: Discrete and Continuous Actions", R("""
<ul>
<li>Il VLM preaddestrato codifica immagine e istruzione in una sequenza di token condivisa.</li>
<li>Una <b>testa a token d'azione</b> prevede un token d'azione alla volta.</li>
<li>Una <b>testa continua</b> prevede azioni reali con regressione, diffusione o flow matching.</li>
</ul>
<p>Figura (Kawaharazuka et al., 2025): a sinistra VLM backbone + token d'azione discreto, come in RT-2 e OpenVLA; a destra VLM backbone + testa di diffusione o flow matching, come in π<sub>0</sub>.</p>
"""), printed=P(36))

s(37, "Action Prediction Methods", R("""
<table>
<tr><th>Metodo</th><th>Uscita</th><th>Obiettivo</th></tr>
<tr><td>Regressione</td><td>azione continua</td><td>MSE (ℒ<sub>MSE</sub>)</td></tr>
<tr><td>Autoregressivo</td><td>token d'azione discreti</td><td>cross-entropy (ℒ<sub>AR</sub>)</td></tr>
<tr><td>Diffusione</td><td>chunk continuo</td><td>loss di denoising (ℒ<sub>DP</sub>)</td></tr>
<tr><td>Flow matching</td><td>chunk continuo</td><td>regressione della velocità (ℒ<sub>FM</sub>)</td></tr>
</table>
<div class="box k"><b>Da saper fare</b><p>Per ognuna delle quattro righe saper dire: cosa esce dalla rete, quale loss, e se gestisce azioni multimodali. La regressione no (media); l'autoregressivo sì, perché la softmax su 256 cestini può avere più picchi; diffusione e flow matching sì, perché campionano da una distribuzione.</p></div>
"""), printed=P(37))

s(38, "RT-2: Action Tokenization", R("""
<ul>
<li>Si parte da un VLM preaddestrato.</li>
<li>Ogni componente dell'azione diventa un <b>token discreto</b>.</li>
<li>Si fa <b>co-fine-tuning</b> su traiettorie robotiche ed esempi visivo-linguistici del web.</li>
<li>I token previsti si decodificano in comandi.</li>
<li>Modello più grande: <b>55 miliardi</b> di parametri (backbone PaLI-X), <b>1–3 Hz</b>.</li>
</ul>
<p>Figura (Brohan et al., 2023): a sinistra dati di VQA dal web («What is happening in the image?» → «A grey donkey walks down the street») e dati robotici («What should the robot do to &lt;task&gt;?» → «132 114 128 5 25 156»); al centro RT-2 (ViT + modello linguistico); la stringa di numeri viene detokenizzata in ΔTranslation = [0,1, −0,2, 0] e ΔRotation = [10°, 25°, −7°]; a destra il robot in ciclo chiuso.</p>
"""), printed=P(38))

s(39, "Discretizing Continuous Actions", R("""
<p>Per una componente a ∈ [a<sub>min</sub>, a<sub>max</sub>] si quantizza in B cestini:</p>
<span class="f">b = clip(⌊B (a − a<sub>min</sub>)/(a<sub>max</sub> − a<sub>min</sub>)⌋, 0, B − 1)</span>
<ul>
<li>Ogni dimensione diventa un intero b ∈ {0, …, B − 1}; <b>B = 256</b> in RT-2 e OpenVLA.</li>
<li>In OpenVLA a<sub>min</sub>, a<sub>max</sub> sono il 1° e il 99° percentile delle azioni di training (così pochi valori estremi non sprecano cestini).</li>
<li>I token si serializzano e si prevedono in modo autoregressivo; ogni token si decodifica in un valore continuo rappresentativo (per esempio il centro del cestino).</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>a<sub>min</sub> = −0,1 m, a<sub>max</sub> = 0,1 m, B = 256, a = 0,03: (0,03 + 0,1)/0,2 = 0,65, × 256 = 166,4, quindi b = 166. Larghezza di un cestino 0,2/256 ≈ 0,78 mm: l'errore massimo di quantizzazione è circa 0,4 mm (metà cestino). Se a = 0,15 (oltre a<sub>max</sub>) il clip dà 255.</p></div>
"""), printed=P(39))

s(40, "Autoregressive Action Prediction", R("""
<ul>
<li>Dati i token dell'immagine, dell'istruzione e i token d'azione già prodotti, si prevede il prossimo token d'azione.</li>
<li>Vale la solita cross-entropy dei modelli linguistici.</li>
</ul>
<span class="f">ℒ<sub>AR</sub> = −∑<sub>j=1</sub><sup>d<sub>a</sub></sup> log p<sub>θ</sub>(b<sub>j</sub> | b<sub>&lt;j</sub>, I, ℓ)</span>
<p>b<sub>j</sub>: token della dimensione j dell'azione; I: token dell'immagine. La probabilità dell'azione intera si fattorizza come prodotto delle condizionate, dimensione per dimensione.</p>
<div class="box b"><b>Dal libro · {C26}, § 26.10 e {C32}, § 32.7</b><p>È il modello autoregressivo del capitolo 32 con l'attenzione causale del 26: ogni token guarda solo i precedenti. Per le azioni significa che Δy viene scelto sapendo già quale Δx è stato scelto, e questo permette di rappresentare correlazioni fra dimensioni.</p></div>
"""), printed=P(40))

s(41, "RT-2: Co-Fine-Tuning", R("""
<ul>
<li><b>Dati visivo-linguistici</b>: immagine + domanda → token di testo.</li>
<li><b>Dimostrazioni robotiche</b>: immagine + istruzione → token d'azione.</li>
<li>Entrambi si usano nel fine-tuning, in una sola loss pesata:</li>
</ul>
<span class="f">ℒ = λ<sub>robot</sub> ℒ<sub>robot</sub> + λ<sub>web</sub> ℒ<sub>web</sub></span>
<p>Perché mescolare: se si rifinisse solo sui dati robotici il modello dimenticherebbe ciò che sapeva del mondo (oggetti, concetti, lingue), che è proprio ciò che lo fa generalizzare.</p>
<div class="box b"><b>Dal libro · {C37}, § 37.3.1</b><p>Il libro discute il rischio di dimenticare la conoscenza preaddestrata quando si rifinisce su un compito nuovo. Il co-fine-tuning è un rimedio diverso dal congelare pesi: si continua ad allenare anche sul compito vecchio, in modo da non spostarsi troppo.</p></div>
"""), printed=P(41))

s(42, "RT-2: Generalization Examples", R("""
<ul>
<li>Le istruzioni possono indicare gli oggetti per proprietà, categoria o relazione semantica («move banana to the sum of two plus one», «pick land animal», «move banana to Germany»).</li>
<li>La conoscenza del preaddestramento visivo-linguistico aiuta a trovare l'oggetto giusto.</li>
<li>RT-2 migliora molto su compiti e condizioni non viste, mantenendo le prestazioni su quelle viste.</li>
</ul>
<table>
<tr><th>Modello</th><th>Visti</th><th>Non visti</th></tr>
<tr><td>RT-1</td><td>92%</td><td>32%</td></tr>
<tr><td>RT-2-PaLI-X (55B)</td><td>91%</td><td>62%</td></tr>
<tr><td>RT-2-PaLM-E (12B)</td><td>93%</td><td>62%</td></tr>
</table>
<p>«Non visti» è la media su oggetti, sfondi e ambienti nuovi (Brohan et al., 2023, Tabella 4). Il guadagno è tutto sulla generalizzazione: sui visti i tre modelli sono equivalenti.</p>
"""), printed=P(42))

s(43, "OpenVLA Architecture", R("""
<ul>
<li>Encoder visivi preaddestrati + backbone linguistico preaddestrato.</li>
<li>Le feature visive vengono proiettate nello spazio dei token del modello linguistico.</li>
<li>Fine-tuning per produrre token d'azione in modo autoregressivo.</li>
<li>OpenVLA: <b>7B</b> parametri, feature <b>SigLIP e DINOv2</b> concatenate, backbone <b>Llama 2</b>, addestramento su circa <b>970 mila traiettorie</b> di Open X-Embodiment.</li>
</ul>
<p>Figura (Kim et al., 2024): ① immagine in DINOv2 e SigLIP, ② proiettore MLP verso i token di Llama, ③ Llama 2 7B legge anche «What should the robot do to {task}? A:» e produce token che l'Action De-Tokenizer trasforma in un'azione a 7 dimensioni (Δx, Δθ, ΔGrip).</p>
<div class="box x"><b>Approfondimento</b><p>Perché due encoder: SigLIP è addestrato con testo, quindi sa «cosa» c'è; DINOv2 è autosupervisionato (<a href="#L22">L22</a>) e conserva meglio la geometria fine, cioè «dove» e «come è fatto». Al robot servono entrambe le cose.</p></div>
"""), printed=P(43))

s(44, "OpenVLA: Training and Fine-Tuning", R("""
<p><b>Obiettivo</b>: discretizzare ogni dimensione dell'azione dimostrata, trattarla come token e prevederla in modo autoregressivo:</p>
<span class="f">ℒ<sub>action</sub> = −∑<sub>j=1</sub><sup>d<sub>a</sub></sup> log p<sub>θ</sub>(b<sub>j</sub> | b<sub>&lt;j</sub>, I, ℓ)</span>
<p><b>Fine-tuning</b> su dimostrazioni nuove:</p>
<ul>
<li><b>completo</b>: si aggiornano tutti i parametri;</li>
<li><b>LoRA</b> (<a href="#L25">L25</a>): aggiornamenti a basso rango delle matrici preaddestrate. OpenVLA riporta prestazioni comparabili addestrando circa l'<b>1,4%</b> dei parametri.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>1,4% di 7 miliardi sono circa 100 milioni di parametri addestrati. Con Adam (16 byte per parametro addestrato, L25) lo stato di ottimizzazione scende da circa 112 GB a circa 1,6 GB: è ciò che rende il fine-tuning possibile su una sola GPU.</p></div>
"""), printed=P(44))

s(45, "Discrete Actions: Advantages and Limits", R("""
<ul>
<li><b>Pregi</b>: si riusano la decodifica autoregressiva, la cross-entropy e i backbone VLM così come sono.</li>
<li><b>Limiti</b>: risoluzione della discretizzazione, lunghezza della sequenza di token, costo dell'inferenza.</li>
<li>Esempio: OpenVLA genera 7 token, uno per dimensione, e ognuno richiede un passaggio in avanti del backbone da 7B, per <b>una sola azione</b>.</li>
<li>Concretamente, RT-2 da 55B va a 1–3 Hz, contro circa 5 Hz della versione da 5B.</li>
<li>Una seconda famiglia genera direttamente azioni continue.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Confronto di costo: chunk di 50 azioni a 7 dimensioni = 350 token, cioè 350 passaggi sequenziali del backbone per un chunk. Con il flow matching di π<sub>0</sub> (parte 4) il chunk intero esce da 10 passi dell'action expert, e il backbone si esegue una volta sola.</p></div>
"""), printed=P(45))

# ===================== PARTE 4 =====================

s(46, "Flow Matching for Action Generation", R("""<p>Divisoria: generare chunk continui con il flow matching (π<sub>0</sub>).</p>"""),
  kind='div', sec=("l29-flow", "Parte 4 · Flow matching per le azioni", "slide 46–52"), printed='')

s(47, "π0 Architecture", R("""
<ul>
<li>VLM <b>PaliGemma</b> preaddestrato (3B) per immagini e istruzioni.</li>
<li>Un <b>action expert</b> da <b>300M</b> parametri genera chunk continui con il flow matching.</li>
<li>L'action expert è un transformer che prevede la velocità del flusso di un chunk rumoroso, condizionato dalle feature del VLM e dalle misure del robot.</li>
<li>Training su dimostrazioni di più piattaforme.</li>
<li>Orizzonte <b>H = 50</b> azioni; frequenza di controllo fino a <b>50 Hz</b>.</li>
</ul>
<p>Figura (Black et al., 2024): a sinistra i dati (dataset π, Internet pre-training, OXE); al centro il VLM (SigLIP 400M + Gemma 2.6B) che legge tre immagini e «fold shirt»; a destra l'action expert che riceve lo stato q<sub>t</sub> e il rumore e produce a<sub>t</sub> … a<sub>t+H−1</sub>; all'estremo destro i robot (manipolatori a uno o due bracci, mobili).</p>
"""), printed=P(47))

s(48, "Flow Matching for Action Generation", R("""
<p>Un chunk dimostrato A ∈ ℝ<sup>H×d<sub>a</sub></sup> e del rumore ε ∼ 𝒩(0, I) della stessa forma. Interpolazione lineare:</p>
<span class="f">A<sup>τ</sup> = (1 − τ) A + τ ε,   τ ∈ [0, 1]</span>
<p>A<sup>0</sup> = A (azioni), A<sup>1</sup> = ε (rumore). Derivando rispetto a τ si ottiene la <b>velocità bersaglio</b>:</p>
<span class="f">v* = dA<sup>τ</sup>/dτ = ε − A</span>
<ul>
<li>La velocità ha la stessa forma del chunk (50 × d<sub>a</sub> in π<sub>0</sub>).</li>
<li>Descrive come evolve il chunk <b>nel processo generativo</b>, non la velocità fisica del robot.</li>
<li>Convenzione della slide: τ = 0 dati, τ = 1 rumore.</li>
</ul>
<div class="box x"><b>Approfondimento</b><p>La convenzione su quale estremo sia il rumore cambia da articolo ad articolo (e quindi cambia il segno della velocità). Quello che conta è la coerenza: se v* = ε − A punta verso il rumore, per generare si va a ritroso da τ = 1 a τ = 0 sottraendo la velocità (slide 50).</p></div>
"""), printed=P(48))

s(49, "Flow-Matching Training Objective", R("""
<p><b>Procedura di training</b>:</p>
<ol>
<li>prendere un chunk dimostrato A con osservazione o e istruzione ℓ;</li>
<li>campionare rumore ε e un tempo τ;</li>
<li>costruire A<sup>τ</sup> = (1 − τ)A + τε;</li>
<li>addestrare la rete a prevedere la velocità ε − A.</li>
</ol>
<span class="f">ℒ<sub>FM</sub> = 𝔼[‖v<sub>θ</sub>(A<sup>τ</sup>, τ, o, ℓ) − (ε − A)‖<sub>2</sub><sup>2</sup>]</span>
<p>Ingressi della rete: chunk rumoroso, tempo, osservazione, istruzione. Uscita: la velocità prevista.</p>
<div class="box k"><b>Da saper fare</b><p>Esempio a una dimensione: A = 2, ε = −1, τ = 0,25. A<sup>τ</sup> = 0,75 · 2 + 0,25 · (−1) = 1,25; il bersaglio è ε − A = −3. È lo stesso per ogni τ: lungo la retta da A a ε la velocità è costante. Il compito della rete è indovinarla vedendo solo A<sup>τ</sup>, τ e la condizione.</p></div>
"""), printed=P(49))

s(50, "Sampling Continuous Actions with a Flow", R("""
<ul>
<li>Inizializzare A<sup>1</sup> ∼ 𝒩(0, I).</li>
<li>Integrare il campo di velocità appreso da τ = 1 a τ = 0: dA<sup>τ</sup>/dτ = v<sub>θ</sub>(A<sup>τ</sup>, τ, o, ℓ).</li>
<li>Eseguire solo una parte del chunk, riosservare, ripianificare.</li>
<li>π<sub>0</sub> usa <b>10 passi di Eulero</b> per chunk.</li>
</ul>
<p>Un passo di Eulero del primo ordine:</p>
<span class="f">A<sup>τ−Δτ</sup> ≈ A<sup>τ</sup> − Δτ · v<sub>θ</sub>(A<sup>τ</sup>, τ, o, ℓ)</span>
<div class="box k"><b>Da saper fare</b><p>Con l'esempio della scheda precedente e una rete perfetta (v = −3 ovunque sulla retta): A<sup>1</sup> = −1, Δτ = 0,1. Ogni passo fa A ← A − 0,1 · (−3) = A + 0,3; dopo 10 passi −1 + 3 = 2 = A. Con una velocità costante Eulero è esatto; con un campo curvo servirebbero più passi.</p></div>
<div class="box b"><b>Dal libro · Prince, cap. 18</b><p>Prince tratta i modelli di diffusione (cap. 18) ma non il flow matching. L'idea di integrare un'equazione differenziale con passi discreti è la stessa dell'interpretazione deterministica di DDIM (§ 18.6.2): un campo di direzioni, seguito a piccoli passi dal rumore ai dati.</p></div>
"""), printed=P(50))

s(51, "Diffusion Policy and π0", R("""
<table>
<tr><th></th><th>Diffusion Policy</th><th>π<sub>0</sub></th></tr>
<tr><td>Condizionamento</td><td>osservazioni visive e stato</td><td>immagini, linguaggio e stato</td></tr>
<tr><td>Architettura</td><td>U-Net condizionale o transformer</td><td>VLM preaddestrato + action expert</td></tr>
<tr><td>Uscita</td><td>chunk continuo</td><td>chunk continuo</td></tr>
<tr><td>Obiettivo</td><td>previsione del rumore</td><td>previsione della velocità</td></tr>
<tr><td>Inferenza</td><td>diffusione inversa</td><td>integrazione di un'ODE</td></tr>
<tr><td>Dati</td><td>dimostrazioni del compito</td><td>dimostrazioni su larga scala</td></tr>
</table>
<p>Stessa uscita (chunk continuo), stessa idea (trasformare rumore in azioni), differenze nel bersaglio, nel campionatore e soprattutto nella scala: π<sub>0</sub> eredita linguaggio e conoscenza da un VLM.</p>
"""), printed=P(51))

s(52, "Fine-Tuning VLA Models", R("""
<ul>
<li>Adattare un VLA preaddestrato a un compito o a un robot nuovo.</li>
<li>Raccogliere dimostrazioni del compito bersaglio.</li>
<li>Rifinire con fine-tuning completo o con metodi efficienti come LoRA.</li>
</ul>
<span class="f">θ* = arg min<sub>θ</sub> 𝔼<sub>(o, ℓ, a)∼𝒟<sub>new</sub></sub>[−log π<sub>θ</sub>(a | o, ℓ)]</span>
<p>La formula vale per le politiche con verosimiglianza esplicita (regressione gaussiana, token). Le politiche a diffusione o a flusso usano la propria loss (ℒ<sub>DP</sub>, ℒ<sub>FM</sub>) sugli stessi dati nuovi.</p>
"""), printed=P(52))

# ===================== PARTE 5 =====================

s(53, "Evaluation and Generalization", R("""<p>Divisoria: come si misura se una politica funziona davvero.</p>"""),
  kind='div', sec=("l29-eval", "Parte 5 · Valutazione e generalizzazione", "slide 53–58"), printed='')

s(54, "Evaluating Robot Policies", R("""
<p>Il successo si misura su prove ripetute:</p>
<span class="f">SR̂ = (1/N) ∑<sub>i=1</sub><sup>N</sup> 1[compito completato nella prova i]</span>
<ul>
<li>Separare oggetti, scene, istruzioni e robot <b>visti e non visti</b>.</li>
<li>Valutare la robustezza a perturbazioni e cambi di punto di vista.</li>
<li>Riportare numero di prove, fallimenti di esecuzione, latenza.</li>
<li>L'errore di previsione delle azioni da solo <b>non misura</b> il successo a ciclo chiuso.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Con N = 20 prove e 14 successi SR̂ = 0,7, ma l'errore standard è √(0,7 · 0,3/20) ≈ 0,10: due metodi a 0,70 e 0,80 su 20 prove non sono distinguibili. Per questo si chiede di riportare N.</p></div>
"""), printed=P(54))

s(55, "Simulation Benchmarks and Real-World Trials", R("""
<ul>
<li>La simulazione dà compiti ripetibili e perturbazioni controllate.</li>
<li>Le prove reali mostrano errori di calibrazione, dinamica dei contatti, fallimenti di percezione.</li>
<li>Un buon risultato in simulazione <b>non garantisce</b> il trasferimento al reale (sim-to-real, <a href="#L30">L30</a>).</li>
<li>Si confrontano metodi sugli stessi compiti e con lo stesso protocollo.</li>
</ul>
<p>Figura: il benchmark <b>LIBERO</b> (Liu et al., 2023) con quattro suite: LIBERO-Object (layout diversi, stessi oggetti), LIBERO-Spatial (oggetti diversi, stesso layout), LIBERO-Goal (obiettivi diversi, stessi oggetti e layout), LIBERO-100 (oggetti, layout e sfondi vari); al centro la generazione procedurale dei compiti. Le icone distinguono conoscenza dichiarativa (cosa) e procedurale (come).</p>
"""), printed=P(55))

s(56, "Limitations of VLA Models", R("""
<ul>
<li>Manipolazione <b>di precisione</b>, come inserire un perno in un foro.</li>
<li><b>Compiti lunghi</b> in cui un errore iniziale compromette il resto.</li>
<li>Afferrare oggetti mai visti o lavorare in ambienti nuovi.</li>
<li>Latenza del controllo, sicurezza, calibrazione specifica del robot.</li>
<li>Stimare profondità e geometria 3D da poche viste.</li>
</ul>
<p>Collegamenti: il secondo punto è l'errore che si accumula (slide 26); l'ultimo è la stima di profondità e geometria multivista delle lezioni <a href="#L13">L13</a> e <a href="#L30">L30</a>.</p>
"""), printed=P(56))

s(57, "Summary of Robot Policy Architectures", R("""
<table>
<tr><th>Modello</th><th>Architettura</th><th>Azioni</th><th>Metodo</th></tr>
<tr><td>Levine et al. (2016)</td><td>CNN</td><td>coppie motrici</td><td>regressione</td></tr>
<tr><td>Diffusion Policy (2023)</td><td>U-Net / transformer</td><td>chunk continuo</td><td>diffusione</td></tr>
<tr><td>RT-2 (2023)</td><td>VLM preaddestrato</td><td>token discreti</td><td>autoregressivo</td></tr>
<tr><td>OpenVLA (2024)</td><td>VLM preaddestrato</td><td>token discreti</td><td>autoregressivo</td></tr>
<tr><td>π<sub>0</sub> (2024)</td><td>VLM + action expert</td><td>chunk continuo</td><td>flow matching</td></tr>
</table>
<p>Da saper ricostruire a memoria: è la tabella che riassume l'intera lezione.</p>
"""), printed=P(57))

s(58, "References", R("""
<p>Gli articoli citati, con le pagine dei progetti: Levine et al. 2016 (JMLR); Diffusion Policy (diffusion-policy.cs.columbia.edu); RT-2 (robotics-transformer2.github.io); OpenVLA (openvla.github.io); π<sub>0</sub> (physicalintelligence.company); Open X-Embodiment 2023; LIBERO 2023; Lei et al. 2026 (Primary-Fine Decoupling, ICLR 2026); Kawaharazuka et al. 2025 (rassegna sui VLA, IEEE Access); Du et al. 2023 (UniPi, NeurIPS).</p>
"""), printed=P(58))
