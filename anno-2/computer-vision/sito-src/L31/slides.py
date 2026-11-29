VB = 'https://visionbook.mit.edu/'
def L(slug, txt): return f'<a href="{VB}{slug}" target="_blank">{txt}</a>'
LK = {
 '{C35}': L('bias_and_shift.html', 'cap. 35'),
 '{C30}': L('representation_learning.html', 'cap. 30'),
 '{C50}': L('object_recognition_v3.html', 'cap. 50'),
 '{C51}': L('VLMs.html', 'cap. 51'),
 '{C12}': L('neural_nets.html', 'cap. 12'),
}
def R(t):
    for k, v in LK.items(): t = t.replace(k, v)
    return t

# ===================== INTRODUZIONE =====================

s(1, "OOD Detection and Open World Recognition: copertina", R("""
<p>Lezione di <b>Antonio Carta</b>, «Knowing what you don't know». Il PDF porta la data 2026-11-19, ma è stato caricato su Moodle il 26 novembre e corrisponde alla lezione di giovedì 26.</p>
<p>Il PDF ha 61 pagine: la copertina non è numerata e il footer stampa «n / 60» con n = pagina del PDF meno uno. Le divisorie (4, 21, 34, 50, 60) non hanno numero.</p>
<p>Collegamenti: la <a href="#L30">L30</a> (domain shift fra sintetico e reale), la <a href="#L21">L21</a> (contrastive learning, triplet loss), la <a href="#L24">L24</a> (CLIP), la <a href="#L19">L19</a> (object detection e segmentazione).</p>
<div class="box k"><b>Il filo della lezione in una frase</b><p>Una rete addestrata su un insieme chiuso di classi dà sempre una risposta, spesso con grande sicurezza, anche quando l'input non c'entra niente: servono probabilità calibrate, un punteggio che separi i dati noti da quelli fuori distribuzione, regioni di decisione limitate per le classi sconosciute, e per i volti un embedding con margine angolare (ArcFace) su cui decidere con una soglia.</p></div>
"""), sec=("l31-intro", "Introduzione", "slide 1–3"))

s(2, "Motivation: the Closed World Is a Lie", R("""
<ul>
<li>Quasi tutti i metodi assumono p(test) = p(training): stessa distribuzione e <b>stesse classi</b> in addestramento e in uso.</li>
<li>L'uso reale rompe entrambe le ipotesi:
<ul>
<li>guida autonoma: un materasso in autostrada, un canguro, la neve in una città mai vista d'inverno;</li>
<li>immagini mediche: lo scanner di un altro produttore, una patologia assente dal training;</li>
<li>controllo accessi con il volto: chi passa davanti alla camera può non essere mai stato visto.</li>
</ul></li>
<li>Una rete profonda produce comunque una classe, spesso con <b>alta confidenza</b>.</li>
</ul>
<p><b>Obiettivo</b>: il modello deve <b>sapere quando non sa</b> e dirlo (rifiutare, passare la decisione a un umano, fermare l'auto).</p>
"""))

s(3, "Outline", R("""
<ol>
<li><b>Incertezza e calibrazione</b>: punteggi di confidenza e calibrazione. Slide 4–20.</li>
<li><b>Metodi di OOD detection</b>: calibrazione post-hoc della softmax e metodi basati sulle attivazioni. Slide 21–33.</li>
<li><b>Riconoscimento open world</b>: open set recognition, rilevamento e segmentazione open world, scoperta di categorie. Slide 34–49.</li>
<li><b>Riconoscimento facciale con ArcFace</b>: il problema open set per eccellenza, risolto con il metric learning. Slide 50–59.</li>
</ol>
"""))

# ===================== PARTE 1 =====================

s(4, "Uncertainty, Calibration, and OOD", R("""<p>Divisoria della prima parte: quanto ci si può fidare della confidenza di una rete.</p>"""),
  kind='div', sec=("l31-calib", "Parte 1 · Incertezza e calibrazione", "slide 4–20"))

s(5, "Distribution Shift", R("""
<p>Due tipi di spostamento:</p>
<ul>
<li><b>Covariate shift</b>: cambia p(x), non cambiano p(y | x) e l'insieme delle etichette. Stesse classi, dominio diverso (meteo, sensore, stile, corruzioni). La risposta giusta è fra le classi note. Obiettivo: <b>robustezza e calibrazione</b> (prevedere bene e con una confidenza corretta). È il caso della <a href="#L30">L30</a>.</li>
<li><b>Semantic shift</b>: compaiono <b>classi nuove</b> al test. La risposta giusta non è nell'insieme delle etichette, quindi ogni previsione è sbagliata per costruzione. Obiettivo: <b>rilevare</b> e rifiutare l'input.</li>
</ul>
<ul>
<li><b>Near-OOD</b>: semanticamente vicino (CIFAR-10 contro CIFAR-100, razze di cane non viste). Difficile.</li>
<li><b>Far-OOD</b>: molto diverso (CIFAR-10 contro le cifre di SVHN, rumore). Di solito più facile, ma non facile.</li>
</ul>
<div class="box b"><b>Dal libro · {C35}, § 35.2</b><p>Il libro usa «out-of-distribution» nel senso del covariate shift: dati di test presi da un'altra regione dello spazio degli input, dove la generalizzazione non ha garanzie. Questa lezione aggiunge l'altro caso, le classi nuove, che il libro non tratta.</p></div>
"""))

s(6, "Related Problems", R("""
<table>
<tr><th>Problema</th><th>Dati di training</th><th>Al test</th></tr>
<tr><td>Anomaly detection</td><td>dati normali (una classe), a volte poche anomalie</td><td>segnalare deviazioni rare (difetti, intrusioni)</td></tr>
<tr><td>Open set recognition</td><td>K classi etichettate</td><td>classificare le K e rifiutare le sconosciute</td></tr>
<tr><td>OOD detection</td><td>K classi etichettate</td><td>separare ID da OOD e classificare gli ID</td></tr>
<tr><td>Outlier detection</td><td>nessuna divisione train/test</td><td>trovare gli outlier in un dataset dato</td></tr>
</table>
<p>Dalla rassegna di J. Yang et al. (IJCV 2024). <b>Nota</b> della slide: i confini fra questi problemi sono un po' sfumati. ID = in-distribution, i dati simili al training.</p>
"""))

s(7, "Aleatoric vs Epistemic Uncertainty", R("""
<ul>
<li><b>Aleatoria</b> (dei dati): rumore nel processo che genera i dati (sfocatura, occlusione, etichette ambigue). <b>Irriducibile</b>: più dati non aiutano. Esempio: un'immagine a bassa risoluzione e rumorosa, un «7» che sembra un «1».</li>
<li><b>Epistemica</b> (del modello): mancanza di conoscenza, pochi o nessun esempio in quella regione. <b>Riducibile</b> con più dati. Gli OOD sono il caso estremo: nessun dato di training.</li>
</ul>
<ul>
<li>La confidenza della softmax mescola le due e stima male entrambe.</li>
<li>L'OOD detection riguarda soprattutto l'incertezza <b>epistemica</b>.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Distinguere con un esempio: una foto mossa di un gatto è incertezza aleatoria (anche con un milione di foto la sfocatura resta); una radiografia di uno scanner mai visto è epistemica (con abbastanza esempi di quello scanner l'incertezza sparirebbe).</p></div>
"""))

