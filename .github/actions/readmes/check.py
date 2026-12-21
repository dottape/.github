"""Read-only README checks. Run at a repository root, optionally with ONLINE=true."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path.cwd()
PUBLIC = {
    "dottape.dev", "community.dottape.dev", "studio.dottape.dev", "stats.dottape.dev", "network.dottape.dev",
    "registry.dottape.dev", "api.dottape.dev", "unstream.app", "github.com", "raw.githubusercontent.com",
    "mise.jdx.dev", "deploy.workers.cloudflare.com", "developers.cloudflare.com", "dash.cloudflare.com",
    "prometheus.io", "www.producthunt.com",
}


def slug(heading):
    return re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")


def check_link(doc, link, tracked, urls):
    url = urlsplit(link)
    if url.netloc:
        if url.hostname in ("localhost", "127.0.0.1"):
            return
        if url.scheme != "https" or url.netloc not in PUBLIC:
            raise ValueError(f"unreviewed external link {link}")
        if link == "https://github.com/dottape/unstream.app":
            return  # Private self-link. Never send credentials to the link checker.
        prefix = "https://raw.githubusercontent.com/dottape/.github/main/"
        if link.startswith(prefix) and doc == Path("profile/README.md"):
            link = "../" + link[len(prefix):]
            url = urlsplit(link)
        else:
            if url.path.endswith(".tape"):
                raise ValueError("link to a catalog page instead of fetching a delivery")
            urls.add(url._replace(fragment="").geturl())
            return
    if url.scheme:
        raise ValueError(f"unsupported link {link}")
    dest = (doc.parent / unquote(url.path) if url.path else doc).resolve().relative_to(ROOT)
    if dest not in tracked and not (dest.is_dir() and any(dest in f.parents for f in tracked)):
        raise ValueError(f"missing tracked path {link}")
    if dest.suffix == ".svg":
        ET.parse(dest)
    if dest.suffix == ".md" and url.fragment:
        names = re.findall(r"^#{1,6}\s+(.+)$", dest.read_text(), re.M)
        if unquote(url.fragment) not in map(slug, names):
            raise ValueError(f"missing heading {link}")


def check_versions(doc, text):
    # Compare labels with the local source of truth when one is present.
    versions = {"v0.1", "v0.2"}
    profiles = {"portable-alpha1", "portable-alpha2"}
    found = set(re.findall(r"\bv0\.\d+\b|portable-alpha\d+\b", text))
    spec = ROOT / "spec"
    if doc in (Path("README.md"), Path("apps/studio/README.md")) and spec.is_dir():
        drafts = {p.parent.name for p in spec.glob("v*/index.md")}
        if drafts != versions:
            raise ValueError(f"review draft inventory {sorted(drafts)}")
        schema = json.loads((spec / "v0.2/manifest.schema.json").read_text())
        if set(schema["properties"]["profile"].get("enum", [])) != profiles:
            raise ValueError("review the portable manifest profiles")
    elif "portable-alpha2" not in found:
        # Other repositories may still document only the original audio profile.
        profiles = {"portable-alpha1"}
    expected = versions | profiles
    if found != expected:
        raise ValueError(f"expected {sorted(expected)}, saw {sorted(found)}")
    if not any("v0.2" in line and re.search(r"\bdraft\b|experiment|prototype", line, re.I)
               for line in text.splitlines()):
        raise ValueError("mark v0.2 as a draft or prototype")
    if re.search(r"reporting is disabled|uses synthetic listening totals|v0\.2 (?:is )?(?:final|stable)", text, re.I):
        raise ValueError("obsolete status for the public pilot or the draft")
    readers = ROOT / "tools/format"
    if (readers / "prepare.mjs").is_file():
        # The illustrated reader also handles audio-only tapes.
        for term in ("v0.1", "portable-alpha2" if "portable-alpha2" in profiles else "portable-alpha1"):
            if not any(readers.glob(f"dottape-{term}*.tar.gz")):
                raise ValueError(f"missing pinned reader for {term}")


def probe(url):
    # GET works for sites that reject HEAD. Never access a local address or accept a
    # redirect outside the reviewed destinations.
    for _ in range(6):
        result = subprocess.run(["curl", "-qfsS", "--max-time", "15", "--retry", "2",
                                 "--proto", "=https", "-o", os.devnull,
                                 "-w", "%{http_code} %{redirect_url}", url],
                                text=True, capture_output=True)
        status, _, dest = result.stdout.partition(" ")
        if status in ("403", "429") or status.startswith("5") or status == "000":
            print(f"::warning::Could not verify {url} (HTTP {status})")
            return
        if result.returncode == 0 and status.startswith("2"):
            return
        if not (status.startswith("3") and urlsplit(dest).netloc in PUBLIC):
            return f"HTTP {status} {url}"
        url = dest
    return f"Too many redirects for {url}"


def main():
    tracked = {Path(p) for p in subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0") if p}
    entry = Path("profile/README.md") if Path("profile/README.md") in tracked else Path("README.md")
    if entry not in tracked:
        sys.exit("Missing main README")
    docs = sorted(f for f in tracked if f.name == "README.md")
    urls, errors = set(), []
    for doc in docs:
        text = doc.read_text()
        if doc in (entry, Path("apps/studio/README.md"), Path("tools/format/README.md")):
            try:
                check_versions(doc, text)
            except ValueError as exc:
                errors.append(f"{doc}: {exc}")
        diagram = re.search(r"^(`{3}|~{3})mermaid\n(?:flowchart|sequenceDiagram)\b.+?^\1$", text, re.M | re.S)
        if doc == entry and (not diagram or ".svg" not in text):
            errors.append(f"{doc}: include a technical plate and Mermaid diagram")
        text = re.sub(r"^(`{3}|~{3})[^\n]*\n.*?^\1\s*$", "", text, flags=re.M | re.S)
        for link in re.findall(r'(?:\]\(|(?:href|src)=")([^"\s)]+)', text):
            try:
                check_link(doc, link, tracked, urls)
            except (ValueError, ET.ParseError, OSError) as exc:
                errors.append(f"{doc}: {exc}")
    online = os.getenv("ONLINE") == "true"
    if online:
        with ThreadPoolExecutor(max_workers=4) as pool:
            errors.extend(error for error in pool.map(probe, sorted(urls)) if error)
    print(f"{len(docs)} READMEs, {len(urls)} public targets, online={online}")
    if errors:
        sys.exit("\n".join(errors))


if __name__ == "__main__":
    main()
