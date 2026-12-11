"""Perplexity's pplx-decider v1.3 served on `/v1/systemone`, as Ollama serves clef, so the judge
tryout and the pipeline ask it unchanged (`ROBO_OLLAMA_URL=http://127.0.0.1:<port>`).

Its checkpoint reads with non-causal attention and per-position readouts, which neither Ollama
nor llama.cpp runs: only Perplexity's own `pplx_decider` package does. That package pins its
own torch and transformers, so this script runs in an environment of its own
(docs/models.md, Setup), never the project's:

    ~/models/roboscriptorium/pplx-decider-env/bin/python experiments/pplx_server.py \
        ~/models/roboscriptorium/pplx-decider-flash-v1.3 --port 8012

One request at a time; the package itself serialises inference.
"""

import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("checkpoint", type=Path)
    ap.add_argument("--port", type=int, default=8012)
    ap.add_argument("--device", default="mps")
    args = ap.parse_args()
    sys.path.insert(0, str(args.checkpoint / "source" / "src"))
    from pplx_decider import Decider, RequestError

    decider = Decider.from_pretrained(args.checkpoint, device=args.device)

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            if self.path != "/v1/systemone":
                self.send_error(404)
                return
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            request = {"state": body["state"], "questions": body["questions"]}
            if body.get("images"):
                # Ollama takes bare base64; the package wants a data URL (it sniffs the format).
                request["images"] = [f"data:image/png;base64,{b}" for b in body["images"]]
            try:
                answer = decider.decide(request)
            except RequestError as e:
                self.send_error(400, str(e))
                return
            data = json.dumps({"answers": answer["answers"]}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a) -> None:
            pass

    print(f"serving {args.checkpoint.name} on {args.device}, port {args.port}", flush=True)
    HTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
