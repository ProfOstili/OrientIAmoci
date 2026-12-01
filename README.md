# OrientIAmoci

Animazione dei ragazzi di ogni classe (immagini create con l'IA) per l'orientamento.
I ragazzi passeggiano su un prato; cliccandone uno la "telecamera" fa lo zoom su di lui,
il ragazzo si ferma, saluta con il suo nome (e soprannome) e poi riprende a camminare.

## Come si apre
Doppio clic su `index.html`: funziona offline in qualsiasi browser, non serve internet.
- In alto si sceglie la classe (o "Tutti" se ce n'è più d'una).
- 🔇/🔊 attiva la voce che legge il saluto.
- ⛶ mette a schermo intero (comodo con LIM o proiettore).
- `Esc` o clic sullo sfondo chiude subito lo zoom.

## Struttura delle cartelle
```
classi/
  3A/
    Mario_Rossi-Il_Bomber.png    <- Nome-Soprannome (il soprannome è facoltativo)
    Giulia_Bianchi.png
  3B/
    ...
  manifest.js                    <- generato automaticamente, non toccarlo
```
Spazi → `_`; accenti e apostrofi vengono tolti dal nome del file.

## Aggiungere immagini
**Con un elenco** (consigliato): metti le immagini in una cartella e prepara `elenco.csv`:
```
file;classe;nome;soprannome;frase
IMG_0012.png;3A;Mario Rossi;Il Bomber;Passami la palla!
IMG_0013.png;3A;Giulia Bianchi;;
```
poi:
```bash
python3 organizza.py importa CARTELLA_IMMAGINI --elenco elenco.csv
```
Le immagini vengono copiate, rinominate e ridimensionate (max 1600 px).

**A mano**: copia i file già rinominati in `classi/<classe>/` e poi lancia:
```bash
python3 organizza.py aggiorna
```

## Frasi tipiche
Ogni classe ha un file `classi/<classe>/frasi.csv` (colonne `file;frase`) con la frase che il
ragazzo dice quando saluta. Si può modificare con Excel; dopo ogni modifica lancia
`python3 organizza.py aggiorna`. Le frasi della 3A di prova sono inventate.

## Consiglio sulle immagini
Le immagini con **sfondo trasparente** (PNG) sembrano camminare davvero sul prato.
Quelle con sfondo vengono mostrate come "figurine" con una cornice bianca e non vengono
mai specchiate (così le scritte nell'immagine restano leggibili).
Le figure intere (dalla testa ai piedi) rendono meglio dei soli busti.