s(8, "Confidence vs Calibration vs OOD", R("""
<p>Date le uscite del modello p̂(y | x), tre domande diverse:</p>
<ol>
<li><b>Accuratezza</b>: arg max p̂(y | x) è la classe giusta?</li>
<li><b>Calibrazione</b>: quando il modello dice 0,9, ha ragione il 90% delle volte?</li>
</ol>
<span class="f">ℙ(ŷ = y | p̂ = p) = p   per ogni p ∈ [0, 1]</span>
<ol start="3">
<li><b>OOD detection</b>: x viene dalla distribuzione di training?</li>
</ol>
<p>Un modello può essere perfettamente calibrato sui dati ID e inutile per l'OOD detection, e viceversa: sono proprietà indipendenti.</p>
"""))

s(9, "DNNs Are Over-Confident", R("""
<ul>
<li>Le reti profonde sono accurate ma sistematicamente <b>troppo sicure</b>.</li>
<li>Peggiorano la calibrazione: profondità, larghezza, BatchNorm, meno weight decay (Guo et al., ICML 2017).</li>
<li>Causa: l'addestramento continua a minimizzare la NLL anche dopo che l'accuratezza si è fermata, e lo fa <b>facendo crescere i logit</b>.</li>
</ul>
<p>Figura: istogramma della probabilità massima della softmax sul test; quasi tutti i campioni stanno vicino a 1. Linea rossa: accuratezza 0,75; linea tratteggiata: confidenza media 0,96. Il modello dice «96%» e ha ragione il 75% delle volte.</p>
<div class="box k"><b>Da saper fare</b><p>Spiegare il meccanismo: un esempio già classificato bene ha ancora loss −log p &gt; 0; per ridurla basta moltiplicare tutti i logit per un numero più grande, che non cambia l'argmax ma porta p verso 1. Sugli esempi di training funziona, sul test produce sicurezza ingiustificata.</p></div>
"""))

s(10, "Reliability Diagrams", R("""
<ul>
<li>Si raggruppano le previsioni di test per confidenza; in ogni gruppo si disegna l'<b>accuratezza</b> contro la <b>confidenza media</b>.</li>
<li>Calibrazione perfetta = la diagonale. Barre sotto la diagonale = sovraconfidenza.</li>
</ul>
<p>Figura: a sinistra un MLP non calibrato (ECE = 20,7%): le barre blu dell'accuratezza stanno molto sotto la diagonale, le parti rosa sono il «gap». A destra lo stesso modello dopo temperature scaling con T = 6,89 (ECE = 5,7%): le barre seguono quasi la diagonale.</p>
"""))

s(11, "Expected Calibration Error (ECE)", R("""
<p>Si dividono gli n campioni di test in M gruppi di confidenza B<sub>1</sub>, …, B<sub>M</sub>:</p>
<span class="f">ECE = ∑<sub>m=1</sub><sup>M</sup> (|B<sub>m</sub>| / n) · |acc(B<sub>m</sub>) − conf(B<sub>m</sub>)|</span>
<p>Media pesata (per numero di campioni) della distanza fra accuratezza e confidenza in ogni gruppo: la distanza delle barre dalla diagonale nel diagramma.</p>
<p><b>Problemi</b>:</p>
<ul>
<li>dipende dal numero di gruppi e da come si formano (stessa larghezza o stesso numero di campioni);</li>
<li>guarda solo la confidenza top-1, non tutta la distribuzione;</li>
<li><b>si può ingannare</b>: un modello che dà sempre come confidenza la sua accuratezza globale ha ECE ≈ 0 ed è inutile per ordinare i campioni (ha un solo gruppo);</li>
<li>stimatore distorto per test set piccoli.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Tre gruppi: 50 campioni con confidenza media 0,95 e accuratezza 0,80; 30 con 0,75 e 0,70; 20 con 0,55 e 0,60. ECE = 0,5 · 0,15 + 0,3 · 0,05 + 0,2 · 0,05 = 0,075 + 0,015 + 0,010 = 0,10.</p></div>
"""))

s(12, "Proper Scoring Rules: NLL and Brier", R("""
<p>Una regola di punteggio (una loss) è <b>propria</b> se il suo valore atteso è minimizzato prevedendo la distribuzione vera: non si può ingannare.</p>
<span class="f">NLL = −(1/n) ∑<sub>i</sub> log p̂(y<sub>i</sub> | x<sub>i</sub>)      BS = (1/n) ∑<sub>i</sub> ∑<sub>k</sub> (p̂(k | x<sub>i</sub>) − 1[y<sub>i</sub> = k])<sup>2</sup></span>
<ul>
<li><b>NLL</b>: è la solita cross-entropy con bersagli netti; <b>molto sensibile</b> agli errori sicuri (−log di un numero piccolo è enorme).</li>
<li><b>Brier</b>: limitato (fra 0 e 2), meno dominato da pochi errori estremi.</li>
</ul>
<p>Entrambi mescolano calibrazione e accuratezza.</p>
<div class="box w"><b>Attenzione: «ECE assumes you trained with a proper scoring rule»</b><p>La frase della slide è imprecisa: l'ECE è una metrica e non presuppone nulla sull'addestramento. Il senso corretto è il contrasto con la slide precedente: l'ECE <b>non</b> è una regola propria (si inganna con una confidenza costante), mentre NLL e Brier lo sono. Per questo si riportano insieme. Addestrare con una regola propria (la cross-entropy lo è) spinge verso probabilità calibrate, ma come mostra la slide 9 non lo garantisce su reti grandi.</p></div>
<div class="box k"><b>Da saper fare</b><p>Tre classi, classe vera 1, previsione (0,7; 0,2; 0,1): NLL = −log 0,7 ≈ 0,36; Brier = 0,3<sup>2</sup> + 0,2<sup>2</sup> + 0,1<sup>2</sup> = 0,14. Previsione sbagliata e sicura (0,01; 0,98; 0,01): NLL = −log 0,01 ≈ 4,6; Brier = 0,99<sup>2</sup> + 0,98<sup>2</sup> + 0,01<sup>2</sup> ≈ 1,94.</p></div>
<div class="box b"><b>Dal libro · Prince, cap. 5, § 5.5</b><p>Prince ricava la cross-entropy multiclasse come log-verosimiglianza negativa di una distribuzione categoriale prodotta dalla softmax: è la NLL di questa slide.</p></div>
"""))

s(13, "Post-hoc Calibration: Temperature Scaling", R("""
<p>Si impara <b>un solo scalare</b> T &gt; 0 su un validation set, con la rete congelata:</p>
<span class="f">p̂(y = k | x) = exp(z<sub>k</sub>/T) / ∑<sub>j</sub> exp(z<sub>j</sub>/T),   T* = arg min<sub>T</sub> NLL<sub>val</sub>(T)</span>
<p>z<sub>k</sub> sono i logit. Figura: gli stessi logit con T = 0,5, 1, 2, 5. T &gt; 1 <b>ammorbidisce</b> (le barre si appiattiscono), T &lt; 1 <b>affila</b> (la prima barra sale verso 1).</p>
<div class="box b"><b>Dal libro · {C12}</b><p>Il libro introduce la temperatura nella softmax dello strato d'uscita come il parametro che regola quanto «a punta», cioè quanto sicure, sono le previsioni. Il temperature scaling usa proprio quel parametro, scelto dopo l'addestramento.</p></div>
"""))

