"""Build a versioned offline snapshot of explicitly selected public static files."""
import hashlib
import json
from pathlib import Path
import re
import tempfile


WORKER = """'use strict';
const scope = self.registration.scope;
const prefix = 'offline-v1/' + encodeURIComponent(scope) + '/';
const version = prefix + VERSION_ID;
const assets = new Map(Object.entries(FILES).map(([key, value]) => [new URL(key, scope).href, value]));

self.addEventListener('install', e => e.waitUntil((async () => {
  const cache = await caches.open(version);
  try {
    for (const [url, expected] of assets) {
      const response = await fetch(url, {cache:'reload', credentials:'omit', redirect:'error'});
      if (response.status !== 200 || /private|no-store/i.test(response.headers.get('cache-control')||'')) {
        throw Error('Asset must be public and cacheable');
      }
      const bytes = await response.clone().arrayBuffer();
      const digest = await crypto.subtle.digest('SHA-256', bytes);
      const actual = Array.from(new Uint8Array(digest), b => b.toString(16).padStart(2,'0')).join('');
      if (actual !== expected) throw Error('Revision mismatch');
      await cache.put(url, response);
    }
  } catch (error) {
    await caches.delete(version);
    throw error;
  }
})()));
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const name of await caches.keys()) {
    if (name.startsWith(prefix) && name !== version) await caches.delete(name);
  }
  await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || r.headers.has('range') || r.headers.has('authorization')) return;
  const url = r.url === scope ? new URL('index.html',scope).href : r.url;
  if (!assets.has(url)) return;
  e.respondWith(caches.open(version).then(c => c.match(url)).then(hit => hit || fetch(r)));
});
"""

REGISTER = """if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register(new URL('sw.js', document.currentScript.src))
    .catch(err => console.warn('Offline installation failed', err.name));
}
"""


def snapshot(case, root):
    files, limit = case["public"], case["max_bytes"]
    if (not isinstance(files, list) or "index.html" not in files or len(files) > 500
            or type(limit) is not int or not 1 <= limit <= 100_000_000):
        raise ValueError("Check public asset list and size limit")
    assets, total = {}, 0
    for key in files:
        if (not re.fullmatch(r"(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-][A-Za-z0-9_.-]*\."
                             r"(?:html|css|js|woff2|jpg|webp|png|svg|ico|webmanifest)", key)
                or key.casefold() in {"sw.js", "offline-register.js"}
                or key.casefold() in {k.casefold() for k in assets}):
            raise ValueError("Invalid public filename")
        path = root/key
        if path.resolve() != path or not path.is_file() or path.stat().st_size + total > limit:
            raise ValueError("Missing, linked or oversized file")
        data = path.read_bytes()
        total += len(data)
        if total > limit:
            raise ValueError("Budget exceeded")
        assets[key] = data
    if b'<script src="offline-register.js" defer></script>' not in assets["index.html"]:
        raise ValueError("Add the exact registration tag to the public index")
    assets["offline-register.js"] = REGISTER.encode()
    hashes = {k: hashlib.sha256(v).hexdigest() for k, v in sorted(assets.items())}
    manifest = json.dumps(hashes, sort_keys=True)
    version = hashlib.sha256((WORKER+manifest).encode()).hexdigest()
    assets["sw.js"] = WORKER.replace("VERSION_ID", json.dumps(version)).replace("FILES", manifest).encode()
    size = sum(map(len, assets.values()))
    if size > limit:
        raise ValueError("Budget includes worker and registration script")
    prior = case.get("previous_hashes", {})
    if not isinstance(prior, dict) or any(not isinstance(v, str) or not re.fullmatch("[a-f0-9]{64}", v)
                                          for v in prior.values()):
        raise ValueError("Expected a previous asset hash map")
    changed = sorted(k for k in hashes if prior.get(k) != hashes[k])
    delta = dict(changed_or_new=changed, removed=sorted(prior.keys()-hashes.keys()),
                 changed_bytes=sum(len(assets[k]) for k in changed))
    return assets, dict(hashes=hashes, delta=delta, bytes=size, version=version, cached=sorted(hashes))


def run(case, root, out=None):
    assets, report = snapshot(case, root.resolve())
    if out:
        if out.exists():
            raise ValueError("Use a fresh output directory")
        out.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
            folder = Path(tmp)/"site"
            folder.mkdir()
            for key, data in assets.items():
                (folder/key).parent.mkdir(parents=True, exist_ok=True)
                (folder/key).write_bytes(data)
            folder.rename(out)
    return report


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--out", type=Path, help="New public site directory")
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        result = run(case, args.case.resolve().parent, args.out)

        print(json.dumps(result, indent=2, allow_nan=False))
    except (KeyError, TypeError, ValueError, OSError, AttributeError, OverflowError, IndexError) as exc:
        if isinstance(exc, KeyError):
            detail = f"Missing key {exc}"
        elif isinstance(exc, FileExistsError):
            detail = "Output exists. Choose a new path"
        elif isinstance(exc, OSError):
            detail = exc.strerror or "File access failed"
        else:
            detail = str(exc) or "Check the input structure"
        clean = "".join(c if c.isprintable() else " " for c in detail)
        parser.error(f"{type(exc).__name__}: {clean[:240]}")


if __name__ == "__main__":
    main()
