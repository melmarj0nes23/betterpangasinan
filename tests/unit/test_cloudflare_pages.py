from pathlib import Path

import build

CLOUDFLARE_PAGES_MAX_FILE_BYTES = 25 * 1024 * 1024


def test_cloudflare_pages_artifact_requirements(tmp_path):
    output = tmp_path / "public"
    build.build(output=output, root_compatibility=False)

    assert (output / "404.html").is_file()
    assert (output / "site.webmanifest").is_file()
    assert (output / "robots.txt").is_file()
    headers = (output / "_headers").read_text(encoding="utf-8")
    assert "X-Content-Type-Options: nosniff" in headers
    assert "/data/*" in headers
    assert "/logo.svg" in headers

    index_html = (output / "index.html").read_text(encoding="utf-8")
    for expected in (
        'href="assets/favicon.ico"',
        'href="assets/favicon-32.png"',
        'href="assets/favicon-180.png"',
        'href="site.webmanifest"',
        'property="og:title"',
        'property="og:image"',
        'name="twitter:card"',
        'type="application/ld+json"',
    ):
        assert expected in index_html

    oversized = [
        f"{path.relative_to(output)} ({path.stat().st_size} bytes)"
        for path in output.rglob("*")
        if path.is_file() and path.stat().st_size > CLOUDFLARE_PAGES_MAX_FILE_BYTES
    ]
    assert oversized == []
