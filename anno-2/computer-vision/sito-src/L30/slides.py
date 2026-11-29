VB = 'https://visionbook.mit.edu/'
def L(slug, txt): return f'<a href="{VB}{slug}" target="_blank">{txt}</a>'
LK = {
 '{C35}': L('bias_and_shift.html', 'cap. 35'),
 '{C36}': L('data_augmentation.html', 'cap. 36'),
 '{C37}': L('transfer_learning.html', 'cap. 37'),
 '{C5}': L('imaging.html', 'cap. 5'),
 '{C16}': L('image_processing_fourier.html', 'cap. 16'),
 '{C30}': L('representation_learning.html', 'cap. 30'),
 '{C39}': L('imaging_geometry.html', 'cap. 39'),
 '{C40}': L('3d_scene_understanding_stereo.html', 'cap. 40'),
 '{C43}': L('3d_learning.html', 'cap. 43'),
 '{C44}': L('multiview.html', 'cap. 44'),
 '{C45}': L('nerf.html', 'cap. 45'),
 '{C48}': L('optical_flow.html', 'cap. 48'),
 '{C32}': L('generative_models.html', 'cap. 32'),
}
def P(n): return f' <em>· pag. {n}/61</em>'
def R(t):
    for k, v in LK.items(): t = t.replace(k, v)
    return t

# ===================== INTRODUZIONE =====================

s(1, "Synthetic Data and Domain Adaptation: copertina", R("""
<p>Lezione del 25 novembre 2026, di <b>Donald Shenaj</b>. Il giorno dopo la <a href="#L29">L29</a> sui robot, che finiva proprio sul problema del passaggio dalla simulazione al reale. Tema: addestrare con <b>dati sintetici</b> (generati al computer) e ridurre la differenza fra quei dati e il mondo vero (<b>domain adaptation</b>).</p>
<p>Il PDF ha 61 pagine; il footer stampa «n / 61» con n = pagina del PDF, copertina compresa. Le divisorie (3, 10, 26, 35, 46) non hanno footer. La pag. 61 è la panoramica delle miniature.</p>
<p><b>Nota sul PDF</b>: alcune pagine contengono testo nascosto rimasto da una versione precedente delle slide (si vede solo copiando il testo, non a schermo). Le schede descrivono ciò che si vede.</p>
<div class="box k"><b>Il filo della lezione in una frase</b><p>Un renderer o un generatore danno immagini con etichette perfette e gratis, ma quelle immagini non sono identiche a quelle vere: il <b>domain gap</b> si riduce rendendo i dati più vari (randomization), allineando sorgente e bersaglio (Fourier, avversario) o insegnando al modello sui dati veri non etichettati con pseudo-etichette (self-training), ed è così che sono addestrati i foundation model geometrici di oggi.</p></div>
"""), sec=("l30-intro", "Introduzione", "slide 1–2"), printed=P(1))

s(2, "Lecture Outline", R("""
<ol>
<li><b>Synthetic Data Fundamentals</b>: apprendimento supervisionato con dati reali e sintetici, GTA5, preaddestramento contro supervisione del compito, domain gap. Slide 3–9.</li>
<li><b>Procedural Generation and Rendering</b>: frattali e contorni per il preaddestramento, federated learning, rendering, domain randomization, immagini da modelli di diffusione. Slide 10–25.</li>
<li><b>Synthetic Supervision for Visual Tasks</b>: segmentazione, guida autonoma, stereo, flusso ottico, LiDAR, dati multimodali. Slide 26–34.</li>
<li><b>Domain Adaptation</b>: impostazioni, Fourier DA, allineamento avversario, self-training, mean teacher, nuvole di punti, adattamento senza sorgente e al test, valutazione. Slide 35–45.</li>
<li><b>Synthetic Data and Foundation Models</b>: mappe di profondità e di punti, Depth Anything V2, FoundationStereo, VGGT, SAM. Slide 46–61.</li>
</ol>
"""), printed=P(2))

# ===================== PARTE 1 =====================

s(3, "Synthetic Data Fundamentals", R("""<p>Divisoria della prima parte: perché usare dati sintetici e qual è il prezzo.</p>"""),
  kind='div', sec=("l30-fond", "Parte 1 · Fondamenti dei dati sintetici", "slide 3–9"), printed='')

s(4, "Supervised Learning with Real Data", R("""
<p>Il punto di partenza: imparare una funzione di previsione da osservazioni annotate.</p>
<span class="f">𝒟<sub>real</sub> = {(x<sub>i</sub>, y<sub>i</sub>)}<sub>i=1</sub><sup>N</sup>,   θ* = arg min<sub>θ</sub> (1/N) ∑<sub>i</sub> ℒ(f<sub>θ</sub>(x<sub>i</sub>), y<sub>i</sub>)</span>
<ul>
<li>x<sub>i</sub> immagine, y<sub>i</sub> annotazione, f<sub>θ</sub> modello, ℒ loss del compito.</li>
<li>Le immagini vengono da camere o altri sensori; le annotazioni dipendono dal compito: classi, maschere, profondità, corrispondenze.</li>
<li>Acquisire e annotare costa, soprattutto per i compiti <b>densi e geometrici</b>: nessuno può etichettare a mano la profondità esatta di ogni pixel o il flusso ottico.</li>
</ul>
"""), printed=P(4))

s(5, "Supervised Learning with Synthetic Data", R("""
<p>Idea: generare osservazioni <b>e</b> annotazioni con un modello computazionale.</p>
<span class="f">z<sub>i</sub> ∼ p(z),   (x<sub>i</sub>, y<sub>i</sub>) = 𝒢(z<sub>i</sub>),   𝒟<sub>syn</sub> = {(x<sub>i</sub>, y<sub>i</sub>)}<sub>i=1</sub><sup>N</sup></span>
<ul>
<li>p(z): distribuzione da cui si campionano i <b>parametri di generazione</b> z (geometria degli oggetti, posa della camera, illuminazione);</li>
<li>𝒢: generatore procedurale, renderer o modello generativo appreso;</li>
<li>y: annotazione data dal generatore stesso (che «sa» cosa ha disegnato) o da una procedura separata.</li>
</ul>
<p>L'obiettivo di apprendimento <b>non cambia</b>: si minimizza la stessa loss, solo su dati diversi.</p>
<div class="box b"><b>Dal libro · {C37}, § 37.7</b><p>Il libro dice che i dati generati non sono solo una copia economica di quelli veri: possono essere <i>di più</i> (se ne campionano quanti se ne vuole) e <i>migliori</i>, perché vengono con la procedura che li ha prodotti, e quella procedura si può manipolare (per esempio mettere le mucche sulla spiaggia se nei dati non ci sono mai).</p></div>
"""), printed=P(5))

s(6, "Examples of Synthetic Data", R("""
<p>La figura (Richter et al., ECCV 2016, «Playing for Data») mostra tre fotogrammi di città presi dal videogioco <b>Grand Theft Auto V</b> (a sinistra) e le loro mappe semantiche (a destra): strada viola, auto blu, vegetazione verde, cielo azzurro.</p>
<p>Immagini urbane sintetiche con annotazioni semantiche per pixel: il dataset che ne è nato si chiama <b>GTA5</b> ed è il classico dominio sorgente per la segmentazione stradale.</p>
<div class="box x"><b>Approfondimento</b><p>Dalla pagina del dataset: 24 966 fotogrammi etichettati densamente. Annotare a mano un'immagine del livello di Cityscapes richiede circa un'ora e mezza; qui l'etichettatura è semiautomatica (slide 7).</p></div>
"""), printed=P(6))

s(7, "GTA5: Ground-Truth Annotation", R("""
<p>GTA5 è un gioco commerciale <b>senza codice sorgente</b> né accesso alla rappresentazione della scena. Come si ottengono le etichette?</p>
<ul>
<li>Si <b>intercettano i comandi di rendering</b> fra il motore del gioco e Direct3D (la libreria grafica).</li>
<li>Si estraggono mesh (geometria), texture (superfici) e shader (programmi grafici).</li>
<li>Si identificano le stesse risorse fra fotogrammi con un <b>hash del contenuto</b>.</li>
<li>Si suddivide l'immagine per risorse condivise, si annotano le regioni e si propagano le etichette agli altri fotogrammi.</li>
</ul>
<span class="f">(u, v) ⟼ (h<sub>mesh</sub>, h<sub>texture</sub>, h<sub>shader</sub>) ⟼ Y(u, v)</span>
<p>Ogni pixel (u, v) viene associato alla terna di risorse che l'ha disegnato; un umano etichetta una volta la terna («questa mesh con questa texture è un'auto») e l'etichetta vale ovunque ricompaia.</p>
"""), printed=P(7))

