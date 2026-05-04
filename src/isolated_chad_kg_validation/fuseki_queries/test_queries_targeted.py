import urllib.request
import urllib.parse
import json

ENDPOINT = "http://localhost:3030/chad-kg/sparql"
BASE = "https://w3id.org/changes/4/aldrovandi/itm"

def uri(nr, suffix="ob00"):
    return f"{BASE}/{nr}/{suffix}/1"

# URI di test per ciascuna query, scelto perché ha il dato rilevante nel CSV
TEST_CASES = {
    "ENG-01 (title EN)":             uri(1),   # Carta Nautica → 'Nautical chart'
    "ENG-02 (object type)":          uri(1),   # Tipologia: 'Carta Nautica'
    "ENG-03 (technique)":            uri(1),   # Tecnica: 'Disegno'
    "ENG-04 (subjects)":             uri(1),   # Soggetti presenti
    "ENG-05 (date)":                 uri(1),   # Data presente
    "ENG-06 (creator)":              uri(1),   # Autore: Grazioso Benincasa
    "ENG-07 (discoverer)":           uri(2),   # Scopritore: Linné
    "ENG-08 (engraver)":             uri(24),  # Incisore: Porro
    "ENG-09 (publisher)":            uri(3),   # Editore: Scoto
    "ENG-10 (commissioner)":         uri(1),   # Committente: Raffaelo Riario
    "ENG-11 (holding institution)":  uri(1),   # Ente conservatore: BUB
    "ENG-12 (conservation location)":uri(1),  # Luogo: Bologna
    "ENG-13 (digitisation link)":    uri(20),  # Riproduzione digitale: editions.pure3d.eu
    "ENG-14 (pre-existing 3d)":      uri(15),  # OGGETTO_ESISTENTE: sketchfab
    "ENG-15 (license)":              uri(1),   # Licenza modello
    "ENG-16 (timeline all)":         uri(1),   # tutti gli item (no filtro)
    "VR-01 (title EN)":              uri(1),   # stesso di ENG-01
    "VR-02 (description)":           uri(1),   # P3_has_note
}

