import tempfile,os,json
from pathlib import Path
import routeguard as r
def fake(question, variant):
    # Plumbing test only: NOT evidence of actual LLM performance.
    match=next(c for c in r.CASES if question==c[0])
    return match[1],{"prompt_tokens":8,"completion_tokens":1,"total_tokens":9}
assert r.normalize("a-100")=="A100"
assert r.extract_raw("Find A 100")=="A 100"
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"test-envelopes.jsonl"
 os.environ["ROUTEGUARD_ENVELOPES"]=str(p)
 r.setup()
 out=r.evaluate(fake)
 r.sentry_sdk.flush(timeout=5)
 assert out["summary"]["fixed"]["correct"]==8
 assert out["summary"]["baseline"]["correct"]==1
 rows=[json.loads(x) for x in p.read_text().splitlines()]
 assert rows
 serial=json.dumps(rows)
 for x in ["gen_ai.invoke_agent","gen_ai.chat","gen_ai.execute_tool","gen_ai.usage.input_tokens","gen_ai.usage.output_tokens"]:
    assert x in serial,x
 print("PASS: routing, normalization, zero stock, missing SKU, actual local Sentry SDK envelope capture, model/tool/token attributes")