s(8, "Pretraining and Task Supervision", R("""
<p>Due usi diversi dei dati sintetici.</p>
<p><b>Preaddestramento sintetico</b>: imparare una rappresentazione su categorie generate, poi adattarla al compito vero.</p>
<span class="f">R<sub>syn</sub>(θ) = (1/N) ∑<sub>i</sub> ℒ(f<sub>θ</sub>(x<sub>i</sub>), y<sub>i</sub>),   θ<sub>0</sub> = arg min<sub>θ</sub> R<sub>syn</sub>(θ),   θ* = FineTune(θ<sub>0</sub>, 𝒟<sub>real</sub>)</span>
<p>R<sub>syn</sub> è il rischio empirico (loss media) sui dati sintetici; θ<sub>0</sub> i parametri preaddestrati, θ* quelli rifiniti. Le categorie sintetiche possono non avere niente a che fare con quelle del compito (frattali, slide 11–19).</p>
<p><b>Supervisione sintetica del compito</b>: si generano etichette per il compito stesso (segmentazione, stereo); sintetico e reale condividono lo spazio delle etichette (slide 27–34).</p>
"""), printed=P(8))

s(9, "The Synthetic-to-Real Domain Gap", R("""
<p>La figura (Hoffman et al., 2018, CyCADA) ha due righe. In alto: un'immagine di GTA5 (sorgente), la stessa immagine adattata allo stile del bersaglio, e un'immagine vera di Cityscapes (bersaglio): l'adattata ha i colori spenti e la luce di Cityscapes. In basso lo stesso per le cifre: SVHN (numeri civici fotografati) adattate allo stile di MNIST (cifre bianche su nero).</p>
<p>Immagini sintetiche e reali possono differire per <b>texture, illuminazione, composizione della scena</b>. Un modello addestrato solo sulla sorgente rende molto peggio sul bersaglio di uno adattato, anche senza etichette del bersaglio.</p>
<div class="box b"><b>Dal libro · {C35}, § 35.1–35.2</b><p>Il libro apre il capitolo con un esempio vissuto dagli autori: un colorizzatore addestrato su ImageNet funzionava benissimo sulle foto di test e malissimo sulle foto storiche caricate su Reddit, perché ImageNet ha soprattutto foto digitali di animali. Il § 35.2 formalizza: se i dati di test vengono da un'altra regione dello spazio, l'errore di generalizzazione può essere grande quanto si vuole. Il domain gap sintetico-reale è un caso particolare.</p></div>
"""), printed=P(9))

# ===================== PARTE 2 =====================

s(10, "Procedural Generation and Rendering", R("""<p>Divisoria: dati generati da formule (frattali, contorni) e da un renderer 3D.</p>"""),
  kind='div', sec=("l30-proc", "Parte 2 · Generazione procedurale e rendering", "slide 10–25"), printed='')

s(11, "Iterated Function Systems", R("""
<p>Un <b>sistema di funzioni iterate</b> (IFS) è un insieme di mappe affini T<sub>k</sub> con probabilità p<sub>k</sub>:</p>
<span class="f">T<sub>k</sub>(x) = A<sub>k</sub>x + b<sub>k</sub>,   A<sub>k</sub> ∈ ℝ<sup>2×2</sup>, b<sub>k</sub> ∈ ℝ<sup>2</sup></span>
<span class="f">k<sub>t</sub> ∼ Categorical(p<sub>1</sub>, …, p<sub>K</sub>),   x<sub>t+1</sub> = T<sub>k<sub>t</sub></sub>(x<sub>t</sub>)</span>
<ul>
<li>A<sub>k</sub>: trasformazione lineare; b<sub>k</sub>: traslazione; K: numero di mappe.</li>
<li>A ogni passo si sceglie a caso una mappa e la si applica al punto corrente.</li>
<li>Una mappa <b>contrattiva</b> riduce le distanze fra punti. Se tutte lo sono, l'iterazione casuale finisce sull'<b>attrattore</b> dell'IFS (un frattale), e i punti visitati lo campionano. Si rasterizzano i punti per avere un'immagine.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Il triangolo di Sierpinski: tre mappe T<sub>k</sub>(x) = ½x + b<sub>k</sub> con b<sub>k</sub> = metà dei tre vertici, probabilità ⅓ ciascuna. Ogni mappa dimezza le distanze (contrattiva), e dopo poche decine di passi il punto cade sempre sul triangolo. Bastano 6 numeri per mappa (4 di A, 2 di b) per descrivere una forma intera: è quello che rende i frattali comodi come «categorie» sintetiche.</p></div>
"""), printed=P(11))

s(12, "FractalDB", R("""
<p>Kataoka et al. (2020/2022): ogni <b>categoria</b> è un frattale generato da un IFS. I coefficienti θ<sub>c</sub> = {a<sub>i</sub>, b<sub>i</sub>, c<sub>i</sub>, d<sub>i</sub>, e<sub>i</sub>, f<sub>i</sub>} (le 4 entrate di A e le 2 di b per ogni mappa) determinano la forma della categoria c.</p>
<ul>
<li><b>Categoria</b>: una configurazione di parametri dell'IFS.</li>
<li><b>Istanze</b>: perturbazioni dei parametri e trasformazioni di rendering.</li>
<li><b>Compito di preaddestramento</b>: classificare i frattali generati.</li>
</ul>
<p>La figura mostra una griglia di frattali (le classi generate), i parametri di una classe C e la visualizzazione dei filtri del primo strato dopo il preaddestramento: somigliano a rilevatori di bordi e texture, come quelli imparati su immagini vere.</p>
<p>Una CNN preaddestrata così <b>non ha mai visto un'immagine naturale</b>.</p>
"""), printed=P(12))

s(13, "Fractal Pretraining", R("""
<p>Figura (Anderson e Farrell, WACV 2022): lo stesso frattale reso in quattro modi, da sinistra: binario (bianco su nero, l'originale di FractalDB), composto da più patch, colorato, colorato su sfondo con texture.</p>
<ul>
<li>FractalDB originale: silhouette binarie piatte, lontane dalle statistiche delle immagini naturali.</li>
<li><b>Composizione di patch</b>: più istanze in una sola immagine.</li>
<li><b>Colore e texture</b>: colori del primo piano e sfondi variati.</li>
<li>La rappresentazione si valuta rifinendo su immagini reali.</li>
</ul>
<div class="box x"><b>Approfondimento</b><p>Secondo il testo nascosto della slide (e l'articolo), con queste modifiche una rete preaddestrata sui frattali raggiunge fra il 92,7% e il 98,1% dell'accuratezza di una preaddestrata su ImageNet, sui benchmark dell'articolo, senza alcuna immagine reale nel preaddestramento.</p></div>
"""), printed=P(13))

s(14, "Radial Contours", R("""
<p>Un contorno piano descritto dalla sua <b>funzione radiale</b> (distanza dal centro in funzione dell'angolo):</p>
<span class="f">x(φ) = r(φ) cos φ,   y(φ) = r(φ) sin φ,   per esempio r(φ) = r<sub>0</sub> + a cos(kφ), r<sub>0</sub> &gt; |a|</span>
<ul>
<li>φ angolo polare, r<sub>0</sub> raggio medio, a ampiezza, k frequenza angolare intera (numero di «petali»);</li>
<li>la condizione r<sub>0</sub> &gt; |a| garantisce che il raggio resti positivo.</li>
<li><b>RCDB</b> (Radial Contour DataBase) usa contorni generati come categorie di preaddestramento.</li>
</ul>
<p>La figura (Kataoka et al., CVPR 2022) confronta immagini di ImageNet-21k, di ExFractalDB-21k (frattali 3D estesi) e di RCDB-21k (cerchi e corone di contorni). La domanda dell'articolo: per il transfer conta la ricorsione frattale o bastano i contorni?</p>
<div class="box k"><b>Da saper fare</b><p>Con r<sub>0</sub> = 1, a = 0,3, k = 5: il raggio oscilla fra 0,7 e 1,3 cinque volte in un giro, e il contorno è un fiore a 5 petali. Con a = 1,2 il raggio diventerebbe negativo per alcuni angoli (1 − 1,2 &lt; 0) e la curva si attorciglierebbe: per questo r<sub>0</sub> &gt; |a|.</p></div>
"""), printed=P(14))

s(15, "Formula-Driven Pretraining", R("""
<p>La figura mostra griglie di classi e di istanze di FractalDB e di ExFractalDB.</p>
<ul>
<li>Ogni categoria c corrisponde a un insieme di parametri di generazione z<sub>c</sub>.</li>
<li>Si campionano variazioni ε<sub>i</sub> per generare le istanze x<sub>c,i</sub> = 𝒢(z<sub>c</sub>, ε<sub>i</sub>).</li>
<li>Si preaddestra un classificatore a distinguere le categorie generate.</li>
</ul>
<p>È lo stesso schema di un dataset di classificazione, ma ogni classe è una formula: le etichette sono gratuite e il numero di classi si sceglie (21 mila nelle versioni «-21k»).</p>
"""), printed=P(15))

