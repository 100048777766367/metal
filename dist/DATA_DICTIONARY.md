# 📖 BODHI-METAL v2.0 DATA DICTIONARY (0% SYNTHETIC PADDING)

- **Generated UTC:** `2027-01-02 11:44 UTC` (Epoch `#191`)
- **Verified Triplets:** `476` (`0` synthetic `connected_axis_*` rows)
- **ChatML SFT Examples:** `491` (includes anti-hallucination abstention samples)

## Schema (`bodhi_knowledge_graph.jsonl` & `.csv`)
| Field | Type | Description |
| :--- | :--- | :--- |
| `subject` | string | Grounded head entity (Bodhi node, molecule, or scientific concept) |
| `predicate` | string | Canonical snake_case semantic relation (strictly rejects `connected_axis_*`) |
| `object` | string | Grounded tail entity or verified value |
| `confidence` | float | Verification confidence score (`0.98–1.00`) |
| `source` | string | Data origin (`atlas_live_topology`, `storage_naming_registry`, `pubchem_pug_rest_live`, `wikipedia_rest_api`) |
| `provenance_url` | string | Direct verifiable source URL |

## Quickstart (Run Immediately — Zero External Dependencies)
```bash
python symbolic_engine.py stats
python symbolic_engine.py query "Vanillin" --hops 2
python symbolic_engine.py verify "Vanillin" "has_formula" "C8H8O3"
python benchmark_falsification.py
```
