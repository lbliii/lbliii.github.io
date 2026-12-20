"""Build the root site and verify its live project sitemaps with --check."""

import sys
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

from plume import Page

ROOT = "https://lbliii.github.io/"
SITE = Path(__file__).parent
DOCS = SITE / "docs"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
PROJECTS = (
    "bengal", "chirp", "kida", "lbliii", "milo-cli", "patitas", "plume",
    "pounce", "rosettes", "zoomies",
)


def entries():
    # An index must link directly to URL sets. Avoid nesting the project indexes.
    for project in PROJECTS:
        prefix = f"{ROOT}{project}/"
        path = "sitemap.xml" if project in {"bengal", "lbliii"} else f"sitemaps/{project}.xml"
        yield prefix, prefix + path


def check(prefix, url):
    request = Request(url, headers={"User-Agent": "BengalSitemapCheck/1.0"})
    with urlopen(request, timeout=20) as response:
        if response.status != 200 or response.geturl() != url:
            raise ValueError(f"Unexpected response for {url}")
        xml = response.read(52_428_801)
    if len(xml) > 52_428_800:
        raise ValueError(f"Sitemap exceeds 50 MiB at {url}")
    doc = ET.fromstring(xml)
    if doc.tag != f"{{{NS}}}urlset":
        raise ValueError(f"Expected a URL set at {url}")
    urls = [node.findtext(f"{{{NS}}}loc", "") for node in doc.findall(f"{{{NS}}}url")]
    if not (0 < len(urls) <= 50_000) or len(urls) != len(set(urls)):
        raise ValueError(f"Check URL count and duplicates in {url}")
    for value in urls:
        if not value.startswith(prefix) or "#" in value or any(c.isspace() for c in value):
            raise ValueError(f"Unexpected URL {value!r} in {url}")
    return len(urls)


def main():
    index = ET.Element("sitemapindex", xmlns=NS)
    for prefix, url in entries():
        if "--check" in sys.argv:
            print(url, check(prefix, url))
        ET.SubElement(ET.SubElement(index, "sitemap"), "loc").text = url
    ET.indent(index)
    xml = ET.tostring(index, encoding="utf-8", xml_declaration=True) + b"\n"
    html = Page.load(SITE / "index.plume").render().strip() + "\n"
    for filename, content in (("sitemap.xml", xml), ("index.html", html.encode())):
        path = DOCS / filename
        if "--check" in sys.argv:
            if path.read_bytes() != content:
                raise ValueError(f"Rebuild {filename} with python build.py")
        else:
            path.write_bytes(content)


if __name__ == "__main__":
    main()