s(14, "Temperature Scaling", R("""
<ul>
<li>Dividere tutti i logit per T non cambia la classe più probabile: <b>l'accuratezza non cambia</b>.</li>
<li>T riscala solo la confidenza, che è ciò che serve contro la sovraconfidenza.</li>
<li>Alternative: Platt scaling (binario), vector e matrix scaling, histogram binning, regressione isotonica. Più complesse; con le reti profonde il temperature scaling è lo standard per la sua semplicità (vedi la guida di scikit-learn sulla calibrazione).</li>
<li><b>Limiti</b>: calibrato sul validation, nessuna garanzia sotto spostamenti al test; un solo T non può correggere errori che dipendono dall'input (è una scala globale).</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Logit (2, 1, 0): con T = 1 la softmax è (0,67; 0,24; 0,09); con T = 2 i logit diventano (1; 0,5; 0) e la softmax (0,51; 0,31; 0,19). La classe 1 resta la prima, la confidenza scende da 0,67 a 0,51.</p></div>
"""))

s(15, "Calibration Under Distribution Shift", R("""
<ul>
<li>Benchmark: immagini corrotte con severità crescente (sfocatura, rumore, …) e dati completamente OOD.</li>
<li>La calibrazione di <b>tutti</b> i metodi peggiora al crescere dello spostamento.</li>
<li>Temperature scaling: buono sui dati ID, peggiora presto sotto shift.</li>
<li><b>Ensemble</b>: i più robusti nello studio.</li>
</ul>
<p>Figura (Ovadia et al., NeurIPS 2019): accuratezza (in alto) ed ECE (in basso) in funzione dell'intensità dello shift su ImageNet, con box plot per metodo (vanilla, temperature scaling, ensemble, dropout, …): l'accuratezza scende e l'ECE sale per tutti.</p>
"""))

s(16, "Why Are DNNs Over-Confident Far From Training Data?", R("""
<p>Intuizione (Hein et al., CVPR 2019):</p>
<ul>
<li>una rete ReLU divide lo spazio degli input in <b>regioni lineari</b> (in ognuna la previsione è coerente); alcune sono <b>illimitate</b>;</li>
<li>lungo certe direzioni illimitate i logit <b>crescono linearmente</b>: più ci si allontana dai dati di training, più la rete è sicura;</li>
<li>come in una SVM, dove la distanza dal margine misura la sicurezza della previsione.</li>
</ul>
<p>Conseguenza: anche input completamente diversi dal training (far-OOD) possono avere confidenza altissima.</p>
<p>Figura: confini di decisione di un piccolo MLP su 3 classi gaussiane. Con lo zoom [−4, 4]<sup>2</sup> si vedono i dati e tre settori; con lo zoom [−40, 40]<sup>2</sup> i dati sono un puntino al centro e quasi tutto il piano è giallo, cioè probabilità massima vicina a 1.</p>
<div class="box k"><b>Da saper fare</b><p>Perché i logit crescono: in una regione lineare la rete è f(x) = Wx + b. Lungo una direzione u, f(x + αu) = f(x) + αWu: la differenza fra due logit cresce linearmente con α, quindi la softmax tende a 1 per la classe che cresce di più.</p></div>
"""))

s(17, "Beyond Post-hoc Calibration: Approximating Bayesian Uncertainty", R("""
<p>Definizione ideale dell'incertezza epistemica: la <b>media bayesiana</b> sui modelli, pesata dalla posteriori sui pesi:</p>
<span class="f">p(y | x, 𝒟) = ∫ p(y | x, θ) p(θ | 𝒟) dθ</span>
<p>Intrattabile per le reti profonde. Approssimazioni pratiche:</p>
<ul>
<li><b>MC Dropout</b> (Gal e Ghahramani, 2016): il dropout resta attivo al test, si fa la media di S passaggi casuali. Economico ma approssimazione grossolana della posteriori.</li>
<li><b>Deep Ensembles</b>: M reti con inizializzazioni e ordini dei dati diversi, media delle softmax. Il <b>disaccordo</b> fra i membri segnala incertezza epistemica.</li>
</ul>
<div class="box b"><b>Dal libro · Prince, cap. 9, § 9.3.2–9.3.5</b><p>Prince presenta ensembling, dropout e inferenza bayesiana come tecniche di regolarizzazione: l'ensemble fa la media di modelli diversi, il dropout è un ensemble implicito, l'approccio bayesiano è un ensemble infinito pesato dalla posteriori. Nelle note cita Lakshminarayanan et al. per il miglioramento di accuratezza, calibrazione e robustezza degli ensemble.</p></div>
"""))

s(18, "Deep Ensembles", R("""
<ul>
<li>Ricetta: (1) una regola di punteggio propria come loss, (2) facoltativamente addestramento avversario per smussare le previsioni, (3) <b>M ≈ 5</b> membri indipendenti.</li>
<li>I membri finiscono in minimi locali diversi della loss: i loro errori sono diversi.</li>
<li>Baseline forte e costante per calibrazione e shift.</li>
<li>Costo: <b>M volte</b> training e inferenza.</li>
</ul>
<p>Figura (Lakshminarayanan): gli stessi input entrano in M reti con inizializzazione e mescolamento dei dati diversi; le loro previsioni si combinano.</p>
<div class="box k"><b>Da saper fare</b><p>Due membri su un input OOD: uno dice (0,9; 0,1), l'altro (0,1; 0,9). La media (0,5; 0,5) è incerta, mentre ciascuno da solo era sicurissimo. Su un input ID entrambi dicono circa (0,9; 0,1) e la media resta sicura. Il disaccordo è il segnale.</p></div>
"""))

s(19, "Generative Models", R("""
<ul>
<li>Idea naturale: imparare p(x) sui dati ID e segnalare gli input a bassa verosimiglianza.</li>
<li><b>Fallisce</b>: un modello Glow addestrato su CIFAR-10 dà verosimiglianza più alta a SVHN che al test di CIFAR-10.</li>
<li>La verosimiglianza può essere dominata da statistiche di basso livello (le immagini lisce e semplici hanno punteggi alti), non dalla semantica.</li>
</ul>
<p>Figura (Choi et al., 2018): istogrammi della «negative bits per dimension» di un Glow addestrato su CIFAR-10. Più a destra = verosimiglianza più alta. SVHN (verde) sta più a destra di CIFAR-10 (blu): il modello trova le cifre «più probabili» delle immagini su cui è stato addestrato.</p>
<div class="box b"><b>Dal libro · Prince, cap. 16</b><p>Glow è un normalizing flow: il capitolo 16 di Prince spiega come questi modelli calcolano la verosimiglianza esatta di un'immagine. Avere una verosimiglianza esatta non basta: misura soprattutto quanto l'immagine è comprimibile, e le cifre su sfondo uniforme lo sono molto.</p></div>
"""))

s(20, "Summary", R("""
<ul>
<li>Tre domande: <b>accuratezza</b>, <b>calibrazione</b>, <b>OOD detection</b>.</li>
<li>Problemi: le reti moderne sono sovraconfidenti (si misura con diagrammi di affidabilità ed ECE); la sovraconfidenza nasce dalla classificazione illimitata, perché la distanza dal margine fa crescere la confidenza.</li>
<li>Metodi: temperature scaling come calibrazione post-hoc standard; ensemble come baseline più affidabile (ma costosa); modelli di densità e tecniche bayesiane eleganti in teoria ma spesso non competitivi in pratica.</li>
</ul>
"""))

# ===================== PARTE 2 =====================

s(21, "OOD Detection", R("""<p>Divisoria della seconda parte: punteggi per separare input noti e sconosciuti.</p>"""),
  kind='div', sec=("l31-ood", "Parte 2 · Rilevare gli input fuori distribuzione", "slide 21–33"))