s(16, "Procedural Pretraining: Transfer Performance", R("""
<table>
<tr><th>Preaddestramento</th><th>ImageNet-1k top-1</th></tr>
<tr><td>ImageNet-21k</td><td>81,8%</td></tr>
<tr><td>RCDB-21k</td><td>82,4%</td></tr>
<tr><td>ExFractalDB-21k</td><td>82,7%</td></tr>
</table>
<ul>
<li>L'esperimento rifinisce un <b>Vision Transformer</b> su ImageNet-1k dopo i tre preaddestramenti.</li>
<li>Le categorie procedurali danno un segnale supervisionato <b>senza immagini naturali</b>, e qui battono ImageNet-21k.</li>
<li>Il preaddestramento procedurale insegna bordi, texture, forme; le categorie non devono somigliare a quelle finali.</li>
<li>È utile quando i dati veri non si possono raccogliere, per esempio quando restano sui dispositivi di clienti privati (slide 17).</li>
</ul>
<div class="box x"><b>Approfondimento: come leggere la tabella</b><p>Non è «i frattali bastano al posto delle immagini»: il fine-tuning si fa comunque su ImageNet-1k, cioè 1,28 milioni di immagini vere etichettate. La tabella confronta solo il punto di partenza. Il risultato è comunque notevole: con lo stesso fine-tuning, partire da contorni generati è buono quanto partire da 14 milioni di foto.</p></div>
"""), printed=P(16))

s(17, "Federated Learning", R("""
<p><b>Problema</b>: addestrare un modello condiviso con dati distribuiti su K client (telefoni, ospedali) che non li possono condividere.</p>
<span class="f">𝒟<sub>k</sub> = {(x<sub>ki</sub>, y<sub>ki</sub>)}<sub>i=1</sub><sup>n<sub>k</sub></sup>,   min<sub>θ</sub> ∑<sub>k=1</sub><sup>K</sup> (n<sub>k</sub> / ∑<sub>j</sub> n<sub>j</sub>) R<sub>k</sub>(θ),   R<sub>k</sub>(θ) = (1/n<sub>k</sub>) ∑<sub>i</sub> ℒ(f<sub>θ</sub>(x<sub>ki</sub>), y<sub>ki</sub>)</span>
<p><b>Federated Averaging</b> (FedAvg):</p>
<ol>
<li>il server manda θ<sup>t</sup> ai client selezionati S<sub>t</sub>;</li>
<li>i client ottimizzano in locale, ottenendo θ<sub>k</sub><sup>t+1</sup>;</li>
<li>il server fa la media pesata: θ<sup>t+1</sup> = ∑<sub>k∈S<sub>t</sub></sub> (n<sub>k</sub> / ∑<sub>j∈S<sub>t</sub></sub> n<sub>j</sub>) θ<sub>k</sub><sup>t+1</sup>.</li>
</ol>
<p>I dati restano locali e possono avere distribuzioni molto diverse fra client (<b>non-IID</b>).</p>
<div class="box k"><b>Da saper fare</b><p>Due client con 100 e 300 esempi e parametri locali 2 e 6: θ = 0,25 · 2 + 0,75 · 6 = 5. Il client più grande pesa di più, esattamente come se si mettessero insieme i 400 esempi.</p></div>
"""), printed=P(17))

s(18, "Fractal Pretraining for Federated Learning", R("""
<ul>
<li>Il server genera frattali <b>senza raccogliere immagini dei client</b>.</li>
<li><b>Preaddestramento contrastivo</b>: due istanze della stessa categoria frattale formano una coppia positiva.</li>
<li>I parametri preaddestrati θ<sub>0</sub> inizializzano il federated learning sui dati reali dei client.</li>
</ul>
<span class="f">x<sub>c</sub> = 𝒢(z<sub>c</sub>, ε),   x′<sub>c</sub> = 𝒢(z<sub>c</sub>, ε′),   θ<sub>0</sub> —FedAvg sui dati dei client→ θ*</span>
<p>Chen et al. (ICLR 2023) riportano miglioramenti in classificazione e segmentazione semantica con client eterogenei.</p>
<div class="box b"><b>Dal libro · {C30}, § 30.10</b><p>È l'apprendimento contrastivo della <a href="#L21">L21</a>: avvicinare due viste dello stesso oggetto e allontanare le altre. Qui la «stessa cosa» non è la stessa foto aumentata ma due campioni dello stesso IFS con rumore diverso: il generatore fornisce le coppie positive gratis.</p></div>
"""), printed=P(18))

s(19, "Server-Side Fractal Pretraining", R("""
<p>Il server preaddestra un modello globale sui frattali e ne distribuisce i parametri ai client (figura: generatore IFS, preaddestramento sul server, inizializzazione dei client).</p>
<p><b>Vantaggi</b>:</p>
<ul>
<li>prestazioni migliori a valle;</li>
<li>un'inizializzazione comune può ridurre il <b>client drift</b> (i modelli locali che divergono) con dati non-IID.</li>
</ul>
<p><b>Proprietà dei dati frattali</b>: etichette derivate dai parametri dell'IFS, nessuna annotazione manuale né immagine dei client, categorie indipendenti dalle classi a valle.</p>
"""), printed=P(19))

s(20, "Scene Representation", R("""
<p><b>Rendering</b>: generare un'immagine da una descrizione 3D della scena e da una camera.</p>
<span class="f">I = ℛ(𝒮, C, L, μ),   C = (K, R, t)</span>
<ul>
<li>𝒮: geometria e identità degli oggetti;</li>
<li>C: camera, con K matrice intrinseca, R rotazione, t traslazione (<a href="#L11">L11</a>);</li>
<li>L: sorgenti di luce e illuminazione; μ: materiali e riflettanza;</li>
<li>ℛ: operatore di rendering, I: immagine prodotta.</li>
</ul>
<p>È la formazione dell'immagine della <a href="#L2">L2</a> fatta al contrario e al computer: conoscendo tutto della scena si calcola l'immagine.</p>
"""), printed=P(20))

s(21, "Rendering and Image Formation", R("""
<p>L'<b>equazione del rendering</b> (Kajiya, 1986):</p>
<span class="f">L<sub>o</sub>(x, ω<sub>o</sub>) = L<sub>e</sub>(x, ω<sub>o</sub>) + ∫<sub>Ω<sup>+</sup></sub> f<sub>r</sub>(x, ω<sub>i</sub>, ω<sub>o</sub>) L<sub>i</sub>(x, ω<sub>i</sub>) (n<sup>⊤</sup>ω<sub>i</sub>) dω<sub>i</sub></span>
<ul>
<li>L<sub>o</sub>: radianza uscente dal punto x nella direzione ω<sub>o</sub>; L<sub>e</sub>: radianza emessa (se x è una sorgente);</li>
<li>L<sub>i</sub>: radianza in arrivo dalla direzione ω<sub>i</sub>; f<sub>r</sub>: <b>BRDF</b>, quanta luce che arriva da ω<sub>i</sub> esce verso ω<sub>o</sub>;</li>
<li>n: normale; Ω<sup>+</sup>: emisfero delle direzioni in arrivo; n<sup>⊤</sup>ω<sub>i</sub> = cos dell'angolo d'incidenza.</li>
</ul>
<p>A parole: la luce uscente è quella emessa più la somma su tutte le direzioni di quella in arrivo, filtrata dal materiale e attenuata dal coseno. Poiché L<sub>i</sub> è a sua volta la luce uscente da altri punti, l'equazione descrive i rimbalzi multipli (ombre, riflessi).</p>
<div class="box b"><b>Dal libro · {C5}, § 5.2 e {C45}, § 45.6</b><p>Il cap. 5 introduce la BRDF e il caso più semplice, la superficie lambertiana, che riflette la stessa quantità in tutte le direzioni: f<sub>r</sub> costante, e la luminosità dipende solo dal coseno fra normale e luce. Il § 45.6 presenta l'equazione del rendering come il modello più generale, quello che gestisce ombre e riflessi multipli che i radiance field non modellano.</p></div>
"""), printed=P(21))

s(22, "Camera Projection and Rendering Passes", R("""
<span class="f">λũ = K [R | t] X̃,   ũ = (u, v, 1)<sup>⊤</sup>,   X̃ = (X, Y, Z, 1)<sup>⊤</sup></span>
<p>Proiezione prospettica in coordinate omogenee (<a href="#L11">L11</a>); λ è la scala proiettiva, che con la K standard è la profondità lungo l'asse della camera.</p>
<p>Il punto chiave: conoscendo geometria della scena e camera, il renderer fornisce <b>direttamente</b> profondità, disparità, flusso ottico e segmentazione. Lo schema: scena e camera entrano nel renderer, che produce l'immagine RGB I, la profondità D, la maschera semantica Y e la maschera di istanza J.</p>
<span class="f">D = ℛ<sub>depth</sub>(𝒮, C),  Y = ℛ<sub>semantic</sub>(𝒮, C),  J = ℛ<sub>instance</sub>(𝒮, C),  𝒟<sub>syn</sub> = {(I<sub>i</sub>, D<sub>i</sub>, Y<sub>i</sub>, J<sub>i</sub>)}</span>
<p>Questi «passaggi di rendering» non sono stime: sono esatti per costruzione, e allineati pixel per pixel con l'immagine.</p>
"""), printed=P(22))

