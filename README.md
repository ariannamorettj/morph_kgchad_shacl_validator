# Isolated CHAD-KG Validation

Standalone SHACL extraction and CHAD-KG validation toolkit.

This repository provides an isolated and reusable validation workflow for the public **CHAD-KG** graph, decoupled from the larger software pipeline in which the validation logic was originally embedded.

The toolkit performs three main tasks:

1. **SHACL extraction** from an ontology or application profile documented with structured `dc:description` annotations.
2. **SHACL validation** of an RDF knowledge graph through `pySHACL`.
3. **Post-processing of the validation report** in order to isolate independent issue families and reduce the noise caused by repeated instance-level violations.

The current default workflow is designed around:

- **CHAD-AP** as ontology/application profile source
- the public **CHAD-KG** merged graph as validation target

---

## Purpose

The aim of this repository is to make the CHAD-KG validation process:

- **independent** from the larger production software
- **reusable** as a standalone quality-control component
- **transparent** in terms of inputs, outputs, and validation logic
- **easier to inspect and maintain**
- **directly executable** on the latest public graph version

---

## Conceptual workflow

The validation process consists of the following stages:

### 1. Constraint source: ontology/application profile
The process starts from an ontology or application profile, such as **CHAD-AP**, in which expected properties and constraints are documented in `dc:description` annotations.

### 2. SHACL extraction
The repository extracts SHACL shapes from the ontology/application profile, following the same general approach used by `shacl-extractor`.

### 3. RDF graph validation
The generated SHACL shapes are then applied to a target RDF knowledge graph through `pySHACL`.

### 4. Validation report analysis
The raw SHACL validation report is analysed in order to distinguish:

- **top-level validation results**
- **leaf validation results** obtained by recursively following `sh:detail`
- **independent issue families**, i.e. deduplicated structural problem patterns with one concrete example each

This final step is essential because a raw SHACL report may contain thousands of repeated errors that actually belong to a much smaller number of independent problem types.

---

## Default resources used by the repository

### CHAD-AP
Default ontology/application profile source:

`https://raw.githubusercontent.com/dharc-org/chad-ap/main/docs/current/chad-ap.ttl`

### Public CHAD-KG
Default validation target:

`https://raw.githubusercontent.com/dharc-org/morph-kgc-changes-metadata/refs/heads/main/results/merged_graph_output_new_line_norm.ttl`

---

## Repository contents

The repository is organised as follows:

```text
.
├── .github/
│   └── workflows/
│       └── validate-public-graph.yml
├── .venv/                          # local virtual environment, if created
├── build/                          # generated outputs after execution
│   ├── chad_ap_shapes.ttl
│   ├── independent_issues.json
│   ├── independent_issues.txt
│   ├── validation_report.ttl
│   ├── validation_report.txt
│   └── validation_summary.json
├── input/                          # local graph files for offline validation
│   └── merged_graph_output_new_line_norm.ttl
├── src/
│   └── isolated_chad_kg_validation/
│       ├── __init__.py
│       ├── aliases.py
│       ├── cli.py
│       ├── config.py
│       ├── extractor.py
│       ├── report_analysis.py
│       ├── validator.py
│       └── resources/
│           └── chad_ap_aliases.json
│       └── fuseki_queries/
│           ├── README.md
│           └── test_queries_targeted.py
├── tests/
│   ├── test_extractor.py
│   ├── test_report_analysis.py
│   └── test_validator.py
├── pyproject.toml
├── README.md
└── uv.lock
```

---

## Setup

The project uses `hatchling` as build backend. Install it with `pip`:

```bash
cd /Users/ariannamorettj/Documents/GitHub/morph_kgchad_shacl_validator
pip install -e .
```

This installs the `chadkg` CLI command and all required dependencies (`rdflib`, `pyshacl`).

To verify the installation:

```bash
chadkg --help
```

---

## Running the validation

### Against the local graph (recommended for development)

Place the latest TTL graph in the `input/` folder, then run:

```bash
cd /Users/ariannamorettj/Documents/GitHub/morph_kgchad_shacl_validator

chadkg validate \
  --data-source input/merged_graph_output_new_line_norm.ttl \
  --text-report build/validation_report.txt \
  --rdf-report build/validation_report.ttl \
  --summary-json build/validation_summary.json \
  --independent-issues-json build/independent_issues.json \
  --independent-issues-text build/independent_issues.txt
```

### Against the public graph (latest GitHub version)

Omit `--data-source` to use the default public URL:

```bash
chadkg validate \
  --text-report build/validation_report.txt \
  --rdf-report build/validation_report.ttl \
  --summary-json build/validation_summary.json \
  --independent-issues-json build/independent_issues.json \
  --independent-issues-text build/independent_issues.txt
```

### Output files

All outputs are written to the `build/` folder:

| File | Description |
|---|---|
| `validation_report.txt` | Full human-readable SHACL report |
| `validation_report.ttl` | Full SHACL report in RDF format |
| `validation_summary.json` | Summary with conformance status and result counts |
| `independent_issues.json` | Deduplicated issue families in JSON |
| `independent_issues.txt` | Deduplicated issue families in plain text |

The most useful file for analysis is `independent_issues.txt`.

---

## Running the SPARQL query tests (Fuseki)

A separate test script is available at `src/isolated_chad_kg_validation/fuseki_queries/test_queries_targeted.py`. It tests all 18 SPARQL queries defined in `ENG.json` and `ENG_VR.json` against a local Fuseki endpoint.

### 1. Install Fuseki

```bash
brew install fuseki
```

Or download from [https://jena.apache.org/download/](https://jena.apache.org/download/).

### 2. Download CHAD-AP TTL

```bash
curl -L https://raw.githubusercontent.com/dharc-org/chad-ap/main/docs/current/chad-ap.ttl \
     -o ~/Downloads/chad-ap.ttl
```

### 3. Start Fuseki with both files

Fuseki must load **both** the CHAD-KG graph and CHAD-AP together in the same dataset. Some queries (ENG-02, ENG-03) rely on `rdfs:label` values defined in CHAD-AP.

```bash
fuseki-server \
  --file=/Users/ariannamorettj/Documents/GitHub/morph_kgchad_shacl_validator/input/merged_graph_output_new_line_norm.ttl \
  --file=/Users/ariannamorettj/Downloads/chad-ap.ttl \
  /chad-kg
```

Wait for: `Start Fuseki (http=3030)`

### 4. Run the query tests

Open a **new terminal** (keep Fuseki running in the other one):

```bash
cd /Users/ariannamorettj/Documents/GitHub/morph_kgchad_shacl_validator/src/isolated_chad_kg_validation/fuseki_queries
python3 test_queries_targeted.py
```

See `src/isolated_chad_kg_validation/fuseki_queries/README.md` for full details on the individual queries and expected results.