s(22, "Problem Setup", R("""
<ul>
<li>Classificatore f addestrato sui dati ID 𝒟<sub>in</sub> con K classi.</li>
<li><b>Funzione punteggio</b> s(x): alta per gli ID, bassa per gli OOD (per esempio le probabilità d'uscita).</li>
<li>Un <b>detector</b> con soglia δ:</li>
</ul>
<span class="f">g(x) = ID se s(x) ≥ δ,   OOD se s(x) &lt; δ</span>
<ul>
<li>Se ID: si prevede arg max<sub>k</sub> f<sub>k</sub>(x), altrimenti si rifiuta.</li>
<li>δ si sceglie di solito sul validation per tenere una frazione fissa degli ID (per esempio TPR al 95%).</li>
<li>Scelte di progetto: metodi <b>post-hoc</b> che funzionano su qualunque rete già addestrata contro metodi che cambiano il training; spazio dei <b>logit</b> contro spazio delle <b>feature</b>.</li>
</ul>
"""))

s(23, "Evaluation Protocol", R("""
<ul>
<li><b>AUROC</b>: area sotto la curva ROC, al variare della soglia; è la probabilità che un ID scelto a caso abbia punteggio più alto di un OOD scelto a caso.</li>
<li><b>FPR@95TPR</b>: frazione di OOD accettati quando la soglia accetta il 95% degli ID. Più basso è meglio.</li>
</ul>
<p>Figura (classificatore addestrato su 6 classi, OOD = 4 classi tenute da parte): a sinistra gli istogrammi del punteggio (max softmax), blu gli ID e rosa gli OOD, molto sovrapposti, con la soglia δ al 95% di TPR vicino a 1; a destra la curva ROC, AUROC = 0,92 e FPR@95TPR = 34% (il punto rosso).</p>
<div class="box k"><b>Da saper fare</b><p>Leggere il numero: FPR@95TPR = 34% vuol dire che se si vuole accettare il 95% degli input buoni, si lasciano passare anche il 34% degli sconosciuti. Un AUROC di 0,92 sembra alto, ma nella zona che interessa (TPR alta) il detector è debole.</p></div>
"""))

s(24, "Baseline: Maximum Softmax Probability (MSP)", R("""
<span class="f">s<sub>MSP</sub>(x) = max<sub>k</sub> softmax(f(x))<sub>k</sub></span>
<ul>
<li>Osservazione (Hendrycks e Gimpel, ICLR 2017): gli ID classificati bene tendono ad avere MSP più alta dei mal classificati e degli OOD. Vale in genere anche per un modello mal calibrato: conta l'<b>ordine</b>, non il valore.</li>
<li>Baseline semplice e forte: nessun riaddestramento (post-hoc) e nessun dato extra.</li>
<li>Limite: la softmax è <b>invariante a traslazioni</b> dei logit, quindi butta via l'informazione di <b>grandezza</b>.</li>
<li>Variante: il <b>max logit</b> max<sub>k</sub> f<sub>k</sub>(x), che la conserva.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Logit (10, 9, 0) e (2, 1, −8) hanno la stessa softmax (circa 0,73; 0,27; 0,00), perché differiscono di una costante. Il max logit li distingue (10 contro 2): il primo input attiva molto la rete, il secondo poco, ed è un indizio di OOD che la MSP non vede.</p></div>
"""))

s(25, "ODIN: Intuition", R("""
<p>ODIN (Liang, Li, Srikant, ICLR 2018) aggiunge due trucchi alla soglia sulla softmax:</p>
<ol>
<li><b>Temperature scaling con T grande</b> (per esempio T = 1000). Qui non per calibrare: con T grande la MSP dipende da quanto il logit massimo domina gli altri, e questo separa meglio ID e OOD.</li>
<li><b>Preprocessing dell'input</b>: una piccola perturbazione che aumenta il punteggio softmax. Gli ID rispondono di più (gradiente rispetto all'input più grande), quindi dopo la perturbazione la distanza fra ID e OOD cresce.</li>
</ol>
"""))

s(26, "ODIN: The Method", R("""
<ul>
<li>Softmax con temperatura: S<sub>i</sub>(x; T) = exp(f<sub>i</sub>(x)/T) / ∑<sub>j</sub> exp(f<sub>j</sub>(x)/T),  S<sub>ŷ</sub>(x; T) = max<sub>i</sub> S<sub>i</sub>(x; T).</li>
<li>Perturbazione dell'input, un passo di gradiente (come FGSM, <a href="#L14">L14</a>, ma verso <b>più</b> confidenza):</li>
</ul>
<span class="f">x̃ = x − ε sign(−∇<sub>x</sub> log S<sub>ŷ</sub>(x; T))</span>
<ul>
<li>Detector: OOD se S<sub>ŷ</sub>(x̃; T) ≤ δ, ID altrimenti.</li>
<li>Costo: un passaggio in avanti e uno all'indietro in più per input.</li>
</ul>
<p>Il segno: −∇ log S è il gradiente della loss «−log S»; sottrarre ε · sign di quel gradiente fa scendere la loss, cioè salire S.</p>
"""))

s(27, "ODIN: Results", R("""
<p>Figura: la Tabella 2 di Liang et al. (2018), Baseline (MSP) / ODIN su DenseNet-BC. Per CIFAR-10 come ID e TinyImageNet (crop) come OOD, FPR al 95% di TPR scende da 34,7% a 4,3%; per gli altri OOD (TinyImageNet ridimensionato, LSUN, uniforme, gaussiano) i miglioramenti sono simili. Con CIFAR-100 come ID i numeri sono molto peggiori per entrambi (per esempio 67,8/26,9 sullo stesso OOD).</p>
<p>Nella didascalia della tabella: T = 1000 per tutti gli esperimenti; ε scelto su un validation separato, diverso dagli OOD di test (0,0014 per CIFAR-10, 0,002 per CIFAR-100).</p>
"""))

s(28, "OOD Evaluation", R("""
<ul>
<li>T, ε (e δ) vanno scelti su un validation che contiene campioni <b>della stessa distribuzione OOD del test</b>.</li>
<li>In pratica non si sa quale OOD si incontrerà: la maggior parte dei risultati sperimentali è <b>gonfiata</b> da questa pratica.</li>
<li>Si possono anche scegliere gli iperparametri solo sugli ID (per esempio rifiutare il 5% degli ID).</li>
</ul>
<p>È un avvertimento importante per leggere le tabelle degli articoli: se gli iperparametri sono scelti vedendo l'OOD, il problema non è più davvero «sconosciuto».</p>
"""))

s(29, "Feature-Space Methods: Mahalanobis Distance", R("""
<ul>
<li>Si stimano gaussiane per classe con <b>covarianza condivisa</b> sulle feature del penultimo strato h(x):</li>
</ul>
<span class="f">μ<sub>c</sub> = (1/N<sub>c</sub>) ∑<sub>i: y<sub>i</sub>=c</sub> h(x<sub>i</sub>),   Σ = covarianza condivisa</span>
<ul>
<li>Punteggio = distanza dalla classe più vicina:</li>
</ul>
<span class="f">s(x) = max<sub>c</sub> −(h(x) − μ<sub>c</sub>)<sup>⊤</sup> Σ<sup>−1</sup> (h(x) − μ<sub>c</sub>)</span>
<p>Figura (Lee et al., 2018): AUROC con pochi dati di training (da 5 mila a 50 mila), per SVHN e TinyImageNet come OOD: Mahalanobis (blu) sopra ODIN (giallo) e baseline (rosso), con il distacco più grande proprio quando i dati sono pochi.</p>
<div class="box k"><b>Da saper fare</b><p>In 2D con Σ = diag(1, 4), μ = (0, 0), h = (2, 2): distanza (2·2)/1 + (2·2)/4 = 4 + 1 = 5, mentre l'euclidea al quadrato è 8. La Mahalanobis pesa meno le direzioni in cui i dati variano naturalmente molto.</p></div>
"""))

