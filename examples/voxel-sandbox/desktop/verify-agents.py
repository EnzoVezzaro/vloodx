#!/usr/bin/env python3
"""Exercise the actual macOS Tidefall binary as an MCP peer, without a model or save."""
import json
import subprocess
import sys
import uuid
from pathlib import Path

exe = Path(sys.argv[1] if len(sys.argv) > 1 else "dist/Tidefall.app/Contents/MacOS/Tidefall").resolve()


def request(i, op, **extra):
    return {"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {
        "name": "tidefall", "arguments": {"op": op, **extra}}}


hello = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
    "protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "qa", "version": "1"}}}
ready = {"jsonrpc": "2.0", "method": "notifications/initialized"}
listing = {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}


def run(view, messages):
    return subprocess.run([str(exe)], env={"TIDEFALL_AGENT_VIEW": json.dumps(view)},
                          input="\n".join(map(json.dumps, messages)) + "\n", text=True,
                          capture_output=True, timeout=5, check=False)


for grant in (False, True):
    view = dict(selected="STONE", count=1, surface="SOIL", allow_place=grant,
                read_receipt=str(uuid.uuid4()), plan_receipt=str(uuid.uuid4()))
    requests = [hello, ready, listing, request(3, "inspect"), request(4, "place"),
                request(5, "place", x=100), request(6, "erase")]
    result = run(view, requests)
    assert result.returncode == 0, result.stderr
    replies = {x.get("id"): x for x in map(json.loads, result.stdout.splitlines())}
    assert replies[1]["result"]["serverInfo"]["name"] == "tidefall"
    assert [x["name"] for x in replies[2]["result"]["tools"]] == ["tidefall"]
    assert view["read_receipt"] in json.dumps(replies[3])
    assert (view["plan_receipt"] in json.dumps(replies[4])) == grant
    assert replies[5]["result"]["isError"] and replies[6]["result"]["isError"]
    assert run(view, requests + [request(7, "inspect")]).returncode == 3
    print(f"grant={grant}: init/list/inspect/place/coordinate denial/erase denial/budget PASS")
assert run({"unexpected": "field"}, [hello]).returncode == 2
print("malformed snapshot rejection PASS")

# A companion is an actor, not a raw-world editing API.
for grant in (False, True):
    v = dict(selected="STONE", count=0, surface="SOIL", allow_place=grant,
             read_receipt=str(uuid.uuid4()), plan_receipt=str(uuid.uuid4()),
             companion_receipt=str(uuid.uuid4()), companion_selected="STONE",
             companion_surface="SOIL", companion_available=True,
             shared_stock=[1,7]+[0]*12,
             companion_view=["SOIL 16DM"]*9)
    req = [hello, ready, request(3, "companion_inspect"),
           request(4, "companion", actions=["mine", "collect"]),
           request(5, "companion", actions=["teleport"]),
           request(6, "companion", actions=["mine"]*17)]
    result = run(v, req)
    assert result.returncode == 0
    replies = {x.get("id"): x for x in map(json.loads, result.stdout.splitlines())}
    assert v["read_receipt"] in json.dumps(replies[3])
    # Both views report the same stock and selected count.
    inspect = run(v, [hello, ready, request(8, "inspect")])
    human = {x.get("id"): x for x in map(json.loads, inspect.stdout.splitlines())}[8]
    def result_data(reply):
        return reply["result"].get("structuredContent") or json.loads(reply["result"]["content"][0]["text"])
    assert result_data(human)["stock"] == result_data(replies[3])["stock"] == v["shared_stock"]
    assert result_data(human)["count"] == result_data(replies[3])["count"] == 7
    assert result_data(human)["stock"][0] == result_data(replies[3])["stock"][0] == 1
    assert (v["companion_receipt"] + "/mine/collect" in json.dumps(replies[4])) == grant
    assert replies[5]["result"]["isError"] and replies[6]["result"]["isError"]
    print(f"companion grant={grant}: shared bag / visible sample / action approval / teleport denial / budget PASS")


# There is no second inventory authority in the native snapshot.
assert run(dict(v, companion_stock=[0]*14), [hello]).returncode == 2
assert run(dict(v, shared_stock=[1,199]+[0]*12), [hello]).returncode == 2
assert run(dict(v, shared_stock=[0]*13), [hello]).returncode == 2
no_actor = run(dict(v, companion_available=False), [hello, ready, request(3, "companion", actions=["place"])])
assert no_actor.returncode == 0
assert json.loads(no_actor.stdout.splitlines()[-1])["result"]["isError"]
print("single inventory authority / malformed shared stock / unavailable actor PASS")


def check_external_stdio():
    """Use a temporary game-side socket. Native tests cover the real world transaction."""
    import socket
    import threading

    code = str(uuid.uuid4()).upper()
    turn = str(uuid.uuid4()).upper()
    path = "/tmp/tidefall-" + code[:8]
    frames = []
    with socket.socket(socket.AF_UNIX) as listener:
        listener.settimeout(5)
        listener.bind(path)
        try:
            listener.listen(1)

            def serve():
                with listener.accept()[0] as peer:
                    peer.settimeout(5)
                    for response in [dict(status="paired"), dict(status="idle"),
                                     dict(status="request", prompt="BUILD HERE", turn=turn),
                                     dict(status="awaiting_player")]:
                        frame = peer.recv(37, socket.MSG_WAITALL)
                        frames.append(frame.decode())
                        peer.sendall((json.dumps(response) + "\n").encode())

            server = threading.Thread(target=serve, daemon=True)
            server.start()
            messages = [hello, ready, listing, request(3, "wait"),
                        request(4, "place", turn=turn, x=7), request(5, "place", turn=turn)]
            proc = subprocess.run([str(exe)], env={"TIDEFALL_LINK": code},
                                  input="\n".join(map(json.dumps, messages)) + "\n",
                                  text=True, capture_output=True, timeout=8, check=True)
            server.join(timeout=5)
            replies = {v["id"]: v["result"] for v in map(json.loads, proc.stdout.splitlines())}
            assert replies[3]["structuredContent"]["prompt"] == "BUILD HERE"
            assert replies[4]["isError"]
            assert replies[5]["structuredContent"]["status"] == "awaiting_player"
            assert frames == ["H" + code, "N" + str(uuid.UUID(int=0)),
                              "N" + str(uuid.UUID(int=0)), "P" + turn]
        finally:
            Path(path).unlink(missing_ok=True)
    print("external stdio pairing / wait / coordinate denial / proposal PASS")


check_external_stdio()
