from pathlib import Path

import build

CLOUDFLARE_PAGES_MAX_FILE_BYTES = 25 * 1024 * 1024


def test_cloudflare_pages_artifact_requirements(tmp_path):
    output = tmp_path / "public"
    build.build(output=output, root_compatibility=False)

    assert (output / "404.html").is_file()
    headers = (output / "_headers").read_text(encoding="utf-8")
    assert "X-Content-Type-Options: nosniff" in headers
    assert "/data/*" in headers

    oversized = [
        f"{path.relative_to(output)} ({path.stat().st_size} bytes)"
        for path in output.rglob("*")
        if path.is_file() and path.stat().st_size > CLOUDFLARE_PAGES_MAX_FILE_BYTES
    ]
    assert oversized == []