s(30, "Non-Parametric: Deep Nearest Neighbours", R("""
<ul>
<li>Mahalanobis presuppone cluster di classe gaussiani.</li>
<li><b>Punteggio KNN</b> (Sun et al., ICML 2022): si normalizzano le feature, z = h(x)/‖h(x)‖, poi</li>
</ul>
<span class="f">s(x) = −‖z − z<sub>(k)</sub>‖<sub>2</sub></span>
<p>dove z<sub>(k)</sub> è la k-esima feature di training normalizzata più vicina.</p>
<ul>
<li>Nessuna ipotesi sulla distribuzione. Funziona bene con feature addestrate in modo contrastivo, che di solito sono «poco gaussiane».</li>
</ul>
<div class="box b"><b>Dal libro · {C30}</b><p>Le feature normalizzate sull'ipersfera sono quelle dell'apprendimento contrastivo (§ 30.10): esempi simili vicini, diversi lontani. In quello spazio la distanza dal k-esimo vicino misura direttamente quanto un input è «nuovo» rispetto a ciò che la rete ha visto.</p></div>
"""))

s(31, "Activation Shaping: ReAct", R("""
<ul>
<li>Osservazione: alcuni input OOD provocano <b>attivazioni anormalmente grandi</b> in poche unità del penultimo strato.</li>
<li>Rimedio: tagliare le attivazioni prima dell'ultimo strato lineare:</li>
</ul>
<span class="f">h̄(x) = min(h(x), c)</span>
<p>con c a un percentile alto (per esempio il 90°) delle attivazioni ID. Quasi nessun effetto sull'accuratezza ID, perché le attivazioni ID sono poco toccate dal taglio.</p>
<ul>
<li>Poi si calcola l'<b>energy score</b> (un'alternativa alla softmax) sui logit corretti.</li>
<li>Post-hoc.</li>
</ul>
<div class="box x"><b>Approfondimento</b><p>L'energy score è log ∑<sub>k</sub> exp(f<sub>k</sub>(x)) (il negativo dell'energia): una versione «morbida» del max logit, che come lui conserva la grandezza dei logit che la softmax butta via (slide 24).</p></div>
"""))

s(32, "Training-Time: Outlier Exposure", R("""
<ul>
<li>Se si hanno dati anomali, li si usa in addestramento.</li>
<li>Un dataset ausiliario 𝒟<sub>out</sub> di OOD (di solito una grande collezione generica, disgiunta dagli OOD di test):</li>
</ul>
<span class="f">ℒ = 𝔼<sub>(x,y)∼𝒟<sub>in</sub></sub>[−log p̂(y | x)] + λ 𝔼<sub>x∼𝒟<sub>out</sub></sub>[H(𝒰, p̂(· | x))]</span>
<p>H(𝒰, ·) è la cross-entropy verso la distribuzione uniforme: sugli outlier la rete deve dare probabilità uguali a tutte le classi.</p>
<ul>
<li>Il modello impara a essere incerto sugli «sconosciuti generici», e questo generalizza a OOD mai visti.</li>
<li>Limiti: serve un insieme di outlier buono e vario; rischio di adattarsi al suo stile.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Con K = 10 classi, H(𝒰, p̂) = −(1/10) ∑<sub>k</sub> log p̂<sub>k</sub>: vale log 10 ≈ 2,30 (il minimo) se p̂ è uniforme, e cresce se la rete è sicura su qualche classe. Se una classe ha 0,9 e le altre 0,011, vale circa 4,07.</p></div>
"""))

s(33, "OOD Methods: Summary", R("""
<table>
<tr><th>Metodo</th><th>Spazio</th><th>Riaddestra?</th><th>Dati extra</th><th>Costo / note</th></tr>
<tr><td>MSP / max logit</td><td>logit</td><td>no</td><td>no</td><td>gratis</td></tr>
<tr><td>ODIN</td><td>logit</td><td>no</td><td>no</td><td>+1 passaggio avanti e indietro</td></tr>
<tr><td>ReAct</td><td>feature</td><td>no</td><td>no</td><td>gratis, servono statistiche ID</td></tr>
<tr><td>Mahalanobis</td><td>feature</td><td>no</td><td>statistiche ID</td><td>ipotesi gaussiana</td></tr>
<tr><td>KNN</td><td>feature</td><td>no</td><td>banca di feature ID</td><td>memoria + ricerca dei vicini</td></tr>
<tr><td>Outlier Exposure</td><td>logit</td><td>sì</td><td>outlier ausiliari</td><td>costo di training</td></tr>
<tr><td>Deep Ensembles</td><td>logit</td><td>sì</td><td>no</td><td>M volte training e test</td></tr>
</table>
<p><b>Nota</b>: tutti i metodi possono usare dati OOD di validation per scegliere gli iperparametri (vedi slide 28).</p>
"""))

# ===================== PARTE 3 =====================

s(34, "Open World Recognition in Computer Vision", R("""<p>Divisoria della terza parte: classi sconosciute in classificazione, detection, segmentazione.</p>"""),
  kind='div', sec=("l31-open", "Parte 3 · Riconoscimento open world", "slide 34–49"))

s(35, "Closed vs Open World", R("""
<ul>
<li><b>Ipotesi di mondo chiuso</b>: ogni input di test appartiene a una classe di training; il modello deve solo scegliere quale.</li>
<li><b>Ipotesi di mondo aperto</b>: gli input possono venire da classi mai viste; il modello deve anche decidere <b>se conosce</b> la classe. Non ci si aspetta che generalizzi alle classi ignote: ci si aspetta che <b>riconosca la propria ignoranza</b>.</li>
</ul>
<p>La maggior parte dei benchmark è chiusa; la maggior parte degli usi reali è aperta. E molte valutazioni «open world» degli articoli contengono trucchi da mondo chiuso, almeno per scegliere gli iperparametri.</p>
"""))

s(36, "Vision Problems by “Openness”", R("""
<p>Figura (Boult et al., AAAI 2019): problemi di visione su un asse da chiuso ad aperto.</p>
<ul>
<li><b>classificazione multiclasse</b>: training e test dalle stesse classi note;</li>
<li><b>verifica facciale</b>: un'identità dichiarata, e la possibilità di impostori;</li>
<li><b>detection</b>: una classe, e tutto il resto del mondo è negativo;</li>
<li><b>open set recognition</b>: più classi note e molte sconosciute (i punti interrogativi attorno agli animali).</li>
</ul>
"""))

s(37, "Known Knowns, Known Unknowns, Unknown Unknowns", R("""
<ul>
<li><b>Known knowns</b>: le classi di training, riconosciute con alta confidenza.</li>
<li><b>Known unknowns</b>: negativi o sfondo visti in training ed etichettati esplicitamente «nessuna delle precedenti» (i riquadri di sfondo nella detection, i dati di Outlier Exposure).</li>
<li><b>Unknown unknowns</b>: mai visti, mai etichettati, nessun esempio. Il caso pericoloso: spesso previsti con alta confidenza come una classe nota.</li>
<li>Obiettivo dell'open set recognition: minimizzare gli errori sulle known knowns e <b>rifiutare</b> le unknown unknowns.</li>
</ul>
"""))

