"""RouteGuard: a synthetic inventory agent. Offline by default; explicit opt-in Sentry transport."""
import argparse, json, re, os, time, statistics
from contextlib import nullcontext
from pathlib import Path
import sentry_sdk
from sentry_sdk.transport import Transport, HttpTransport

MODEL = "SmolLM2-135M-Instruct-Q4_K_M"
DATA = {
 "A100":{"stock":7, "delivery":"Tuesday", "location":"Aisle 2"},
 "B200":{"stock":0, "delivery":"Friday", "location":"Aisle 5"},
 "C300":{"stock":14, "delivery":"Thursday", "location":"Aisle 8"},
}
CASES = [
 ("How many units of A-100 are in stock?", "stock", "A100", 7),
 ("When will B 200 arrive?", "delivery", "B200", "Friday"),
 ("Which aisle contains c300?", "location", "C300", "Aisle 8"),
 ("How many units of B-200?", "stock", "B200", 0),
 ("Delivery date for A100?", "delivery", "A100", "Tuesday"),
 ("Where is C-300 stored?", "location", "C300", "Aisle 8"),
 ("Find stock of Z-999", "stock", "Z999", None),
 ("Where is A 100?", "location", "A100", "Aisle 2")
]
def jsonstr(value): return json.dumps(value,ensure_ascii=True,separators=(',',':'))
def trace(name, op, attrs=None):
    return sentry_sdk.start_span(name=name,attributes={"sentry.op":op,**(attrs or {})})

class DiskTransport(Transport):
    """Real SDK envelopes written to a local file instead of any network destination."""
    def __init__(self,options):
        super().__init__(options)
    def capture_envelope(self,envelope):
        target=Path(os.environ.get("ROUTEGUARD_ENVELOPES","envelopes.jsonl"))
        with target.open("a",encoding="utf-8") as f:
            for item in envelope.items:
                payload=item.get_bytes()
                try: body=json.loads(payload)
                except (UnicodeDecodeError,ValueError): body={"serialized_bytes":len(payload)}
                f.write(jsonstr({"type":item.headers.get("type"),"body":body})+"\n")

class AuditedHttpTransport(HttpTransport):
    """Record only response status and trace IDs; reject all non-span telemetry."""
    def capture_envelope(self,envelope):
        if not envelope.items or any(i.headers.get("type") != "span" for i in envelope.items):
            raise RuntimeError("Refusing to transmit non-span telemetry")
        for item in envelope.items:
            body=json.loads(item.get_bytes())
            for span in body.get("items",[]):
                for key in span.get("attributes",{}):
                    if not (key in {"sentry.op","sentry.environment","sentry.segment.name","sentry.sdk.name","sentry.sdk.version"} or key.startswith(("gen_ai.","routeguard."))):
                        raise RuntimeError("Unexpected span attribute refused")
        super().capture_envelope(envelope)
    def _handle_response(self,response,envelope):
        rows=[]
        if envelope:
            for item in envelope.items:
                if item.headers.get("type")=="span":
                    for span in json.loads(item.get_bytes()).get("items",[]):
                        attrs=span.get("attributes",{})
                        rows.append({"trace_id":span["trace_id"],"span_id":span["span_id"],"op":attrs.get("sentry.op",{}).get("value"),"variant":attrs.get("routeguard.variant",{}).get("value")})
        with Path("remote-ingest-audit.jsonl").open("a", encoding="utf-8") as f:
            f.write(jsonstr({"http_status":response.status,"span_count":len(rows),"spans":rows})+"\n")
        return super()._handle_response(response,envelope)
    def on_dropped_event(self,reason):
        with Path("remote-ingest-audit.jsonl").open("a",encoding="utf-8") as f:
            f.write(jsonstr({"dropped":reason})+"\n")
        return super().on_dropped_event(reason)