s(23, "Domain Randomization", R("""
<ul>
<li>Si <b>randomizzano</b> i parametri della scena simulata: forme, posizioni e texture degli oggetti; luci e sfondo; posa e campo visivo della camera.</li>
<li>Si generano immagini molto varie con le loro annotazioni esatte.</li>
<li>Il rendering fotorealistico cerca di <b>riprodurre</b> l'aspetto reale; la domain randomization cerca di <b>coprire</b> una gamma ampia di aspetti.</li>
</ul>
<span class="f">z = (𝒮, C, L, μ),  z ∼ p<sub>rand</sub>(z),   min<sub>θ</sub> 𝔼<sub>z∼p<sub>rand</sub></sub> ℒ(f<sub>θ</sub>(ℛ(z)), y(z))</span>
<p>Obiettivo: abbastanza variabilità perché il reale sembri solo «un'altra variazione». La figura (Tobin et al., IROS 2017): in training scene di un tavolo con oggetti colorati e texture assurde, a destra una foto vera del test.</p>
<div class="box b"><b>Dal libro · {C36}, § 36.2</b><p>Il libro presenta la domain randomization come l'analogo della data augmentation quando i dati vengono da un simulatore: invece di trasformare immagini già esistenti si randomizzano i parametri del simulatore. L'effetto è lo stesso: allargare la distribuzione di training finché i dati di test ci cadono dentro (fig. 36.2, dove l'aumento dei dati sposta i dati di test «dentro» la nuvola di training).</p></div>
"""), printed=P(23))

s(24, "Synthetic Images from Diffusion Models", R("""
<ul>
<li>Generare immagini etichettate con un modello di diffusione condizionato già addestrato (<a href="#L27">L27</a>): il prompt controlla classe e aspetto.</li>
<li>Filtrare con CLIP: si tengono le immagini simili al prompt.</li>
</ul>
<span class="f">x<sub>c,i</sub> ∼ p<sub>ϕ</sub>(x | ℓ<sub>c</sub>),   𝒟<sub>gen</sub> = {(x<sub>c,i</sub>, c) : s(x<sub>c,i</sub>, ℓ<sub>c</sub>) &gt; τ},   s(x, ℓ) = f<sub>v</sub>(x)<sup>⊤</sup>f<sub>t</sub>(ℓ) / (‖f<sub>v</sub>(x)‖ ‖f<sub>t</sub>(ℓ)‖)</span>
<p>ℓ<sub>c</sub> prompt della classe c; ϕ parametri del generatore; f<sub>v</sub>, f<sub>t</sub> encoder di CLIP; τ soglia.</p>
<p>La figura (Sariyildiz et al., CVPR 2023, «Fake It Till You Make It») confronta per tre classi di ImageNet (papillon, lorikeet, pirate ship) le foto vere (a) con immagini generate da prompt diversi: solo il nome della classe (b), nome più iperonimo (c), nome più definizione (d), con scala di guida 2 (e), con uno sfondo (f). Nella riga (b) «papillon» produce <b>farfalle</b> (papillon in francese) invece del cane di razza papillon, e «pirate» tende al cartone animato.</p>
<p>Il punto della slide: <b>un'alta similarità CLIP non garantisce che l'etichetta sia giusta</b>; il filtro non vede l'ambiguità del nome.</p>
"""), printed=P(24))

s(25, "Diffusion Models for Medical Data Augmentation", R("""
<ul>
<li>I dataset medici costano da annotare e possono sottorappresentare patologie o gruppi di pazienti.</li>
<li>Si combinano immagini reali e sintetiche per addestrare un classificatore.</li>
<li>Obiettivo: generalizzare meglio e ridurre le differenze di prestazione fra gruppi.</li>
</ul>
<span class="f">𝒟<sub>train</sub> = 𝒟<sub>real</sub> ∪ 𝒟<sub>gen</sub>,   θ* = arg min<sub>θ</sub> [R<sub>real</sub>(θ) + λ R<sub>gen</sub>(θ)]</span>
<p>λ pesa la loss sui dati generati. Figura (Nature Medicine 2024, «Generative models improve fairness»): istopatologia, radiografie del torace, dermatologia, con lo schema dei dati reali più generati.</p>
<p><b>Limite</b>: le immagini sintetiche possono introdurre caratteristiche <b>clinicamente sbagliate</b> o riprodurre i bias esistenti.</p>
"""), printed=P(25))

# ===================== PARTE 3 =====================

s(26, "Synthetic Supervision for Visual Tasks", R("""<p>Divisoria: dataset sintetici costruiti per un compito preciso (segmentazione, guida, stereo, flusso, LiDAR).</p>"""),
  kind='div', sec=("l30-task", "Parte 3 · Supervisione sintetica per compiti visivi", "slide 26–34"), printed='')

s(27, "Semantic Segmentation in Virtual Cities", R("""
<ul>
<li><b>SYNTHIA</b> (Ros et al., CVPR 2016): scene urbane renderizzate con etichette semantiche per pixel. La figura: un fotogramma (a sinistra), le sue etichette (al centro, con la legenda delle classi: cielo, edificio, strada, marciapiede, recinzione, vegetazione, palo, auto, segnale, pedone, ciclista) e una vista della città virtuale (a destra).</li>
<li><b>CARLA</b>: un simulatore di guida programmabile con sensori e ambienti configurabili.</li>
</ul>
<p>Differenza con GTA5: qui le etichette sono <b>native del renderer</b>, non ricavate a posteriori intercettando la grafica.</p>
"""), printed=P(27))

s(28, "Synthetic Driving Environments", R("""
<p>La figura (Dosovitskiy et al., CoRL 2017, CARLA) mostra la stessa città in quattro condizioni: sole, pioggia, tramonto, nuvoloso.</p>
<ul>
<li>Punti di vista, traffico, meteo e luce si variano in modo <b>sistematico</b>.</li>
<li>CARLA serve anche a confrontare politiche di guida modulari, con imitation learning (<a href="#L29">L29</a>) o con apprendimento per rinforzo.</li>
</ul>
"""), printed=P(28))

s(29, "Synthetic Stereo Supervision", R("""
<p>Per camere rettificate con la stessa focale f e punti principali allineati:</p>
<span class="f">d = u<sub>L</sub> − u<sub>R</sub> = fB / Z,   𝒟<sub>stereo</sub> = {(I<sub>i</sub><sup>L</sup>, I<sub>i</sub><sup>R</sup>, d<sub>i</sub>)}<sub>i=1</sub><sup>N</sup></span>
<ul>
<li>B baseline, Z profondità, f focale in pixel, u<sub>L</sub>, u<sub>R</sub> coordinate orizzontali; d disparità.</li>
<li>Maschere di visibilità escludono i pixel senza corrispondenza (occlusi).</li>
</ul>
<p>Il disegno (vista dall'alto) è lo stereo rettificato della <a href="#L13">L13</a>: il punto X proiettato nelle due camere O<sub>L</sub>, O<sub>R</sub>. A destra FlyingThings3D (Mayer et al., CVPR 2016): oggetti che volano in scene casuali, con disparità e flusso esatti.</p>
<div class="box k"><b>Da saper fare</b><p>f = 700 px, B = 0,12 m: un punto a 4 m ha disparità 700 · 0,12 / 4 = 21 px; a 20 m solo 4,2 px. Un errore di 1 px pesa molto di più da lontano: è per questo che servono milioni di coppie con disparità esatta, impossibili da annotare a mano.</p></div>
<div class="box b"><b>Dal libro · {C40}</b><p>Il capitolo sullo stereo ricava la stessa relazione d = fB/Z dai triangoli simili e discute, nel § 40.4, i metodi appresi, che hanno bisogno proprio di dati come questi.</p></div>
"""), printed=P(29))

s(30, "Synthetic Optical Flow", R("""
<p>X<sub>t</sub> e X<sub>t+1</sub> sono le posizioni dello stesso punto della superficie in due fotogrammi consecutivi:</p>
<span class="f">u<sub>t</sub> = π(C<sub>t</sub>, X<sub>t</sub>),   u<sub>t+1</sub> = π(C<sub>t+1</sub>, X<sub>t+1</sub>),   F<sub>t</sub>(u<sub>t</sub>) = u<sub>t+1</sub> − u<sub>t</sub></span>
<p>π proiezione, C<sub>t</sub> camera al fotogramma t. Il <b>flusso ottico</b> F<sub>t</sub> è lo spostamento in pixel; moto della scena e pose della camera determinano corrispondenze e occlusioni. Nel renderer si conoscono entrambi, quindi il flusso è esatto.</p>
<p>Figura: confronto fra tre dataset sintetici di flusso, FlyingChairs, AutoFlow e Kubric (Greff et al., CVPR 2022), con l'immagine in alto e il flusso codificato a colori in basso.</p>
<div class="box b"><b>Dal libro · {C48}</b><p>Il libro definisce il flusso ottico come il campo di spostamenti apparenti fra due fotogrammi e spiega perché è difficile misurarlo (apertura, occlusioni). Nei dati reali non c'è modo di avere il flusso vero per ogni pixel; nel sintetico è un sottoprodotto del rendering.</p></div>
"""), printed=P(30))