s(38, "Open Space Risk", R("""
<ul>
<li>I classificatori standard hanno regioni <b>illimitate</b>: un modello lineare etichetta «cane» metà dello spazio.</li>
<li><b>Open space risk</b>: la frazione di spazio etichettato come positivo che sta lontano da qualunque dato.</li>
<li>OSR = minimizzare il rischio empirico + l'open space risk.</li>
</ul>
<p>Figura (Scheirer et al., TPAMI 2013, 1-vs-set machine): i quadrati sono immagini di training, gli ovali di test; la classe «dog» è circondata da classi note (frog, birds) e sconosciute (owl, raccoon, «?»). Il piano A di una SVM massimizza il margine ma lascia a «dog» un semispazio intero, quasi tutto vuoto; la 1-vs-set machine aggiunge un secondo piano Ω e chiude la regione.</p>
"""))

s(39, "Unbounded Decision Regions in Practice", R("""
<p>Figura (Boult et al., 2019): (a) un modello a quattro classi visto da vicino, con le classi colorate attorno ai dati; (b) lo stesso con lo zoom indietro: lo «spazio chiuso» originale è un piccolo riquadro, e tutto il resto del piano (lo spazio aperto, pieno di «?») è comunque assegnato a una delle classi note. Anche i punti infinitamente lontani ricevono un'etichetta.</p>
<p>È lo stesso fenomeno della figura delle reti ReLU della slide 16.</p>
"""))

s(40, "Known Unknowns: Background Class and Objectosphere", R("""
<p>Caso facile: se si hanno known unknowns (un dataset OOD), si addestra con loro, come una classe di sfondo ausiliaria.</p>
<ul>
<li><b>Entropic open-set loss</b>: per le known unknowns, softmax uniforme (come Outlier Exposure).</li>
<li><b>Objectosphere loss</b>: in più agisce sulla <b>norma delle feature</b>: per i noti ‖h(x)‖ ≥ ξ, per le known unknowns ‖h(x)‖ → 0.</li>
<li>Osservazione: gli sconosciuti tendono ad avere norme delle feature più piccole; la loss lo rende esplicito.</li>
<li>Limite: si impara a rifiutare solo sconosciuti che <b>somigliano</b> all'insieme di sfondo.</li>
</ul>
<p>Dhamija, Günther, Boult, «Reducing Network Agnostophobia», NeurIPS 2018.</p>
"""))

s(41, "Objectosphere: Feature Space", R("""
<p>Figura (Dhamija et al., 2018): feature 2D di una rete LeNet++ addestrata sulle 10 cifre di MNIST. (a) solo softmax: i noti formano raggi colorati, gli sconosciuti (lettere, punti neri) si sovrappongono ai raggi; (b) con la classe di sfondo e (c) con la Objectosphere loss gli sconosciuti finiscono vicino all'origine, separati. Sotto, gli istogrammi della probabilità softmax di noti e sconosciuti; (d) la curva open-set (tasso di classificazione corretta contro falsi positivi sugli sconosciuti), dove Objectosphere sta sopra.</p>
"""))

s(42, "Without Known Unknowns: OpenMax", R("""
<ul>
<li>Si sostituisce lo strato softmax con uno strato consapevole dell'open set.</li>
<li>Per ogni classe: il <b>vettore medio delle attivazioni</b> (MAV) degli esempi di training classificati bene.</li>
<li>Si adatta una distribuzione di <b>Weibull</b> alle distanze più grandi dal MAV. La Weibull viene dalla <b>teoria dei valori estremi</b>: stima la probabilità di eventi nelle code («qual è la probabilità di un terremoto più forte di tutti quelli visti finora?»).</li>
<li>Al test la Weibull sposta massa di probabilità dalle classi note a una classe <b>sconosciuta</b>.</li>
<li>Spazio aperto limitato senza dati sconosciuti in training.</li>
</ul>
<p>Figura (Bendale e Boult, CVPR 2016): F-measure su ImageNet open set al variare della soglia: OpenMax (rosso) sopra la softmax con soglia (blu) per tutte le soglie.</p>
"""))

s(43, "“A Good Closed-Set Classifier Is All You Need?”", R("""
<p><b>Regola generale</b>: un classificatore chiuso migliore, senza modifiche, ha prestazioni open world migliori di un classificatore peggiore con tecniche specifiche.</p>
<ul>
<li>Studio su larga scala dei metodi di open set recognition (Vaze, Han, Vedaldi, Zisserman, ICLR 2022).</li>
<li>Risultato: le prestazioni OSR sono fortemente <b>correlate con l'accuratezza chiusa</b>.</li>
<li>Una baseline ben addestrata (augmentation moderne, addestramenti più lunghi, label smoothing…) con il punteggio max logit eguaglia o batte i metodi OSR dedicati.</li>
</ul>
<p>Messaggio pratico: prima di inventare un detector, si addestri bene il classificatore.</p>
"""))

s(44, "Task Example: Open-World Object Detection", R("""
<ul>
<li>I detector sono addestrati a trattare gli oggetti non etichettati come <b>sfondo</b>.</li>
<li><b>Open-world object detection</b> (OWOD):
<ol>
<li>rilevare gli oggetti noti e localizzare quelli ignoti, etichettati «unknown»;</li>
<li>un oracolo (un umano) etichetta poi alcune classi ignote;</li>
<li>il detector le impara in modo incrementale, senza dimenticare le vecchie.</li>
</ol></li>
<li><b>ORE</b>: clustering contrastivo delle feature delle classi, auto-etichettatura delle proposte ignote della RPN (<a href="#L19">L19</a>), identificazione degli ignoti basata sull'energia.</li>
</ul>
<p>Figura (Joseph et al., CVPR 2021): previsioni di ORE dopo il primo compito; elefante, mela, banana e zebra non sono ancora stati introdotti e vengono rilevati come «unknown»; una giraffa è scambiata per un cavallo (un limite del metodo).</p>
"""))

s(45, "Task Example: Anomaly Segmentation for Driving", R("""
<ul>
<li>La segmentazione semantica ha un insieme fisso di etichette.</li>
<li>Le strade vere contengono ostacoli fuori da quell'insieme: carichi persi, animali, detriti.</li>
<li>Compito: produrre per ogni pixel un <b>punteggio di anomalia</b> oltre alla segmentazione.</li>
<li>Metriche: AUPR e FPR95 a livello di pixel, più metriche a livello di componente (ogni oggetto anomalo è stato trovato?).</li>
<li>Metodi: MSP, max logit ed energy <b>per pixel</b> sono le baseline standard.</li>
</ul>
<p>Figura (benchmark SegmentMeIfYouCan): strade con animali e oggetti estranei e le mappe di anomalia, che si accendono sull'ostacolo.</p>
"""))

s(46, "Task Example: Discovering New Categories", R("""
<p>Dopo aver riconosciuto gli ignoti, il passo naturale è <b>raggrupparli</b> in classi nuove.</p>
<ul>
<li><b>Novel Class Discovery</b> (NCD): un insieme etichettato di classi note più un insieme non etichettato che contiene <b>solo</b> classi nuove; si raggruppano le nuove usando la conoscenza trasferita dalle note.</li>
<li><b>Generalized Category Discovery</b> (GCD): l'insieme non etichettato contiene classi note <b>e</b> nuove (il caso realistico). Ricetta tipica: feature contrastive autosupervisionate e supervisionate, poi k-means semi-supervisionato.</li>
<li>Gli ignoti rilevati diventano candidati a dati etichettati.</li>
</ul>
<div class="box b"><b>Dal libro · {C30}</b><p>Le feature autosupervisionate e contrastive del capitolo 30 raggruppano immagini simili anche senza etichette: è ciò che rende possibile il clustering delle classi nuove.</p></div>
"""))

