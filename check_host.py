"""Verify the single forwarding page and the public host controls."""

from html.parser import HTMLParser
from urllib.robotparser import RobotFileParser

from build import DOCS, ROOT, entries


class Landing(HTMLParser):
    def __init__(self):
        super().__init__()
        self.destinations = []
        self.titles = 0

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "title":
            self.titles += 1
        if tag == "link" and values.get("rel") == "canonical":
            self.destinations.append(values.get("href"))
        if tag == "meta" and values.get("http-equiv") == "refresh":
            self.destinations.append(values.get("content"))
        if tag == "a":
            self.destinations.append(values.get("href"))


def main():
    parser = Landing()
    parser.feed((DOCS / "index.html").read_text())
    parser.close()
    target = ROOT + "lbliii/"
    if parser.titles != 1 or parser.destinations != [target, f"0; url={target}", "/lbliii/"]:
        raise ValueError("Keep one title and matching canonical, refresh and fallback link")
    robots = RobotFileParser()
    robots.parse((DOCS / "robots.txt").read_text().splitlines())
    if robots.site_maps() != [ROOT + "sitemap.xml"]:
        raise ValueError("Advertise the host index in robots.txt")
    for prefix, sitemap in entries():
        for url in (ROOT, ROOT + "sitemap.xml", prefix, sitemap):
            if not robots.can_fetch("Googlebot", url):
                raise ValueError(f"Blocked by root robots.txt: {url}")
    if not (DOCS / ".nojekyll").exists():
        raise ValueError("Preserve the static Pages marker")
    name = "google5f2426d7aeb66519.html"
    if (DOCS / name).read_text().strip() != f"google-site-verification: {name}":
        raise ValueError("Keep the host verification file intact")


if __name__ == "__main__":
    main()