s(31, "Synthetic LiDAR", R("""
<p>Una <b>nuvola di punti</b> è un insieme 𝒫 = {p<sub>i</sub>}<sub>i=1</sub><sup>N</sup>, p<sub>i</sub> ∈ ℝ<sup>3</sup>. Per un sensore in o e una direzione unitaria d, il raggio ideale è r(s) = o + sd, s ≥ 0. Se interseca le superfici della scena ∂𝒮, il primo ritorno è</p>
<span class="f">s* = min{s &gt; 0 : r(s) ∈ ∂𝒮},   p = o + s*d</span>
<ul>
<li>s distanza lungo il raggio; s* la prima intersezione.</li>
<li>Il <b>LiDAR</b> (light detection and ranging) campiona azimut ed elevazione; ogni ritorno eredita la classe dell'oggetto colpito, quindi le etichette per punto sono gratis.</li>
<li>I sensori veri hanno rumore, ritorni mancanti, effetti che dipendono dal materiale (vetro, superfici nere).</li>
</ul>
"""), printed=P(31))

s(32, "SynLiDAR", R("""
<p>Figura (Xiao et al., AAAI 2022): (a) una scena sintetica di SynLiDAR (strada con case e auto); (b) la nuvola sintetica catturata in quella scena; (c) una nuvola reale di SemanticKITTI; (d) dettaglio delle auto; (e) traduzione sintetico-reale della nuvola (b). Il riquadro rosso mostra che un'auto sintetica e una reale hanno densità di punti diverse.</p>
<ul>
<li>Le scansioni sintetiche danno etichette semantiche per punto.</li>
<li>Densità di campionamento e caratteristiche del sensore contribuiscono al domain gap.</li>
</ul>
"""), printed=P(32))

s(33, "SELMA: Multimodal Synthetic Data", R("""
<p>Figura (Testolina et al., 2022): la stessa scena stradale in nove condizioni meteo: sereno, nebbia media, nebbia forte, bagnato, bagnato e nuvoloso, nuvoloso, pioggia leggera, media, forte.</p>
<p>Osservazioni sincronizzate di più sensori e le loro annotazioni vengono generate dalla <b>stessa scena simulata</b>, quindi sono coerenti fra loro.</p>
"""), printed=P(33))

s(34, "SELMA: Sensor Configuration", R("""
<p>La figura mostra un'auto virtuale con i sensori: a sinistra la vista 3D con quadrati rossi (camere) e verdi (LiDAR) sul tetto e sui lati; a destra la vista dall'alto con le posizioni FRONT, BACK, LEFT, RIGHT, DESK, TOP.</p>
<p>Camere RGB, di profondità e semantiche e più LiDAR sono registrati agli stessi punti del percorso: una sola guida simulata dà dati per percezione solo camera, solo LiDAR o fusa multimodale.</p>
"""), printed=P(34))

# ===================== PARTE 4 =====================

s(35, "Domain Adaptation", R("""<p>Divisoria: come ridurre il domain gap fra sorgente (spesso sintetica) e bersaglio (reale).</p>"""),
  kind='div', sec=("l30-da", "Parte 4 · Adattamento di dominio", "slide 35–45"), printed='')

s(36, "Source and Target Distributions", R("""
<span class="f">𝒟<sub>S</sub> = {(x<sub>i</sub><sup>S</sup>, y<sub>i</sub><sup>S</sup>)}<sub>i=1</sub><sup>N<sub>S</sub></sup>,   𝒟<sub>T</sub> = {x<sub>j</sub><sup>T</sup>}<sub>j=1</sub><sup>N<sub>T</sub></sup></span>
<span class="f">R<sub>S</sub>(θ) = 𝔼<sub>p<sub>S</sub>(x,y)</sub> ℒ(f<sub>θ</sub>(x), y),   R<sub>T</sub>(θ) = 𝔼<sub>p<sub>T</sub>(x,y)</sub> ℒ(f<sub>θ</sub>(x), y)</span>
<ul>
<li>S sorgente (etichettata), T bersaglio (solo immagini); p<sub>S</sub>, p<sub>T</sub> distribuzioni; R<sub>S</sub>, R<sub>T</sub> rischi attesi.</li>
<li>Nell'<b>UDA</b> (unsupervised domain adaptation) si vuole minimizzare R<sub>T</sub> <b>senza etichette del bersaglio</b>.</li>
<li><b>Covariate shift</b>: p<sub>S</sub>(x) ≠ p<sub>T</sub>(x) ma p<sub>S</sub>(y | x) = p<sub>T</sub>(y | x). Cambiano le immagini, non la regola che le etichetta.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Spiegare con un esempio cosa vuol dire covariate shift: le auto di GTA e di Cityscapes sono comunque auto (la regola immagine → etichetta è la stessa), ma l'aspetto delle immagini cambia. Il problema non è imparare cos'è un'auto ma riconoscerla con un'illuminazione e una texture diverse.</p></div>
"""), printed=P(36))

s(37, "Domain Adaptation: Learning Settings", R("""
<table>
<tr><th>Impostazione</th><th>Sorgente etichettata</th><th>Modello sorgente</th><th>Bersaglio non etichettato</th><th>Bersaglio etichettato</th></tr>
<tr><td>Solo sorgente</td><td>sì</td><td>–</td><td>–</td><td>–</td></tr>
<tr><td>DA supervisionata</td><td>sì</td><td>–</td><td>facoltativo</td><td>sì</td></tr>
<tr><td>DA semi-supervisionata</td><td>sì</td><td>–</td><td>sì</td><td>pochi</td></tr>
<tr><td>UDA</td><td>sì</td><td>–</td><td>sì</td><td>–</td></tr>
<tr><td>UDA senza sorgente</td><td>–</td><td>sì</td><td>sì</td><td>–</td></tr>
<tr><td>Domain generalization</td><td>sì</td><td>–</td><td>–</td><td>–</td></tr>
<tr><td>Test-time adaptation</td><td>–</td><td>sì</td><td>al test</td><td>–</td></tr>
</table>
<ul>
<li>Un «modello sorgente» è già addestrato sulla sorgente e viene dato <b>senza</b> i dati originali (privacy, licenze).</li>
<li>La <b>domain generalization</b> non vede il bersaglio: usa la varietà della sorgente o vincoli di training per andare bene su domini mai visti.</li>
<li>Solo sorgente è la baseline.</li>
</ul>
"""), printed=P(37))

s(38, "Fourier Domain Adaptation", R("""
<p><b>FDA</b> (Yang e Soatto, CVPR 2020) sostituisce l'<b>ampiezza alle basse frequenze</b> di un'immagine sorgente con quella di un'immagine bersaglio, e tiene la <b>fase</b> della sorgente, che conserva la struttura spaziale.</p>
<span class="f">ℱ(x) = A(x) e<sup>iΦ(x)</sup>,   A′ = M ⊙ A(x<sub>T</sub>) + (1 − M) ⊙ A(x<sub>S</sub>),   x<sub>S→T</sub> = ℱ<sup>−1</sup>(A′ e<sup>iΦ(x<sub>S</sub>)</sup>)</span>
<ul>
<li>ℱ trasformata di Fourier, A ampiezza, Φ fase, M maschera binaria che seleziona le basse frequenze attorno all'origine, ⊙ prodotto elemento per elemento.</li>
<li>x<sub>S→T</sub>: immagine sorgente con lo «stile» del bersaglio; si allena la segmentazione con le etichette <b>originali</b> della sorgente.</li>
</ul>
<p>La figura: FFT dell'immagine sorgente (GTA) e bersaglio, il quadratino verde delle basse frequenze dell'ampiezza bersaglio copiato nella sorgente, FFT inversa: un'immagine di GTA con i colori e la luce del bersaglio.</p>
<div class="box b"><b>Dal libro · {C16}</b><p>Il capitolo su Fourier (e la <a href="#L3">L3</a>) mostra che la fase porta quasi tutta la struttura dell'immagine (dove sono i bordi), mentre l'ampiezza alle basse frequenze porta luminosità e colore medi su grandi aree. FDA sfrutta questa separazione, che però è <b>empirica, non esatta</b> (come dice il testo nascosto della slide).</p></div>
<div class="box k"><b>Da saper fare</b><p>Scrivere i passi in numpy: <code>F = np.fft.fftshift(np.fft.fft2(x))</code>, ampiezza <code>np.abs(F)</code>, fase <code>np.angle(F)</code>; sostituire l'ampiezza in un quadrato centrale di lato 2β·N; ricomporre <code>A*np.exp(1j*phi)</code>, <code>ifftshift</code>, <code>ifft2</code>, parte reale. Lo <code>fftshift</code> serve perché la maschera «attorno all'origine» presuppone le basse frequenze al centro.</p></div>
"""), printed=P(38))