s(47, "Open-Vocabulary", R("""
<ul>
<li>I VLM (CLIP, <a href="#L24">L24</a>) classificano per similarità con prompt testuali: l'insieme delle etichette si può cambiare al test.</li>
<li>Detector e segmentatori open vocabulary (ViLD, OWL-ViT, Grounding DINO) seguono la stessa idea.</li>
<li>Questo allarga il vocabolario, ma al momento dell'inferenza l'insieme dei prompt è <b>comunque chiuso</b>: un oggetto non in lista finisce nel prompt più simile, e la domanda «non è nessuna delle mie classi?» resta.</li>
<li>I VLM danno buone feature per l'OOD detection: per esempio il punteggio dato dalla massima similarità coseno con i prompt delle classi (Ming et al., NeurIPS 2022).</li>
</ul>
<div class="box b"><b>Dal libro · {C51}, § 51.3</b><p>Il libro spiega la classificazione zero-shot di CLIP: si codificano i nomi delle classi come frasi e si sceglie quella più vicina all'immagine nello spazio congiunto. «Più vicina» c'è sempre, anche quando nessuna è giusta: è il limite segnalato dalla slide.</p></div>
"""))

s(48, "Face Recognition", R("""
<ul>
<li>Training: migliaia di identità.</li>
<li>Uso: persone diverse, mai viste. Ogni identità di test è una «classe sconosciuta».</li>
<li>Soluzione: <b>non</b> classificare le identità. Si impara un <b>embedding</b> in cui stessa identità → vicini, identità diverse → lontani, e una soglia sulla similarità decide «stessa / diversa / sconosciuta».</li>
<li>La qualità dipende da quanto sono <b>compatte</b> le classi nello spazio dell'embedding → loss con margine.</li>
</ul>
"""))

s(49, "Summary", R("""
<ul>
<li>Open world = classi ignote al test. I classificatori standard hanno regioni di decisione illimitate (open space risk).</li>
<li>Le known unknowns si possono usare in training (classe di sfondo, Objectosphere, Outlier Exposure).</li>
<li>Le unknown unknowns richiedono decisioni limitate o basate su distanze (OpenMax, KNN, Mahalanobis).</li>
<li>Un buon classificatore chiuso è una buona baseline open set.</li>
<li>Compiti open world in visione: detection open world, segmentazione di anomalie, scoperta di categorie.</li>
</ul>
"""))

# ===================== PARTE 4 =====================

s(50, "Face Recognition with ArcFace", R("""<p>Divisoria della quarta parte: il riconoscimento facciale come problema open set, risolto con il metric learning.</p>"""),
  kind='div', sec=("l31-face", "Parte 4 · Riconoscimento facciale con ArcFace", "slide 50–59"))

s(51, "Face Recognition Tasks", R("""
<table>
<tr><th>Compito</th><th>Domanda</th><th>Esempio</th></tr>
<tr><td>Verifica (1:1)</td><td>queste due facce sono la stessa persona?</td><td>sblocco del telefono, varco passaporti</td></tr>
<tr><td>Identificazione chiusa (1:N)</td><td>quale degli N iscritti è?</td><td>tag delle foto in un album di famiglia</td></tr>
<tr><td>Identificazione aperta (1:N + rifiuto)</td><td>è uno degli N iscritti, e quale?</td><td>controllo accessi</td></tr>
</table>
<ul>
<li>Componenti: un embedding del volto f(x) ∈ ℝ<sup>d</sup> e una similarità cos(f(x<sub>1</sub>), f(x<sub>2</sub>)).</li>
<li>Identificazione open set quando al test compaiono volti nuovi.</li>
</ul>
"""))

s(52, "The Face Recognition Pipeline", R("""
<ul>
<li><b>Allineamento</b>: si eliminano rotazione nel piano e scala, così la CNN vede volti orientati in modo canonico.</li>
<li><b>Backbone</b>: tipo ResNet, uscita normalizzata L2.</li>
</ul>
<p><b>Training</b>: softmax + cross-entropy sulle identità note, con il margine di ArcFace.</p>
<p><b>Test</b>:</p>
<ul>
<li>le identità di training sono <b>disgiunte</b> da quelle di test: lo strato di classificazione usato in training <b>si butta via</b>;</li>
<li><b>aggiungere un'identità</b>: si salva l'embedding (template) di ogni persona nota; il riconoscimento è il template più vicino più una soglia.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Iscrivere una persona nuova non richiede riaddestramento: si calcola f(x) di una sua foto e lo si salva. È la differenza fondamentale con un classificatore, che per una classe nuova dovrebbe cambiare lo strato d'uscita.</p></div>
"""))

s(53, "Limits of Plain Supervised Features", R("""
<ul>
<li>Le feature della softmax sono separabili, ma la varianza dentro la classe può essere grande.</li>
<li>Il matching open set ha bisogno di <b>margini vuoti</b> fra le classi.</li>
<li><b>Metric loss</b> (contrastiva, triplet/FaceNet): servono il mining delle coppie, convergenza lenta.</li>
<li><b>Margin loss</b>: si classificano le identità e si impone la compattezza.</li>
</ul>
<p>Figura: due classi con pesi W<sub>1</sub> (blu) e W<sub>2</sub> (rosso) su un arco. Con la softmax normalizzata i punti delle due classi arrivano fino al confine; con il margine angolare additivo c'è una fascia grigia vuota («margin») fra le due.</p>
<div class="box b"><b>Dal libro · {C30}, § 30.10</b><p>Il libro presenta la loss contrastiva e la triplet loss come i casi in cui si aggiunge un margine: i negativi devono stare più lontani dei positivi di almeno una quantità fissa. ArcFace porta la stessa idea dentro una loss di classificazione, senza dover scegliere coppie o triplette.</p></div>
"""))

s(54, "From Softmax to the Hypersphere", R("""
<p>Il logit della classe j per la feature x<sub>i</sub> con pesi W<sub>j</sub> dipende da norme e angolo:</p>
<span class="f">W<sub>j</sub><sup>⊤</sup>x<sub>i</sub> = ‖W<sub>j</sub>‖ ‖x<sub>i</sub>‖ cos θ<sub>j</sub></span>
<p>Si normalizzano pesi (‖W<sub>j</sub>‖ = 1) e feature (‖x<sub>i</sub>‖ = 1): conta solo l'<b>angolo</b> θ<sub>j</sub>, e gli embedding stanno su un'<b>ipersfera</b>. Si riscala con una costante s: logit = s cos θ<sub>j</sub>.</p>
<span class="f">L<sub>norm</sub> = −log [e<sup>s cos θ<sub>y<sub>i</sub></sub></sup> / (e<sup>s cos θ<sub>y<sub>i</sub></sub></sup> + ∑<sub>j≠y<sub>i</sub></sub> e<sup>s cos θ<sub>j</sub></sup>)]</span>
<p>NormFace (Wang et al., ACM MM 2017).</p>
<div class="box k"><b>Da saper fare</b><p>Perché serve s: i coseni stanno fra −1 e 1. Con 1000 classi e s = 1, anche con cos θ<sub>y</sub> = 1 e tutti gli altri a 0 la probabilità della classe giusta è e / (e + 999) ≈ 0,003: la loss non può scendere. Con s = 64 diventa praticamente 1.</p></div>
<div class="box x"><b>Approfondimento: dimensione dell'ipersfera</b><p>La slide scrive «N-dimensional hypersphere»: con feature in ℝ<sup>d</sup> i vettori di norma 1 formano l'ipersfera unitaria di ℝ<sup>d</sup>, una superficie di dimensione d − 1 (in ℝ<sup>3</sup> è la sfera, una superficie bidimensionale). N qui non è il numero di campioni della slide 57.</p></div>
"""))

