#!/usr/bin/env python3
"""Build the archived Anzaar website into a GitHub Pages-ready directory."""

import argparse
from pathlib import Path
from zipfile import ZipFile


ARCHIVE_ROOT = "stitch_anzaar_luxury_rooftop_dining_website"
PAGES = {
    "home_anzaar_restaurant": ("home", "Home.html"),
    "menu_anzaar_restaurant": ("menu", "Menu.html"),
    "about_us_anzaar_restaurant": ("about", "About.html"),
    "gallery_anzaar_restaurant": ("gallery", "Gallery.html"),
    "reservations_anzaar_restaurant": ("reservations", "Reservations.html"),
    "order_online_anzaar_restaurant": ("order", "OrderOnline.html"),
    "contact_anzaar_restaurant": ("contact", "Contact.html"),
}


def build_site(archive: Path, output: Path) -> None:
    if not archive.is_file():
        raise FileNotFoundError(f"Website archive not found: {archive}")

    output.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive) as source:
        for source_page, (route, filename) in PAGES.items():
            page_prefix = f"{ARCHIVE_ROOT}/{source_page}"
            html_path = f"{page_prefix}/code.html"
            target_dir = output / route
            target_dir.mkdir(parents=True, exist_ok=True)
            (target_dir / filename).write_bytes(source.read(html_path))

            for image in source.namelist():
                image_prefix = f"{page_prefix}/images/"
                if image.startswith(image_prefix) and not image.endswith("/"):
                    destination = target_dir / "images" / image.removeprefix(image_prefix)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(source.read(image))

    (output / "index.html").write_text(
        """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta http-equiv="refresh" content="0; url=home/Home.html">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Anzaar Restaurant</title>
  </head>
  <body>
    <p><a href="home/Home.html">Visit Anzaar Restaurant</a></p>
  </body>
</html>
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path("stitch_anzaar_luxury_rooftop_dining_website.zip"))
    parser.add_argument("--output", type=Path, default=Path("dist"))
    args = parser.parse_args()
    build_site(args.archive, args.output)
