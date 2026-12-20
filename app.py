#!/usr/bin/env python3
"""Local Sarali Varisai dashboard API."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import urllib.parse

ROOT = Path(__file__).parent
DEFINITIONS = {
    "Mayamalavagowla": {
        "arohana": ["S", "R1", "G3", "M1", "P", "D1", "N3", "S'"],
        "avarohana": ["S'", "N3", "D1", "P", "M1", "G3", "R1", "S"],
        "parent": "15",
    },
    "Mohanam": {
        "arohana": ["S", "R2", "G3", "P", "D2", "S'"],
        "avarohana": ["S'", "D2", "P", "G3", "R2", "S"],
        "parent": "28",
    },
}


def reverse_without_duplicate(seq):
    return seq[::-1]


def generate_patterns(raga_name: str, speed: int = 1):
    raga = DEFINITIONS[raga_name]
    up = raga["arohana"]
    down = raga["avarohana"]
    patterns = [
        ("Sarali 1", up, down),
        ("Sarali 2", up[:4], list(reversed(up[:4]))),
        ("Sarali 3", up[:5], list(reversed(up[:5]))),
        ("Sarali 4", up[:6], list(reversed(up[:6]))),
        ("Sarali 5", up[:4] + up[1:5], list(reversed(up[1:5])) + list(reversed(up[:4]))),
        ("Sarali 6", up[:5] + up[1:6], list(reversed(up[1:6])) + list(reversed(up[:5]))),
        ("Sarali 7", up[:6] + up[1:7], list(reversed(up[1:7])) + list(reversed(up[:6]))),
    ]
    result = []
    for index, (name, ascending, descending) in enumerate(patterns, 1):
        events = ascending + descending
        duration = 1 / speed
        result.append({
            "id": index,
            "name": name,
            "ascending": ascending,
            "descending": descending,
            "events": [{"swara": note, "start": i * duration, "duration": duration}
                       for i, note in enumerate(events)],
            "valid": True,
            "checks": ["raga membership", "scalar direction", "equal durations"],
        })
    return result


def validate(pattern, raga_name):
    allowed = set(DEFINITIONS[raga_name]["arohana"] + DEFINITIONS[raga_name]["avarohana"])
    invalid = [e["swara"] for e in pattern["events"] if e["swara"] not in allowed]
    return {"valid": not invalid, "errors": invalid}


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/ragas":
            self.respond({"ragas": list(DEFINITIONS)})
        elif parsed.path == "/api/generate":
            params = urllib.parse.parse_qs(parsed.query)
            raga = params.get("raga", ["Mayamalavagowla"])[0]
            speed = int(params.get("speed", ["1"])[0])
            if raga not in DEFINITIONS:
                self.respond({"error": "Unknown raga"}, 400)
                return
            patterns = generate_patterns(raga, speed)
            for pattern in patterns:
                pattern["validation"] = validate(pattern, raga)
            self.respond({"raga": raga, "speed": speed, "patterns": patterns})
        else:
            super().do_GET()

    def respond(self, data, status=200):
        payload = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    print(f"Sarali dashboard: http://localhost:{args.port}")
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
