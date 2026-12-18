#!/usr/bin/env python3
"""Small local client for verifying the official Unreal MCP HTTP endpoint."""

import argparse
import contextlib
import json
import sys
import urllib.error
import urllib.parse
import urllib.request


class UnrealMcpClient:
    def __init__(self, url="http://127.0.0.1:8000/mcp", timeout=60):
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme != "http" or parsed.hostname not in ("127.0.0.1", "::1", "localhost"):
            raise ValueError("This verification client is restricted to local loopback HTTP.")
        self.url = url
        self.timeout = timeout
        self.session_id = None
        self.protocol = "2025-11-25"
        self.next_id = 1
        self.initialization = None
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def _request(self, method, params=None, notification=False):
        payload = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            payload["params"] = params
        request_id = None
        if not notification:
            request_id = self.next_id
            payload["id"] = request_id
            self.next_id += 1
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
            headers["Mcp-Protocol-Version"] = self.protocol
        request = urllib.request.Request(self.url, data=json.dumps(payload).encode(), headers=headers)
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                session_id = response.headers.get("Mcp-Session-Id")
                if session_id:
                    self.session_id = session_id
                if notification or response.status == 202:
                    return None
                if "text/event-stream" in response.headers.get("Content-Type", ""):
                    event_lines = []
                    for raw_line in response:
                        line = raw_line.decode().rstrip("\r\n")
                        if line.startswith("data:"):
                            event_lines.append(line[5:].lstrip())
                        elif not line and event_lines:
                            result = json.loads("\n".join(event_lines))
                            event_lines = []
                            if result.get("id") == request_id:
                                return self._check_rpc(result)
                    raise RuntimeError("MCP stream ended before the request response.")
                raw = response.read()
                result = json.loads(raw) if raw else None
                return self._check_rpc(result)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode(errors="replace")[:4000]
            raise RuntimeError(f"MCP HTTP {exc.code}: {detail}") from exc

    @staticmethod
    def _check_rpc(response):
        if response is None:
            return None
        if "error" in response:
            raise RuntimeError("MCP JSON-RPC error: " + json.dumps(response["error"]))
        return response.get("result")

    def __enter__(self):
        self.initialization = self._request(
            "initialize",
            {
                "protocolVersion": self.protocol,
                "capabilities": {},
                "clientInfo": {"name": "codex-unreal-environment-verification", "version": "1.0"},
            },
        )
        self.protocol = self.initialization["protocolVersion"]
        self._request("notifications/initialized", notification=True)
        return self

    def __exit__(self, *_):
        if self.session_id:
            request = urllib.request.Request(
                self.url,
                method="DELETE",
                headers={"Mcp-Session-Id": self.session_id, "Mcp-Protocol-Version": self.protocol},
            )
            with contextlib.suppress(Exception):
                with self.opener.open(request, timeout=5):
                    pass

    def request(self, method, params=None):
        return self._request(method, params)

    def call(self, name, arguments=None):
        return self.request("tools/call", {"name": name, "arguments": arguments or {}})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000/mcp")
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument("--method", default="tools/list")
    parser.add_argument("--params-file")
    parser.add_argument("--output")
    args = parser.parse_args()
    params = None
    if args.params_file:
        with open(args.params_file, encoding="utf-8") as source:
            params = json.load(source)
    with UnrealMcpClient(args.url, args.timeout) as client:
        result = client.request(args.method, params)
    serialized = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as output:
            output.write(serialized + "\n")
        print(json.dumps({"saved": args.output}, ensure_ascii=False))
    else:
        print(serialized)
    if isinstance(result, dict) and result.get("isError"):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