def scrub_span(span, hint):
    # Permit only our demo dimensions and essential Sentry metadata; no user,
    # device, environment-derived identifiers, source paths or request bodies.
    keep={"sentry.op","sentry.environment","sentry.segment.name","sentry.sdk.name","sentry.sdk.version"}
    attrs=span.get("attributes",{})
    span["attributes"]={k:v for k,v in attrs.items() if k in keep or k.startswith(("gen_ai.","routeguard."))}
    return span

def setup(remote=False):
    if remote:
        dsn=os.environ.get("SENTRY_DSN")
        if not dsn: raise ValueError("Set SENTRY_DSN for the dedicated synthetic demonstration project")
    else:
        dsn="https://public@127.0.0.1/1" # fake address is NEVER accessed by DiskTransport
    kwargs={"transport":AuditedHttpTransport} if remote else {"transport":DiskTransport}
    sentry_sdk.init(dsn=dsn,traces_sample_rate=1.0,auto_enabling_integrations=False,default_integrations=False,send_client_reports=False,before_send_span=scrub_span,before_send=lambda event,hint:None,auto_session_tracking=False,server_name="synthetic-routeguard",environment="synthetic-challenge",**kwargs)

class LocalLLM:
    def __init__(self, path):
        from urllib.parse import urlparse
        self.url=os.environ.get("ROUTEGUARD_LLM_URL","http://127.0.0.1:19137/v1/chat/completions")
        parsed=urlparse(self.url)
        if parsed.scheme!="http" or parsed.hostname not in ("127.0.0.1","localhost"):
            raise ValueError("Only a local loopback model server is permitted")
    def __call__(self,question,variant):
        from urllib.request import Request,urlopen
        prefix="Choose one operation. stock=how many, delivery=when arrive, location=where. Return only stock, delivery, or location."
        # Baseline had excessive context; fixed retains only relevant routing instructions.
        if variant=="baseline": prefix += " Irrelevant handbook: "+("Store shelves are inspected on Mondays. Staff badges are green. Pallets must be labelled. "*5)
        prompt=prefix+"\nQuestion: "+question
        grammar='root ::= "stock" | "delivery" | "location"'
        payload={"messages":[{"role":"user","content":prompt}],"temperature":0,"max_tokens":5,"grammar":grammar,"seed":42,"cache_prompt":False}
        req=Request(self.url,data=jsonstr(payload).encode(),headers={"Content-Type":"application/json"})
        with urlopen(req,timeout=60) as response:
            result=json.load(response)
        return result["choices"][0]["message"]["content"].strip(), result["usage"]

def extract_raw(text):
    match=re.search(r'\b[A-Z][ -]?\d{3}\b',text,re.I)
    return match.group(0) if match else ""
def normalize(raw):
    return re.sub(r"[ -]","",raw).upper()

def high_confidence_intent(question):
    # Safety guard only overrides when one unambiguous domain vocabulary group
    # is present. Ambiguous or unusual requests are delegated to the model.
    patterns={"stock":r"\b(how many|stock|units|quantity|available|remaining)\b",
              "delivery":r"\b(when|arrive|arrival|delivery|restock|expected date)\b",
              "location":r"\b(where|aisle|stored|located|shelf|location)\b"}
    hits=[k for k,p in patterns.items() if re.search(p,question,re.I)]
    return hits[0] if len(hits)==1 else None

