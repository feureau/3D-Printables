"""Minimal MCP stdio client for the OrcaSlicer MCP server.

Usage:
  python mcp_orca.py tools
  python mcp_orca.py call <tool_name> '<json_arguments>'
"""
import json, os, subprocess, sys, threading, queue, time

SERVER = r"C:\Users\Feureau\.orcaslicer-mcp-venv\Scripts\orcaslicer-mcp.exe"

def server_env():
    env = dict(os.environ)
    # This shell has empty APPDATA/LOCALAPPDATA/USERPROFILE, which the server
    # needs to discover the running OrcaSlicer instance's datadir/port file.
    home = r"C:\Users\Feureau"
    env.setdefault("USERPROFILE", home)
    env.setdefault("HOME", home)
    env.setdefault("APPDATA", os.path.join(home, "AppData", "Roaming"))
    env.setdefault("LOCALAPPDATA", os.path.join(home, "AppData", "Local"))
    env.setdefault("HOMEDRIVE", "C:")
    env.setdefault("HOMEPATH", "\\Users\\Feureau")
    env["APPDATA"] = os.path.join(home, "AppData", "Roaming")
    env["LOCALAPPDATA"] = os.path.join(home, "AppData", "Local")
    return env

class MCPClient:
    def __init__(self, cmd, env=None):
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, bufsize=1, env=env)
        self.q = queue.Queue()
        threading.Thread(target=self._reader, daemon=True).start()
        self.id = 0
        self._initialize()

    def _reader(self):
        for line in self.p.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                self.q.put(json.loads(line))
            except json.JSONDecodeError:
                pass

    def _send(self, msg):
        self.p.stdin.write(json.dumps(msg) + "\n")
        self.p.stdin.flush()

    def request(self, method, params=None, timeout=30):
        self.id += 1
        rid = self.id
        self._send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params or {}})
        deadline = time.time() + timeout
        while time.time() < deadline:
            try:
                msg = self.q.get(timeout=max(0.1, deadline - time.time()))
            except queue.Empty:
                break
            if msg.get("id") == rid:
                if "error" in msg:
                    raise RuntimeError(json.dumps(msg["error"]))
                return msg.get("result")
        raise TimeoutError(f"No response for {method}")

    def notify(self, method, params=None):
        self._send({"jsonrpc": "2.0", "method": method, "params": params or {}})

    def _initialize(self):
        self.request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "unsloth-studio-bridge", "version": "1.0"},
        })
        self.notify("notifications/initialized")

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=5)
        except Exception:
            self.p.kill()

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "tools"
    c = MCPClient([SERVER], env=server_env())
    try:
        if mode == "tools":
            res = c.request("tools/list")
            for t in res.get("tools", []):
                print(f"== {t['name']}\n   {t.get('description','').strip()[:200]}")
                schema = t.get("inputSchema", {})
                props = schema.get("properties", {})
                if props:
                    req = set(schema.get("required", []))
                    for k, v in props.items():
                        mark = "*" if k in req else " "
                        print(f"   {mark}{k}: {v.get('type','?')} - {str(v.get('description',''))[:120]}")
        elif mode == "call":
            name = sys.argv[2]
            args = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
            res = c.request("tools/call", {"name": name, "arguments": args}, timeout=120)
            for content in res.get("content", []):
                if content.get("type") == "text":
                    print(content["text"])
                else:
                    print(json.dumps(content)[:2000])
        elif mode == "raw":  # raw JSON-RPC method call
            res = c.request(sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 else {})
            print(json.dumps(res, indent=2)[:8000])
    finally:
        c.close()

if __name__ == "__main__":
    main()