s(39, "Adversarial Domain Adaptation", R("""
<p>Si addestra un <b>discriminatore</b> D a distinguere feature della sorgente da quelle del bersaglio, e l'estrattore di feature g a renderle <b>indistinguibili</b>. h è la testa del compito, D(g(x)) la probabilità che x venga dalla sorgente.</p>
<span class="f">V(g, D) = 𝔼<sub>S</sub> log D(g(x)) + 𝔼<sub>T</sub> log(1 − D(g(x))),   min<sub>g,h</sub> max<sub>D</sub> R<sub>S</sub>(h ∘ g) + λ V(g, D)</span>
<ul>
<li>D massimizza V (distingue bene); g lo minimizza (confonde D); h impara il compito sulla sorgente.</li>
<li>λ pesa l'adattamento.</li>
</ul>
<p>Figura (Ganin et al., JMLR 2016, DANN): estrattore verde, predittore di etichette blu, classificatore di dominio rosa collegato tramite un <b>gradient reversal layer</b>, che in backpropagation moltiplica il gradiente per una costante negativa. Così un solo passo di discesa fa scendere D sulla sua loss e salire g sulla stessa.</p>
<div class="box x"><b>Approfondimento</b><p>È lo stesso gioco min-max delle GAN (<a href="#L27">L27</a>, visionbook § 32.9), ma il «falso» qui sono le feature del bersaglio. Se D non riesce più a distinguere, le feature dei due domini hanno la stessa distribuzione, e la testa h addestrata sulla sorgente funziona anche sul bersaglio.</p></div>
"""), printed=P(39))

s(40, "Output-Space Alignment", R("""
<p>Figura (Tsai et al., CVPR 2018, AdaptSegNet): una rete di segmentazione condivisa riceve un'immagine sorgente e una bersaglio; la previsione sorgente va nella loss di segmentazione ℒ<sub>seg</sub>, entrambe le previsioni vanno a un discriminatore (loss ℒ<sub>adv</sub>), anche a più livelli.</p>
<ul>
<li>AdaptSegNet applica l'allineamento avversario alle <b>mappe di segmentazione previste</b>, non alle feature.</li>
<li>Le etichette della sorgente supervisionano la rete; il discriminatore riceve previsioni di sorgente e bersaglio.</li>
</ul>
<p>Perché nello spazio d'uscita: le mappe di segmentazione hanno una struttura spaziale simile fra domini (strada in basso, cielo in alto), anche quando le feature interne sono molto diverse.</p>
"""), printed=P(40))

s(41, "Self-Training", R("""
<p>Si usano le previsioni <b>sicure</b> di un insegnante come pseudo-etichette del bersaglio; lo studente impara dalle etichette della sorgente e dalle pseudo-etichette.</p>
<span class="f">ŷ<sub>j</sub> = arg max<sub>c</sub> p<sub>θ̄</sub>(c | x<sub>j</sub><sup>T</sup>),   m<sub>j</sub> = 1[max<sub>c</sub> p<sub>θ̄</sub>(c | x<sub>j</sub><sup>T</sup>) &gt; τ]</span>
<span class="f">ℒ = (1/N<sub>S</sub>) ∑<sub>i</sub> ℒ<sub>S</sub>(f<sub>θ</sub>(x<sub>i</sub><sup>S</sup>), y<sub>i</sub><sup>S</sup>) + (λ/N<sub>T</sub>) ∑<sub>j</sub> m<sub>j</sub> ℒ<sub>T</sub>(f<sub>θ</sub>(x<sub>j</sub><sup>T</sup>), ŷ<sub>j</sub>)</span>
<ul>
<li>θ̄: insegnante (o checkpoint precedente); pseudo-etichette ŷ<sub>j</sub> e maschere m<sub>j</sub> sono <b>fisse</b> durante l'aggiornamento dello studente.</li>
<li>τ soglia di confidenza; λ peso della loss sul bersaglio.</li>
<li>In segmentazione la selezione è per pixel. Il <b>class-balanced self-training</b> (CBST) evita che le classi frequenti dominino (strada e cielo sono sempre sicuri, i pedoni quasi mai).</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Un pixel con probabilità (0,7; 0,2; 0,1) e τ = 0,9: m = 0, non entra nella loss. Uno con (0,95; 0,03; 0,02): ŷ = classe 1, m = 1. Il rischio da spiegare: se l'insegnante sbaglia con sicurezza, lo studente impara l'errore e lo rinforza (confirmation bias). Soglia, bilanciamento per classe e insegnante stabile (slide 42) servono a contenerlo.</p></div>
"""), printed=P(41))

s(42, "Mean-Teacher Adaptation", R("""
<p>Lo studente impara da etichette della sorgente e pseudo-etichette del bersaglio; l'insegnante si aggiorna come <b>media mobile esponenziale</b> (EMA) dello studente:</p>
<span class="f">θ̄ ← α θ̄ + (1 − α) θ</span>
<ul>
<li>θ parametri dello studente, θ̄ dell'insegnante, α ∈ [0, 1) decadimento (tipicamente vicino a 1, per esempio 0,999).</li>
<li>L'EMA riduce le oscillazioni delle previsioni dell'insegnante.</li>
<li><b>DAFormer</b> (Hoyer et al., CVPR 2022) combina un segmentatore transformer con pseudo-etichette da insegnante.</li>
</ul>
<p>Figura: (a) lo schema di training, con il campionamento delle classi rare (Rare Class Sampling) sulla sorgente, la distanza dalle feature di un encoder ImageNet per le classi di oggetti, lo studente aggiornato con il gradiente e l'insegnante aggiornato solo con EMA (stop gradient); (b) l'architettura: encoder transformer gerarchico e decoder con fusione delle feature a più scale.</p>
<div class="box b"><b>Dal libro · {C37}, § 37.4</b><p>«Imparare da un insegnante»: lo studente non vede le risposte del mondo ma quelle di un modello addestrato, e può imitarne le uscite (distillazione). Il self-training è questo, con l'insegnante che è una versione stabilizzata dello studente stesso; la <a href="#L22">L22</a> ha usato lo stesso trucco dell'EMA in DINO.</p></div>
"""), printed=P(42))

s(43, "Point Cloud Domain Adaptation", R("""
<p>Le scansioni sorgente hanno etichette vere, quelle bersaglio ricevono pseudo-etichette dall'insegnante. Si combinano sottoinsiemi scelti:</p>
<span class="f">𝒫<sub>mix</sub> = 𝒫<sub>S</sub><sup>sel</sup> ∪ 𝒫<sub>T</sub><sup>sel</sup></span>
<p>𝒫<sub>S</sub><sup>sel</sup>, 𝒫<sub>T</sub><sup>sel</sup>: sottoinsiemi semantici selezionati di punti sorgente e bersaglio. <b>CoSMix</b> (Saltori et al., 2022) addestra su nuvole miste con le loro etichette.</p>
<p>Figura: dalla nuvola sorgente (etichettata) e da quella bersaglio (pseudo-etichettata) si prendono patch scelte, si aumentano localmente e si incollano nell'altra nuvola, ottenendo una nuvola sorgente mista e una bersaglio mista.</p>
<p>È l'analogo per le nuvole di punti del «mixing» delle immagini: lo studente vede oggetti del bersaglio dentro scene della sorgente e viceversa.</p>
"""), printed=P(43))

s(44, "Source-Free and Test-Time Adaptation", R("""
<p><b>UDA senza sorgente</b>: adattare un modello sorgente con dati bersaglio non etichettati, <b>senza</b> accesso ai dati sorgente.</p>
<span class="f">θ<sub>0</sub> = θ<sub>S</sub>,   θ* = arg min<sub>θ</sub> ℒ<sub>adapt</sub>(θ; 𝒟<sub>T</sub>)</span>
<p><b>SHOT</b> (Liang et al., ICML 2020) congela il classificatore sorgente e adatta l'estrattore di feature con massimizzazione dell'informazione (previsioni sicure e varie) e pseudo-etichette.</p>
<p><b>Test-time adaptation</b>: aggiornare alcuni parametri usando le osservazioni non etichettate <b>al momento dell'inferenza</b>. <b>TENT</b> (Wang et al., ICLR 2021) adatta solo i parametri di normalizzazione minimizzando l'entropia della previsione:</p>
<span class="f">θ<sub>t+1</sub> = θ<sub>t</sub> − η ∇<sub>θ</sub> ℒ<sub>adapt</sub>(θ<sub>t</sub>; x<sub>t</sub><sup>T</sup>),   ℒ<sub>adapt</sub>(θ; x) = −∑<sub>c</sub> p<sub>θ</sub>(c | x) log p<sub>θ</sub>(c | x)</span>
<div class="box k"><b>Da saper fare</b><p>Entropia di (0,5; 0,5) = log 2 ≈ 0,69; di (0,9; 0,1) ≈ 0,33; di (1; 0) = 0. Minimizzarla spinge il modello a essere sicuro sui dati del bersaglio. Funziona se le previsioni sono già quasi giuste; se sono sbagliate, le rende sbagliate con sicurezza. Per questo TENT tocca pochissimi parametri (scala e spostamento delle BatchNorm).</p></div>
"""), printed=P(44))

