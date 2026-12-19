#!/usr/bin/env python3
"""Build the archived Anzaar website into the configured GitHub Pages directory."""

import argparse
import re
from pathlib import Path
from zipfile import ZipFile


ARCHIVE_ROOT = "stitch_anzaar_luxury_rooftop_dining_website"
IMAGE_BY_TITLE = {
    "Mutton Seekh Kabab": "image_4.png",
    "Chicken Malai Boti": "image_5.png",
    "Chicken White Karahi": "image_3.png",
    "Chicken White Karahi (Full)": "image_3.png",
    "Special Mutton Biryani": "image_10.png",
    "Biryani & Chinese Specialties": "image_10.png",
    "Tarragon Chicken Steak": "image_7.png",
    "Alfredo Fettuccine": "image_6.png",
    "Anzaar Special Pizza": "image_8.png",
    "Anzaar Special Pizza (Large)": "image_8.png",
    "Evening Rooftop Terrace": "image_1.png",
    "Main Dining Room": "image_2.png",
    "Family Celebration Table": "image_9.png",
}
PAGES = {
    "home_anzaar_restaurant": ("home", "Home.html"),
    "menu_anzaar_restaurant": ("menu", "Menu.html"),
    "about_us_anzaar_restaurant": ("about", "About.html"),
    "gallery_anzaar_restaurant": ("gallery", "Gallery.html"),
    "reservations_anzaar_restaurant": ("reservations", "Reservations.html"),
    "order_online_anzaar_restaurant": ("order", "OrderOnline.html"),
    "contact_anzaar_restaurant": ("contact", "Contact.html"),
}


def localize_remote_images(html: str) -> str:
    localized_lines = []
    for line in html.splitlines(keepends=True):
        if "https://lh3.googleusercontent.com/aida/" in line:
            title_match = re.search(r"(?:name|title): '([^']+)'", line)
            if not title_match or title_match.group(1) not in IMAGE_BY_TITLE:
                raise ValueError(f"No local image mapping for remote image: {line.strip()}")
            local_path = f"../images/{IMAGE_BY_TITLE[title_match.group(1)]}"
            line = re.sub(r"https://lh3\.googleusercontent\.com/aida/[^']+", local_path, line)
        line = re.sub(r"""(["'])images/""", r"\1../images/", line)
        localized_lines.append(line)
    return "".join(localized_lines)


def build_site(archive: Path, output: Path) -> None:
    if not archive.is_file():
        raise FileNotFoundError(f"Website archive not found: {archive}")

    output.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive) as source:
        image_prefix = f"{ARCHIVE_ROOT}/home_anzaar_restaurant/images/"
        for image in source.namelist():
            if image.startswith(image_prefix) and not image.endswith("/"):
                destination = output / "images" / image.removeprefix(image_prefix)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(source.read(image))

        for source_page, (route, filename) in PAGES.items():
            page_prefix = f"{ARCHIVE_ROOT}/{source_page}"
            html_path = f"{page_prefix}/code.html"
            target_dir = output / route
            target_dir.mkdir(parents=True, exist_ok=True)
            html = source.read(html_path).decode("utf-8")
            (target_dir / filename).write_text(localize_remote_images(html), encoding="utf-8")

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
    parser.add_argument("--output", type=Path, default=Path("."))
    args = parser.parse_args()
    build_site(args.archive, args.output)