s(55, "Adding a Margin", R("""
<p>Per aggiungere un margine m si sostituisce il logit della classe giusta cos θ<sub>y<sub>i</sub></sub>:</p>
<table>
<tr><th>Loss</th><th>Logit bersaglio</th><th>Tipo di margine</th></tr>
<tr><td>SphereFace (A-Softmax)</td><td>cos(mθ)</td><td>angolare moltiplicativo; serve un aggiustamento a tratti e un annealing</td></tr>
<tr><td>CosFace / AM-Softmax</td><td>cos θ − m</td><td>additivo sul coseno</td></tr>
<tr><td>ArcFace</td><td>cos(θ + m)</td><td>additivo sull'<b>angolo</b></td></tr>
</table>
<p>Visione unificata (margine combinato): cos(m<sub>1</sub>θ + m<sub>2</sub>) − m<sub>3</sub>.</p>
<p>Prende il posto del margine della triplet loss (<a href="#L21">L21</a>). La differenza: qui il margine vive sull'ipersfera, quindi lo si pensa come un <b>angolo</b> invece che come una distanza ordinaria.</p>
<div class="box k"><b>Da saper fare</b><p>Con θ = 30° (cos = 0,866) e m = 0,5 rad (circa 28,6°): ArcFace usa cos(58,6°) ≈ 0,52; CosFace con m = 0,35 usa 0,866 − 0,35 ≈ 0,52. Il logit della classe giusta viene abbassato apposta: per vincere comunque, la rete deve portare θ molto più vicino a 0, cioè compattare la classe.</p></div>
"""))

s(56, "Geometry of the Margins", R("""
<p>Figura: confini di decisione fra due classi nel piano (θ<sub>1</sub>, θ<sub>2</sub>), angoli rispetto a W<sub>1</sub> e W<sub>2</sub>. Area blu: classe 1; area rosa: classe 2; fascia bianca: il margine, dove nessuna classe è soddisfatta.</p>
<ul>
<li><b>Softmax normalizzata</b>: un unico confine θ<sub>1</sub> = θ<sub>2</sub>, nessun margine;</li>
<li><b>SphereFace</b> (mθ<sub>1</sub> = θ<sub>2</sub>, m = 1,35): una fascia a cuneo, stretta vicino all'origine e larga lontano;</li>
<li><b>CosFace</b> (cos θ<sub>1</sub> − m = cos θ<sub>2</sub>, m = 0,35): confini curvi, la larghezza in angolo cambia;</li>
<li><b>ArcFace</b> (θ<sub>1</sub> + m = θ<sub>2</sub>, m = 0,5): due rette parallele, fascia di <b>larghezza costante in angolo</b>.</li>
</ul>
<p>Solo ArcFace ha la stessa separazione angolare ovunque.</p>
"""))

s(57, "The ArcFace Loss", R("""
<span class="f">L<sub>ArcFace</sub> = −(1/N) ∑<sub>i=1</sub><sup>N</sup> log [e<sup>s cos(θ<sub>y<sub>i</sub></sub> + m)</sup> / (e<sup>s cos(θ<sub>y<sub>i</sub></sub> + m)</sup> + ∑<sub>j≠y<sub>i</sub></sub> e<sup>s cos θ<sub>j</sub></sup>)]</span>
<ul>
<li>θ<sub>y<sub>i</sub></sub>: angolo fra la feature normalizzata e il centro normalizzato della sua classe (il vettore di pesi W<sub>y<sub>i</sub></sub>).</li>
<li>Il margine m si somma direttamente all'angolo: sull'ipersfera unitaria angolo = <b>distanza geodetica</b> (la lunghezza dell'arco), quindi il margine è uno spazio geodetico costante fra le classi.</li>
</ul>
<div class="box k"><b>Da saper fare</b><p>Scrivere ArcFace partendo dalla cross-entropy: (1) normalizzare x e W, (2) logit = s cos θ<sub>j</sub>, (3) per la sola classe giusta sostituire cos θ<sub>y</sub> con cos(θ<sub>y</sub> + m), (4) softmax e cross-entropy come al solito. Al test si butta W e si usa la similarità coseno fra embedding.</p></div>
"""))

s(58, "Extensions: Noise and Quality", R("""
<ul>
<li><b>Sub-center ArcFace</b>: i grandi dataset presi dal web hanno etichette rumorose. Si usano K sotto-centri per classe: i campioni puliti si raccolgono in un sotto-centro dominante, quelli rumorosi negli altri.</li>
<li><b>Margini che tengono conto della qualità</b>: volti di bassa qualità (sfocati, pose estreme, bassa risoluzione) non dovrebbero essere forzati in cluster stretti.
<ul>
<li><b>MagFace</b>: la norma della feature diventa un indicatore di qualità, con un margine che dipende dalla norma;</li>
<li><b>AdaFace</b>: il margine si adatta usando la norma come stima della qualità dell'immagine.</li>
</ul></li>
</ul>
<p>Nota la somiglianza con Objectosphere: norma della feature ≈ «quanto il modello riconosce questo input». Embedding con norma bassa sono probabilmente OOD.</p>
"""))

s(59, "Limits: Thresholds, Calibration, and Bias", R("""
<ul>
<li>Una sola soglia globale dà tassi d'errore diversi per gruppi di persone diversi: i tassi di falso match variano con le caratteristiche demografiche, e l'entità della differenza dipende dall'algoritmo.</li>
<li>È un <b>problema di calibrazione</b>: lo stesso punteggio di similarità non vuol dire la stessa probabilità di match per ogni sottopopolazione.</li>
<li>Rimedi: dati di training bilanciati, calibrazione dei punteggi per gruppo o post-hoc, riportare i tassi d'errore per gruppo.</li>
</ul>
<p>Fonte: NIST, «Face Recognition Vendor Test Part 3: Demographic Effects», NISTIR 8280, 2019. Collega la fine della lezione all'inizio: anche qui il problema è che un numero (una similarità) non significa quello che sembra.</p>
"""))

# ===================== CONCLUSIONI =====================

s(60, "Conclusions", R("""<p>Divisoria finale.</p>"""),
  kind='div', sec=("l31-concl", "Conclusioni", "slide 60–61"))

s(61, "Take-Home Messages", R("""
<ul>
<li><b>Calibrazione</b>: le reti moderne sono sovraconfidenti. Si misura e si mitiga con tecniche semplici. Va tenuta presente ogni volta che servono vere probabilità.</li>
<li><b>OOD detection</b>: le baseline post-hoc sono semplici e diffuse.</li>
<li><b>Open world</b>: le classi ignote sono la norma nell'uso reale. Limitare lo spazio aperto, usare le known unknowns quando ci sono, partire da un buon modello chiuso.</li>
<li><b>Riconoscimento facciale</b>: open set per costruzione. Metric learning sull'ipersfera con margine angolare additivo (ArcFace): classi compatte e similarità su cui mettere una soglia.</li>
</ul>
"""))