QUERIES = {
    "ENG-01 (title EN)": "PREFIX aat: <http://vocab.getty.edu/aat/> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?title WHERE { VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation . ?work lrmoo:R3_is_realised_in ?expression ; crm:P102_has_title ?title_uri . ?title_uri crm:P2_has_type aat:300417207; crm:P190_has_symbolic_content ?title. FILTER( lang(?title) = \"en\")}",
    "ENG-02 (object type)": "PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?label WHERE { VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item ; crm:P2_has_type ?type . ?type rdfs:label ?label . FILTER( lang(?label) = \"en\")}",
    "ENG-03 (technique)": "PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?label WHERE { VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation . ?creation a lrmoo:F28_Expression_Creation ; lrmoo:R17_created ?expression ; crm:P32_used_general_technique ?technique . ?technique rdfs:label ?label . FILTER( lang(?label) = \"en\")}",
    "ENG-04 (subjects)": "PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item (GROUP_CONCAT(DISTINCT REPLACE(STR(?label), \"_\", \" \"); SEPARATOR=\"; \" ) AS ?subjects) WHERE { VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation ; crm:P129_is_about ?subject . ?subject crm:P1_is_identified_by ?sub_app . ?sub_app crm:P190_has_symbolic_content ?label . FILTER(LANG(?label) = \"en\")} GROUP BY ?item",
    "ENG-05 (date)": "PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> PREFIX xsd: <http://www.w3.org/2001/XMLSchema#> SELECT ?item ?date WHERE { VALUES ?item { <<<uri1>>> } ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation . ?creation a lrmoo:F28_Expression_Creation ; lrmoo:R17_created ?expression ; crm:P4_has_time-span ?timespan . ?timespan crm:P82a_begin_of_the_begin ?begin ; crm:P82b_end_of_the_end ?end . BIND(DATATYPE(?begin) AS ?beginDT) BIND(DATATYPE(?end) AS ?endDT) BIND(IF(?beginDT IN (xsd:dateTime, xsd:date), YEAR(?begin), xsd:integer(xsd:decimal(REPLACE(STR(?begin), \"^Y?(-?\\\\d+).*$\", \"$1\")))) AS ?beginYear) BIND(IF(?endDT IN (xsd:dateTime, xsd:date), YEAR(?end), xsd:integer(xsd:decimal(REPLACE(STR(?end), \"^Y?(-?\\\\d+).*$\", \"$1\")))) AS ?endYear) BIND(xsd:integer(xsd:decimal(?beginYear)) AS ?beginYearN) BIND(xsd:integer(xsd:decimal(?endYear)) AS ?endYearN) BIND(IF(?beginYearN < 0, CONCAT(STR(ABS(?beginYearN)), \" BCE\"), CONCAT(STR(?beginYearN), \" CE\")) AS ?beginLabel) BIND(IF(?endYearN < 0, CONCAT(STR(ABS(?endYearN)), \" BCE\"), CONCAT(STR(?endYearN), \" CE\")) AS ?endLabel) BIND(IF(?beginYearN = ?endYearN, ?beginLabel, CONCAT(?beginLabel, \" – \", ?endLabel)) AS ?date) }",
    "ENG-06 (creator)": "PREFIX aat: <http://vocab.getty.edu/aat/> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT distinct ?item ?actor_name WHERE {VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation . ?creation a lrmoo:F28_Expression_Creation ; lrmoo:R17_created ?expression ; crm:P9_consists_of ?activities . ?activities crm:P2_has_type aat:300404387 ; crm:P14_carried_out_by ?actor . ?actor crm:P1_is_identified_by ?actor_app . ?actor_app crm:P190_has_symbolic_content ?actor_label . BIND(IF(LANG(?actor_label) != \"\", STRLANG(REPLACE(STR(?actor_label), \"\\\\s*\\\\([^)]*\\\\)\", \"\"), LANG(?actor_label)), REPLACE(STR(?actor_label), \"\\\\s*\\\\([^)]*\\\\)\", \"\")) AS ?actor_name) FILTER( LANG(?actor_name) = \"en\" || LANG(?actor_name) = \"\" )}",
    "ENG-07 (discoverer)": "PREFIX aat: <http://vocab.getty.edu/aat/> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?actor_name WHERE {VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation . ?creation a lrmoo:F28_Expression_Creation ; lrmoo:R17_created ?expression ; crm:P9_consists_of ?activities . ?activities crm:P2_has_type aat:300404386 ; crm:P14_carried_out_by ?actor . ?actor crm:P1_is_identified_by ?actor_app . ?actor_app crm:P190_has_symbolic_content ?actor_label . BIND(IF(LANG(?actor_label) != \"\", STRLANG(REPLACE(STR(?actor_label), \"\\\\s*\\\\([^)]*\\\\)\", \"\"), LANG(?actor_label)), REPLACE(STR(?actor_label), \"\\\\s*\\\\([^)]*\\\\)\", \"\")) AS ?actor_name) FILTER( LANG(?actor_name) = \"en\" || LANG(?actor_name) = \"\" )}",
    "ENG-08 (engraver)": "PREFIX aat: <http://vocab.getty.edu/aat/> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?actor_name WHERE {VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation . ?creation a lrmoo:F28_Expression_Creation ; lrmoo:R17_created ?expression ; crm:P9_consists_of ?activities . ?activities crm:P2_has_type aat:300053225 ; crm:P14_carried_out_by ?actor . ?actor crm:P1_is_identified_by ?actor_app . ?actor_app crm:P190_has_symbolic_content ?actor_label . BIND(IF(LANG(?actor_label) != \"\", STRLANG(REPLACE(STR(?actor_label), \"\\\\s*\\\\([^)]*\\\\)\", \"\"), LANG(?actor_label)), REPLACE(STR(?actor_label), \"\\\\s*\\\\([^)]*\\\\)\", \"\")) AS ?actor_name) FILTER( LANG(?actor_name) = \"en\" || LANG(?actor_name) = \"\" )}",
    "ENG-09 (publisher)": "PREFIX aat: <http://vocab.getty.edu/aat/> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?actor_name WHERE {VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation . ?creation a lrmoo:F28_Expression_Creation ; lrmoo:R17_created ?expression ; crm:P9_consists_of ?activities . ?activities crm:P2_has_type aat:300054686 ; crm:P14_carried_out_by ?actor . ?actor crm:P1_is_identified_by ?actor_app . ?actor_app crm:P190_has_symbolic_content ?actor_label . BIND(IF(LANG(?actor_label) != \"\", STRLANG(REPLACE(STR(?actor_label), \"\\\\s*\\\\([^)]*\\\\)\", \"\"), LANG(?actor_label)), REPLACE(STR(?actor_label), \"\\\\s*\\\\([^)]*\\\\)\", \"\")) AS ?actor_name) FILTER( LANG(?actor_name) = \"en\" || LANG(?actor_name) = \"\" )}",
    "ENG-10 (commissioner)": "PREFIX aat: <http://vocab.getty.edu/aat/> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?actor_name WHERE {VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation . ?creation a lrmoo:F28_Expression_Creation ; lrmoo:R17_created ?expression ; crm:P9_consists_of ?activities . ?activities crm:P2_has_type aat:300417639 ; crm:P14_carried_out_by ?actor . ?actor crm:P1_is_identified_by ?actor_app . ?actor_app crm:P190_has_symbolic_content ?actor_label . BIND(IF(LANG(?actor_label) != \"\", STRLANG(REPLACE(STR(?actor_label), \"\\\\s*\\\\([^)]*\\\\)\", \"\"), LANG(?actor_label)), REPLACE(STR(?actor_label), \"\\\\s*\\\\([^)]*\\\\)\", \"\")) AS ?actor_name) FILTER( LANG(?actor_name) = \"en\" || LANG(?actor_name) = \"\" )}",
    "ENG-11 (holding institution)": "PREFIX aat: <http://vocab.getty.edu/aat/> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?label WHERE { VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation . ?work lrmoo:R3_is_realised_in ?expression . ?activity crm:P16_used_specific_object ?item ; crm:P2_has_type aat:300054277 ; crm:P14_carried_out_by ?uri . ?uri crm:P1_is_identified_by ?appellation . ?appellation crm:P190_has_symbolic_content ?label. FILTER( LANG(?label) = \"en\" || LANG(?label) = \"\" )}",
    "ENG-12 (conservation location)": "PREFIX aat: <http://vocab.getty.edu/aat/> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT DISTINCT ?item ?location_label WHERE { VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item ; crm:P53_has_former_or_current_location ?location . ?activity crm:P16_used_specific_object ?item ; crm:P2_has_type aat:300054277 ; crm:P14_carried_out_by ?conservation_org . ?conservation_org crm:P74_has_current_or_former_residence ?location . ?location crm:P1_is_identified_by ?location_app . ?location_app crm:P190_has_symbolic_content ?location_label . }",
    "ENG-13 (digitisation link)": "PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?digital_repr WHERE { VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item ; crm:P130i_features_are_also_found_on ?digital_repr . }",
    "ENG-14 (pre-existing 3d)": "PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?existing_model WHERE {VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item ; crm:P130i_features_are_also_found_on ?3d_model . ?3d_model crm:P130_shows_features_of ?existing_model .}",
    "ENG-15 (license)": "PREFIX aat: <http://vocab.getty.edu/aat/> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX crmdig: <http://www.cidoc-crm.org/extensions/crmdig/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT DISTINCT ?item ?license_apl ?license_label WHERE { VALUES ?item { <<<uri1>>> } ?item a lrmoo:F5_Item ; crm:P138i_has_representation ?model . OPTIONAL { { ?acquisition crmdig:L1_digitized ?item ; crmdig:L11_had_output ?raw . } UNION { ?item crm:P130i_features_are_also_found_on ?raw . } ?processing crmdig:L10_had_input ?raw ; crmdig:L11_had_output ?rawp . ?modelling crmdig:L10_had_input ?rawp ; crmdig:L11_had_output ?dcho . BIND( IRI(REPLACE(STR(?dcho), \"/[0-9][0-9]/[0-9]+$\", \"/03/1\")) AS ?mdl03 ) ?license crm:P2_has_type aat:300435434 ; crm:P67_refers_to ?mdl03 ; crm:P1_is_identified_by ?license_apl ; crm:P70i_is_documented_in ?license_link . ?license_apl crm:P190_has_symbolic_content ?license_label . } }",
    "ENG-16 (timeline all)": "PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?begin ?end WHERE {?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation . ?creation a lrmoo:F28_Expression_Creation ; lrmoo:R17_created ?expression ; crm:P4_has_time-span ?timespan . ?timespan crm:P82a_begin_of_the_begin ?begin ; crm:P82b_end_of_the_end ?end . }",
    "VR-01 (title EN)": "PREFIX aat: <http://vocab.getty.edu/aat/> PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?title WHERE { VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item . ?manifestation lrmoo:R7i_is_exemplified_by ?item . ?expression lrmoo:R4i_is_embodied_in ?manifestation . ?work lrmoo:R3_is_realised_in ?expression ; crm:P102_has_title ?title_uri . ?title_uri crm:P2_has_type aat:300417207; crm:P190_has_symbolic_content ?title. FILTER( lang(?title) = \"en\")}",
    "VR-02 (description)": "PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX lrmoo: <http://iflastandards.info/ns/lrm/lrmoo/> SELECT ?item ?description WHERE { VALUES ?item {<<<uri1>>>} ?item a lrmoo:F5_Item ; crm:P3_has_note ?description . }",
}