s(45, "Evaluating Synthetic Data", R("""
<table>
<tr><th>Impostazione</th><th>Domanda a cui risponde</th></tr>
<tr><td>Solo reale</td><td>prestazione di riferimento</td></tr>
<tr><td>Solo sintetico</td><td>trasferimento diretto sintetico → reale</td></tr>
<tr><td>Sintetico → reale</td><td>beneficio del preaddestramento sintetico</td></tr>
<tr><td>Sintetico + reale etichettato</td><td>supervisione complementare</td></tr>
<tr><td>Sintetico + reale non etichettato</td><td>beneficio dell'adattamento</td></tr>
</table>
<ul>
<li>Stesso test set reale tenuto da parte e stessa metrica (mIoU per la segmentazione, errore di disparità per lo stereo).</li>
<li>mIoU = (1/C) ∑<sub>c</sub> TP<sub>c</sub>/(TP<sub>c</sub> + FP<sub>c</sub> + FN<sub>c</sub>), con C classi e TP, FP, FN contati in pixel.</li>
<li>Per una valutazione zero-shot, escludere i dati di training del bersaglio e controllare le sovrapposizioni fra dataset.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Una classe con 800 pixel giusti, 100 falsi positivi e 100 falsi negativi ha IoU = 800/1000 = 0,8. La media è sulle classi, non sui pixel: una classe rara fatta male pesa quanto la strada.</p></div>
"""), printed=P(45))

# ===================== PARTE 5 =====================

s(46, "Synthetic Data and Foundation Models", R("""<p>Divisoria: come i grandi modelli geometrici usano dati sintetici e pseudo-etichette.</p>"""),
  kind='div', sec=("l30-found", "Parte 5 · Dati sintetici e foundation model", "slide 46–61"), printed='')

s(47, "Depth Maps and Point Maps", R("""
<p>Quattro rappresentazioni a confronto (figura): immagine RGB (H × W × 3), mappa di profondità (H × W), mappa di punti (H × W × 3, un punto (X, Y, Z) per pixel), nuvola di punti (N × 3).</p>
<ul>
<li>La profondità D(u, v) è uno scalare; quella <b>metrica</b> ha unità fisiche, quella <b>relativa</b> può avere scala o spostamento sconosciuti.</li>
<li>La disparità è lo spostamento in pixel fra le due viste stereo rettificate.</li>
<li>Una mappa di punti P(u, v) contiene una coordinata 3D per ogni pixel valido; una nuvola di punti non deve conservare la griglia dell'immagine.</li>
</ul>
"""), printed=P(47))

s(48, "Depth Back-Projection", R("""
<p>Con la profondità lungo l'asse ottico D(u, v) e gli intrinseci K:</p>
<span class="f">X<sub>c</sub> = D(u, v) K<sup>−1</sup> (u, v, 1)<sup>⊤</sup>,   X = (u − c<sub>x</sub>)D/f<sub>x</sub>,   Y = (v − c<sub>y</sub>)D/f<sub>y</sub>,   Z = D</span>
<ul>
<li>X<sub>c</sub> = (X, Y, Z)<sup>⊤</sup>: punto in coordinate camera; f<sub>x</sub>, f<sub>y</sub> focali in pixel, (c<sub>x</sub>, c<sub>y</sub>) punto principale (skew nullo).</li>
<li>Ω<sub>valid</sub>: pixel con profondità valida; 𝒫 = {X<sub>c</sub>(u, v) : (u, v) ∈ Ω<sub>valid</sub>}.</li>
<li>La profondità lungo l'asse ottico è la coordinata Z. Una ricostruzione metrica richiede profondità metrica.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>f<sub>x</sub> = f<sub>y</sub> = 500, c = (320, 240), pixel (420, 240) con D = 2 m: X = 100 · 2/500 = 0,4 m, Y = 0, Z = 2. È l'inversa della proiezione della <a href="#L11">L11</a>: dividere per la focale, moltiplicare per la profondità.</p></div>
<div class="box b"><b>Dal libro · {C39}</b><p>Il modello completo della camera, K[R | t], e il ruolo dei parametri intrinseci sono nel capitolo 39; la retroproiezione è l'unico modo di «invertire» la proiezione, e richiede di conoscere la profondità, che la proiezione butta via.</p></div>
"""), printed=P(48))

s(49, "Multi-View Point Cloud Reconstruction", R("""
<p>Data la trasformazione mondo → camera X<sub>c</sub> = RX<sub>w</sub> + t:</p>
<span class="f">X<sub>w</sub> = R<sup>⊤</sup>(D(u, v) K<sup>−1</sup>(u, v, 1)<sup>⊤</sup> − t),   𝒫 = ⋃<sub>i=1</sub><sup>N</sup> 𝒫<sub>i</sub><sup>w</sup></span>
<ul>
<li>X<sub>w</sub> punto nel sistema mondo; R, t rotazione e traslazione mondo → camera.</li>
<li>𝒫<sub>i</sub><sup>w</sup>: nuvola della vista i nel sistema mondo; N viste.</li>
<li>Errori di profondità o di posa causano disallineamenti fra le nuvole ricostruite (il disegno: due camere che guardano la stessa nuvola nel sistema mondo comune).</li>
</ul>
<p>R<sup>⊤</sup> = R<sup>−1</sup> perché R è una rotazione: si sottrae t e si ruota all'indietro.</p>
<div class="box b"><b>Dal libro · {C44}</b><p>Il capitolo su geometria multivista e structure from motion stima proprio queste pose e la struttura 3D da più immagini, con l'ottimizzazione di bundle adjustment. VGGT (slide 55–57) prova a prevedere le stesse quantità con una rete in un passaggio.</p></div>
"""), printed=P(49))

s(50, "Depth Anything V2: Synthetic Supervision", R("""
<p>Figura (Yang et al., NeurIPS 2024): (a) profondità grossolana di dataset reali (HRWSI, DIML), con bordi imprecisi e buchi; (b) profondità di dati sintetici (Hypersim, vKITTI), con dettagli fini come le foglie e la ringhiera; (c) previsioni di modelli addestrati su immagini reali etichettate (al centro) e su sintetiche (a destra) per la stessa foto di un albero: il secondo ha i contorni delle foglie molto più nitidi.</p>
<ul>
<li>Le annotazioni sintetiche conservano <b>strutture fini</b> difficili da misurare con sensori veri.</li>
<li>Si addestra l'<b>insegnante</b> sulla profondità sintetica e lo <b>studente</b> su immagini reali pseudo-etichettate, per aumentare la varietà visiva.</li>
</ul>
"""), printed=P(50))

s(51, "Depth Anything V2: Training Pipeline", R("""
<p>Tre stadi (figura, da sinistra):</p>
<ol>
<li><b>immagini puramente sintetiche</b>: molto precise (faccina verde), ma con spostamento di distribuzione e varietà limitata (rosse); addestrano l'insegnante più grande;</li>
<li><b>immagini reali non etichettate</b>: l'insegnante produce pseudo-etichette di profondità;</li>
<li><b>immagini reali pseudo-etichettate</b>: molto varie e precise, dettagli fini, distribuzione reale; addestrano il modello studente.</li>
</ol>
<ul>
<li><b>595 mila</b> immagini sintetiche etichettate addestrano l'insegnante.</li>
<li><b>62 milioni</b> di immagini reali vengono pseudo-etichettate per lo studente.</li>
</ul>
<p>Il sintetico dà la precisione, il reale la varietà, e le pseudo-etichette collegano le due cose senza un solo pixel annotato a mano.</p>
"""), printed=P(51))

