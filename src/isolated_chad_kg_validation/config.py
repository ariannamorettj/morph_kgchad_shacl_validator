from __future__ import annotations

DEFAULT_CHAD_AP_TTL_URL = (
    "https://raw.githubusercontent.com/dharc-org/chad-ap/main/docs/current/chad-ap.ttl"
)
DEFAULT_PUBLIC_GRAPH_URL = (
    "https://raw.githubusercontent.com/dharc-org/morph-kgc-changes-metadata/refs/heads/main/"
    "results/merged_graph_output_new_line_norm.ttl"
)
DEFAULT_SHAPES_BASE = "https://w3id.org/skg-if/shapes/"
DC_DESCRIPTION = "http://purl.org/dc/elements/1.1/description"
PROPERTY_PATTERN = r"([\w:-]+) -\[(\d+|[*N])(\.\.)?(\d+|[*N])?]->\s+([\w:-]+)"
ROOT_CLASSES = {
    "agent": "http://xmlns.com/foaf/0.1/Agent",
    "data-source": "http://www.w3.org/ns/dcat#DataService",
    "grant": "http://purl.org/cerif/frapo/Grant",
    "research-product": "http://purl.org/spar/fabio/Work",
    "topic": "http://purl.org/spar/fabio/SubjectTerm",
    "venue": "http://purl.org/spar/fabio/ExpressionCollection",
}