# Attese dai CSV
EXPECTED = {
    "ENG-01 (title EN)":              "Nautical chart (NR 1)",
    "ENG-02 (object type)":           "Carta Nautica / label EN (NR 1)",
    "ENG-03 (technique)":             "Disegno / label EN (NR 1)",
    "ENG-04 (subjects)":              "Mediterranean Sea; Asia... (NR 1)",
    "ENG-05 (date)":                  "1482 CE (NR 1)",
    "ENG-06 (creator)":               "Grazioso Benincasa (NR 1)",
    "ENG-07 (discoverer)":            "Linné (NR 2)",
    "ENG-08 (engraver)":              "Porro, Girolamo (NR 24)",
    "ENG-09 (publisher)":             "Scoto, Girolamo (NR 3)",
    "ENG-10 (commissioner)":          "Raffaelo Riario (NR 1)",
    "ENG-11 (holding institution)":   "Biblioteca Universitaria di Bologna (NR 1)",
    "ENG-12 (conservation location)": "Bologna (NR 1)",
    "ENG-13 (digitisation link)":     "editions.pure3d.eu link (NR 20)",
    "ENG-14 (pre-existing 3d)":       "Sketchfab URL (NR 15)",
    "ENG-15 (license)":               "CC0 1.0 (NR 1)",
    "ENG-16 (timeline all)":          "131 item con date",
    "VR-01 (title EN)":               "Nautical chart (NR 1)",
    "VR-02 (description)":            "Carta nautica\\nNautical chart... (NR 1)",
}

def run_query(name, query, test_uri):
    q = query.replace("<<<uri1>>>", f"<{test_uri}>")
    params = urllib.parse.urlencode({"query": q, "format": "application/sparql-results+json"})
    url = f"{ENDPOINT}?{params}"
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/sparql-results+json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
            bindings = data.get("results", {}).get("bindings", [])
            if bindings:
                first = bindings[0]
                vals = {k: v.get("value", "")[:80] for k, v in first.items() if k != "item"}
                return "✓", f"{len(bindings)} risultati | {vals}"
            else:
                return "∅", "0 risultati"
    except Exception as e:
        return "✗", str(e)

print(f"{'='*70}")
print(f"{'QUERY':<30} {'STATUS':<5} {'ATTESO':<35} RISULTATO")
print(f"{'='*70}")

for name, query in QUERIES.items():
    test_uri = TEST_CASES[name]
    nr = test_uri.split("/itm/")[1].split("/")[0]
    status, result = run_query(name, query, test_uri)
    expected = EXPECTED.get(name, "")
    print(f"\n[{status}] {name}")
    print(f"    URI test: itm/{nr}/ob00/1")
    print(f"    Atteso:   {expected}")
    print(f"    Ottenuto: {result[:100]}")
