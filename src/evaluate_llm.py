"""Frozen LLM measurement protocol. Default dry-run: zero spend, zero network."""
import json,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from llm_extractor import dry_run
root=pathlib.Path(__file__).resolve().parents[1]
if __name__=="__main__":
    docs=json.loads((root/"data/documents.json").read_text())
    print(json.dumps(dry_run(docs,runs=5),indent=2))
    print("Live mode intentionally not wired: inject a provider adapter with a hard call cap and pinned model, then score with the same metrics and flip rate over frozen repeated runs.")