def run_agent(question,variant,model):
    started=time.perf_counter()
    with trace("invoke_agent RouteGuard","gen_ai.invoke_agent",{"gen_ai.operation.name":"invoke_agent","gen_ai.agent.name":"RouteGuard","routeguard.variant":variant}) as agent:
        with trace(f"chat {MODEL}","gen_ai.chat",{"gen_ai.operation.name":"chat","gen_ai.provider.name":"local.llama_cpp","gen_ai.request.model":MODEL}) as m:
            choice, usage=model(question,variant)
            for key in ("prompt_tokens","completion_tokens","total_tokens"):
                if key not in usage: raise RuntimeError("Model failed to report real usage")
            m.set_attributes({"gen_ai.response.model":MODEL,"gen_ai.usage.input_tokens":usage["prompt_tokens"],"gen_ai.usage.output_tokens":usage["completion_tokens"],"gen_ai.usage.total_tokens":usage["total_tokens"],"routeguard.route":choice})
        if choice not in set(("stock","delivery","location")):
            raise ValueError("Unexpected constrained route")
        initial_choice=choice
        if variant=="fixed":
            with trace("execute_tool validate_intent","gen_ai.execute_tool",{"gen_ai.operation.name":"execute_tool","gen_ai.tool.name":"validate_intent"}) as validator:
                expected_intent=high_confidence_intent(question)
                if expected_intent is not None: choice=expected_intent
                validator.set_attributes({"routeguard.initial_route":initial_choice,"routeguard.final_route":choice,"routeguard.route_overridden":initial_choice!=choice})
        raw=extract_raw(question)
        sku=raw if variant=="baseline" else normalize(raw)
        with trace(f"execute_tool lookup_{choice}","gen_ai.execute_tool",{"gen_ai.operation.name":"execute_tool","gen_ai.tool.name":f"lookup_{choice}","routeguard.sku":sku}) as tool:
            # Tool cannot infer a different SKU; explicit miss is always preserved.
            found=sku in DATA
            value=DATA[sku][choice] if found else None
            tool.set_attributes({"routeguard.lookup_found":found,"gen_ai.tool.call.arguments":jsonstr({"sku":sku}),"gen_ai.tool.call.result":jsonstr({"found":found,"value":value})})
        agent.set_attributes({"routeguard.lookup_found":found,"routeguard.route":choice,"routeguard.sku":sku})
    return {"question":question,"variant":variant,"route":choice,"initial_route":initial_choice,"sku":sku,"found":found,"value":value,"tokens":usage["total_tokens"],"input_tokens":usage["prompt_tokens"],"output_tokens":usage["completion_tokens"],"latency_ms":round((time.perf_counter()-started)*1000,2)}

def evaluate(model, verbose=False):
    out=[]
    for variant in ('baseline','fixed'):
        for question,route,sku,value in CASES:
            result=run_agent(question,variant,model)
            result["expected"]={"route":route,"sku":sku,"found":value is not None,"value":value}
            result["correct"]=all([result["route"]==route,result["sku"]==sku,result["found"]==(value is not None),result["value"]==value])
            out.append(result)
            if verbose:
                print(f"{variant.upper():8} {question[:42]:42} {result['route']:8} {result['sku']:6} {str(result['value']):9} {result['tokens']:3}t {'PASS' if result['correct'] else 'FAIL'}",flush=True)
    summary={}
    for v in ('baseline','fixed'):
        records=[r for r in out if r["variant"]==v]
        summary[v]={"correct":sum(r["correct"] for r in records),"count":len(records),"total_tokens":sum(r["tokens"] for r in records),"median_latency_ms":round(statistics.median(r["latency_ms"] for r in records),2),"model_routes_correct":sum(r["initial_route"]==r["expected"]["route"] for r in records),"guard_overrides":sum(r["initial_route"]!=r["route"] for r in records)}
    return {"summary":summary,"records":out}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model",default=".runtime/model.gguf")
    p.add_argument("--send-synthetic-to-sentry",action="store_true")
    p.add_argument("--verbose",action="store_true")
    p.add_argument("--output",default="results.json")
    args=p.parse_args()
    setup(args.send_synthetic_to_sentry)
    model=LocalLLM(args.model)
    results=evaluate(model,args.verbose)
    Path(args.output).write_text(json.dumps(results,indent=2),encoding="utf8")
    sentry_sdk.flush(timeout=10)
    print(json.dumps(results["summary"],indent=2))
if __name__=="__main__":main()