s(52, "Depth Anything V2: Teacher and Student", R("""
<ol>
<li>Insegnante sulle immagini sintetiche: θ<sub>T</sub>* = arg min<sub>θ<sub>T</sub></sub> ∑<sub>i</sub> ℒ<sub>depth</sub>(f<sub>θ<sub>T</sub></sub>(I<sub>i</sub><sup>S</sup>), D<sub>i</sub><sup>S</sup>).</li>
<li>Pseudo-profondità sulle immagini reali: D̂<sub>j</sub><sup>R</sup> = f<sub>θ<sub>T</sub>*</sub>(I<sub>j</sub><sup>R</sup>).</li>
<li>Studente sulle reali pseudo-etichettate: θ<sub>S</sub>* = arg min<sub>θ<sub>S</sub></sub> ∑<sub>j</sub> ℒ<sub>depth</sub>(f<sub>θ<sub>S</sub></sub>(I<sub>j</sub><sup>R</sup>), D̂<sub>j</sub><sup>R</sup>).</li>
</ol>
<ul>
<li>I<sup>S</sup>, D<sup>S</sup> immagine e profondità sintetiche; I<sup>R</sup> reale; D̂<sup>R</sup> pseudo-profondità; ℒ<sub>depth</sub> loss di profondità schematica.</li>
<li>Backbone <b>DINOv2</b> (<a href="#L22">L22</a>); previsione densa con un decoder <b>DPT</b> (Dense Prediction Transformer, <a href="#L17">L17</a>).</li>
<li>Le annotazioni sintetiche sono metriche; il modello generale prevede profondità <b>relativa</b>, e una retroproiezione metrica richiede una calibrazione in più.</li>
</ul>
<div class="box b"><b>Dal libro · {C43}</b><p>Il capitolo sulla profondità da una sola immagine spiega perché la scala assoluta è ambigua da una foto sola (un modellino vicino e una casa lontana possono dare la stessa immagine) e perché molti metodi prevedono la profondità a meno di scala e spostamento. È la ragione del «relativa» della slide.</p></div>
"""), printed=P(52))

s(53, "FoundationStereo: Feature Matching", R("""
<p>Per immagini rettificate, un <b>volume di correlazione</b> semplificato:</p>
<span class="f">C(u, v, d) = ⟨F<sub>L</sub>(u, v), F<sub>R</sub>(u − d, v)⟩,   Ẑ(u, v) = fB / d̂(u, v),   d̂(u, v) &gt; 0</span>
<ul>
<li>F<sub>L</sub>, F<sub>R</sub>: mappe di feature sinistra e destra; C(u, v, d): somiglianza fra il pixel sinistro e il pixel destro spostato della disparità candidata d.</li>
<li>d̂: disparità prevista; Ẑ: profondità stimata; f, B: focale e baseline.</li>
<li>FoundationStereo (Wen et al., CVPR 2025) raffina la disparità in modo iterativo.</li>
<li>Disparità e focale devono riferirsi alla <b>stessa risoluzione</b> (se si dimezza l'immagine si dimezzano entrambe).</li>
</ul>
<p>Figura: immagini dal vero di interni ed esterni, la disparità prevista a colori, e la nuvola di punti ricostruita.</p>
"""), printed=P(53))

s(54, "FoundationStereo: Synthetic Training", R("""
<ul>
<li><b>Un milione</b> di coppie stereo sintetiche danno disparità densa; un filtraggio automatico elimina i campioni ambigui.</li>
<li>Lo <b>side-tuning</b> adatta le feature di Depth Anything V2 al matching stereo.</li>
<li>Valutazione <b>zero-shot</b> su dataset stereo reali senza fine-tuning specifico.</li>
</ul>
<p>Figura: a sinistra scene del dataset FSD, alcune strutturate (strade, magazzini) e altre molto randomizzate (oggetti che volano con texture assurde, domain randomization); al centro il ciclo training ↔ curation; a destra coppie ambigue eliminate (texture ripetute, riflessi, colori piatti) in cui la disparità non è determinabile nemmeno in teoria.</p>
"""), printed=P(54))

s(55, "VGGT: Geometric Prediction", R("""
<p>Date N immagini ℐ = (I<sub>1</sub>, …, I<sub>N</sub>), <b>VGGT</b> (Wang et al., CVPR 2025) prevede per ognuna camera, profondità e mappa di punti:</p>
<span class="f">f<sub>θ</sub>(ℐ) = {(Ĉ<sub>i</sub>, D̂<sub>i</sub>, P̂<sub>i</sub>)}<sub>i=1</sub><sup>N</sup></span>
<ul>
<li>Il cappello indica previsioni.</li>
<li>Una testa di tracking prevede le corrispondenze per punti di query.</li>
<li>Le mappe di punti sono espresse nel sistema della <b>prima camera</b>.</li>
<li>La scala metrica assoluta in generale <b>non è identificabile</b> da immagini non calibrate.</li>
</ul>
<p>Figura: alcune foto di una casa da punti di vista diversi, la ricostruzione 3D con le camere stimate, e le mappe di profondità.</p>
"""), printed=P(55))

s(56, "VGGT: Architecture", R("""
<p>Figura: le immagini vengono spezzate in token da DINO, si aggiunge un token camera per immagine, poi L blocchi che alternano <b>attenzione per fotogramma</b> e <b>attenzione globale</b>; una testa camera produce le camere, una testa DPT le mappe dense (profondità, punti, tracce).</p>
<ul>
<li>L'attenzione per fotogramma opera sui token di una sola immagine.</li>
<li>L'attenzione globale opera sui token di tutte le immagini insieme (è lì che la rete confronta le viste).</li>
<li>P<sub>i</sub> ∈ ℝ<sup>H×W×3</sup>, D<sub>i</sub> ∈ ℝ<sup>H×W</sup>.</li>
</ul>
"""), printed=P(56))

s(57, "VGGT: Training Data and Geometric Supervision", R("""
<p>Obiettivo (semplificato):</p>
<span class="f">ℒ = λ<sub>c</sub>ℒ<sub>camera</sub> + λ<sub>d</sub>ℒ<sub>depth</sub> + λ<sub>p</sub>ℒ<sub>point</sub> + λ<sub>t</sub>ℒ<sub>track</sub></span>
<ul>
<li>Training su scene reali e sintetiche annotate in 3D.</li>
<li>Lo stato della scena sintetica dà direttamente camere, profondità e corrispondenze.</li>
<li>Le mappe di punti previste direttamente si possono confrontare con quelle ricostruite da camere e profondità previste (slide 48–49): una verifica di coerenza.</li>
</ul>
"""), printed=P(57))

s(58, "Segment Anything: Model-Generated Supervision", R("""
<p>Il <b>data engine</b> di SAM (Kirillov et al., ICCV 2023), in tre fasi:</p>
<ul>
<li><b>manuale assistita</b>: gli annotatori rifiniscono maschere proposte dal modello su un loro prompt;</li>
<li><b>semiautomatica</b>: il modello propone maschere, gli annotatori aggiungono gli oggetti mancanti;</li>
<li><b>completamente automatica</b>: maschere generate da una griglia di punti come prompt, poi filtrate.</li>
</ul>
<p>Risultato: <b>SA-1B</b>, circa 11 milioni di immagini reali e 1,1 miliardi di maschere. La figura: il ciclo modello → annota → dati → addestra → modello.</p>
<p>Qui le immagini sono vere: è il modello a produrre le etichette. Stessa logica di Depth Anything: un modello che etichetta dati per il modello successivo.</p>
"""), printed=P(58))

s(59, "Training Supervision in Foundation Models", R("""
<table>
<tr><th>Modello</th><th>Previsione</th><th>Supervisione</th></tr>
<tr><td>Depth Anything V2</td><td>profondità monoculare</td><td>sintetica e pseudo-profondità</td></tr>
<tr><td>FoundationStereo</td><td>disparità stereo</td><td>disparità sintetica</td></tr>
<tr><td>VGGT</td><td>geometria multivista</td><td>geometria reale e sintetica</td></tr>
<tr><td>SAM</td><td>maschere su prompt</td><td>maschere del modello e umane</td></tr>
</table>
<ul>
<li><b>Rendering</b>: supervisione densa e geometricamente coerente.</li>
<li><b>Pseudo-etichette</b>: estendono la supervisione a grandi collezioni di immagini reali.</li>
<li>I dati sintetici danno precisione, quelli reali varietà di scene e aspetto.</li>
<li><b>Generalizzazione</b>: si valuta su dataset reali tenuti da parte e ambienti mai visti.</li>
</ul>
"""), printed=P(59))

s(60, "References", R("""
<p>Gli articoli citati: Playing for Data (ECCV 2016), FractalDB, RCDB ed ExFractalDB (2020–2022), Improving Fractal Pre-training (WACV 2022), Domain Randomization (IROS 2017), SYNTHIA (CVPR 2016), CARLA (CoRL 2017), SynLiDAR (AAAI 2022), SELMA (2022), CyCADA (ICML 2018), AdaptSegNet (CVPR 2018), FDA (CVPR 2020), DANN (JMLR 2016), SHOT (ICML 2020), TENT (ICLR 2021), DAFormer (CVPR 2022), CoSMix (ECCV 2022), Fake It Till You Make It (CVPR 2023), Segment Anything (ICCV 2023), pretraining sintetico per il federated learning (ICLR 2023), Depth Anything V2 (2024), FoundationStereo (CVPR 2025), VGGT (CVPR 2025), l'equazione del rendering (Kajiya, SIGGRAPH 1986), FlyingThings3D (Mayer et al., CVPR 2016), Kubric (CVPR 2022).</p>
"""), printed=P(60))

s(61, "Panoramica delle slide", R("""
<p>Pagina di sole miniature di tutte le slide, numerate da 1 a 60. Non ha contenuto nuovo.</p>
"""), printed=P(61))
