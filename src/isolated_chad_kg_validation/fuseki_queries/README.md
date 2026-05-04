# README — `test_queries_targeted.py`

**Posizione:** `src/isolated_chad_kg_validation/fuseki_queries/test_queries_targeted.py`

## Scopo

Script Python per testare le 18 query SPARQL definite nei file `ENG.json` e `ENG_VR.json` contro un endpoint Fuseki locale. Ogni query viene eseguita su un oggetto (`F5_Item`) scelto dal dataset Aldrovandi in modo da avere sicuramente il dato atteso nel grafo — così è possibile distinguere le query che non funzionano da quelle vuote solo perché l'oggetto di test non ha quel dato.

## Prerequisiti

- Python 3 (nessuna dipendenza esterna, usa solo librerie standard)
- Apache Jena Fuseki installato e in esecuzione

## Avvio di Fuseki

Fuseki deve essere avviato con **entrambi** i file TTL: il grafo Aldrovandi e il profilo applicativo CHAD-AP. Le `rdfs:label` usate da alcune query (ENG-02, ENG-03) sono definite in CHAD-AP e non nel grafo dati.

```bash
fuseki-server \
  --file=/percorso/results/merged_graph_output_new_line_norm.ttl \
  --file=/percorso/chad-ap.ttl \
  /chad-kg
```

Il dataset sarà disponibile su `http://localhost:3030/chad-kg/sparql`.

Il file TTL di CHAD-AP è scaricabile da:
```
https://raw.githubusercontent.com/dharc-org/chad-ap/main/docs/current/chad-ap.ttl
```

## Esecuzione

Apri un **nuovo terminale** (Fuseki deve restare attivo nel suo) e lancia:

```bash
python3 test_queries_targeted.py
```

## Output

Per ogni query lo script mostra:

- `✓` — la query ha restituito almeno un risultato
- `∅` — la query ha restituito 0 risultati (potenziale problema)
- `✗` — errore di connessione o query malformata

Esempio:
```
[✓] ENG-06 (creator)
    URI test: itm/1/ob00/1
    Atteso:   Grazioso Benincasa (NR 1)
    Ottenuto: 1 risultati | {'actor_name': 'Grazioso Benincasa'}
```

## Query testate

| ID | Campo | URI di test (NR) | Dato atteso |
|---|---|---|---|
| ENG-01 | Titolo EN | NR 1 | Nautical chart |
| ENG-02 | Tipologia oggetto | NR 1 | navigation charts |
| ENG-03 | Tecnica | NR 1 | drawing (image-making) |
| ENG-04 | Soggetti | NR 1 | Mediterranean Sea; Asia; Europe; Africa |
| ENG-05 | Data creazione | NR 1 | 1482 CE |
| ENG-06 | Creatore | NR 1 | Grazioso Benincasa |
| ENG-07 | Scopritore | NR 2 | Carl Von Linné |
| ENG-08 | Incisore | NR 24 | Girolamo Porro |
| ENG-09 | Editore | NR 3 | Girolamo Scoto |
| ENG-10 | Committente | NR 1 | Raffaelo Riario |
| ENG-11 | Ente conservatore | NR 1 | Biblioteca Universitaria di Bologna |
| ENG-12 | Luogo conservazione | NR 1 | Bologna |
| ENG-13 | Link digitalizzazione | NR 20 | editions.pure3d.eu |
| ENG-14 | Modello 3D pre-esistente | NR 15 | Sketchfab URL |
| ENG-15 | Licenza modello 3D | NR 1 | CC0 1.0 |
| ENG-16 | Timeline (tutti gli item) | — | 131 risultati |
| VR-01 | Titolo EN (VR) | NR 1 | Nautical chart |
| VR-02 | Descrizione (VR) | NR 1 | Carta nautica\nNautical chart... |

## Note

- Il placeholder `<<<uri1>>>` nelle query originali dei JSON viene sostituito automaticamente dallo script con l'IRI dell'oggetto di test selezionato.
- ENG-16 non filtra per un singolo item: restituisce tutti gli item con date di creazione (attualmente 131).
- Le query ENG-07 a ENG-10 possono restituire 0 risultati per oggetti che non hanno quel tipo di attore — questo è corretto. Lo script usa NR specifici che hanno il dato nel CSV.