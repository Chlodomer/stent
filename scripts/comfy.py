"""Tiny client for the local ComfyUI server (127.0.0.1:8188)."""
import json, sys, time, urllib.request, urllib.error

HOST = "http://127.0.0.1:8188"


def call(path, data=None):
    req = urllib.request.Request(HOST + path, data=json.dumps(data).encode() if data else None,
                                 headers={"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e:
        sys.exit("HTTP %s %s" % (e.code, e.read().decode()[:3000]))


def run(graph, timeout=900):
    """Queue an API-format graph, wait for it, return the output file names."""
    r = call("/prompt", {"prompt": graph})
    if r.get("node_errors"):
        sys.exit(json.dumps(r["node_errors"], indent=1)[:3000])
    pid, t = r["prompt_id"], time.time()
    while time.time() - t < timeout:
        h = call("/history/" + pid)
        if pid in h:
            status = h[pid]["status"]
            for m in status.get("messages", []):
                if m[0] == "execution_error":
                    sys.exit("%s: %s" % (m[1].get("node_type"), str(m[1].get("exception_message"))[:1500]))
            files = [f for out in h[pid]["outputs"].values() for v in out.values() if isinstance(v, list)
                     for f in v if isinstance(f, dict) and "filename" in f]
            names = [(f.get("subfolder") + "/" if f.get("subfolder") else "") + f["filename"] for f in files]
            print("%s in %ds: %s" % (status["status_str"], time.time() - t, ", ".join(names)))
            return names
        time.sleep(2)
    sys.exit("still running after %ds" % timeout)
