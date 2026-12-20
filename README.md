# Lawrence Lane’s GitHub Pages host

[Projects and field notes](https://lbliii.github.io/lbliii/) stay at their existing address. The host root forwards visitors there. Each project publishes its own documentation.

The [root robots file](https://lbliii.github.io/robots.txt) advertises one [sitemap index](https://lbliii.github.io/sitemap.xml). It points directly to each published XML URL set. An index inside another index is invalid. New pages appear through each project's normal build. Furatena publishes separately at [furatena.dev](https://furatena.dev/).

## Maintenance

GitHub Pages publishes the docs directory from main. Keep the verification file in place for Search Console. The landing page uses Plume with its Kida layout. To add a project or change a sitemap location, edit the entries in build.py, rebuild, then check the public XML and the generated files.

```sh
uv run --python 3.14 --with plume-pages==0.4.0 build.py
uv run --python 3.14 --with plume-pages==0.4.0 build.py --check
```

[Google’s sitemap index guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/large-sitemaps) covers directory scope and the per-file limits.

## Discovery checks

Pull requests, main pushes and manual runs verify the redirect, crawler rules, verification file, generated output and live child sitemaps. Run `uv run --python 3.14 --with plume-pages==0.4.0 check_host.py` before the build check above. Each project audits its own exported pages. The host has one forwarding page and no article archive. GitHub Pages still publishes directly from the docs directory.
