from __future__ import annotations

import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD_MODULES = ROOT / "scripts" / "build"
if str(BUILD_MODULES) not in sys.path:
    sys.path.insert(0, str(BUILD_MODULES))

from content_utils import (  # noqa: E402
    as_date,
    as_datetime,
    content_targets,
    image_from_content,
    month_label_from_key,
    parse_front_matter,
    plain_excerpt,
    slug,
)
from content_dates import normalize_markdown_images  # noqa: E402


class ContentUtilsTests(unittest.TestCase):
    def test_front_matter_is_parsed_without_losing_body(self) -> None:
        metadata, body = parse_front_matter(
            "---\ntitle: Énergie et climat\ntags:\n  - science\n---\n\n# Introduction\n"
        )

        self.assertEqual(metadata["title"], "Énergie et climat")
        self.assertEqual(metadata["tags"], ["science"])
        self.assertEqual(body, "# Introduction")

    def test_dates_accept_iso_strings(self) -> None:
        self.assertEqual(as_date("2026-11-25T14:30:00"), date(2026, 11, 25))
        self.assertEqual(as_datetime("2026-11-25T14:30:00"), datetime(2026, 11, 25, 14, 30))
        self.assertEqual(month_label_from_key("2026-11"), "Novembre 2026")

    def test_slug_keeps_unicode_letters_and_normalizes_spacing(self) -> None:
        self.assertEqual(slug("Énergie, climat & société"), "énergie-climat-société")

    def test_card_helpers_extract_image_and_plain_text(self) -> None:
        markdown = "![Démonstration](assets/images/demo.png)\n\n## Titre\nDu **contenu** utile."

        self.assertEqual(image_from_content({}, markdown), "assets/images/demo.png")
        self.assertEqual(
            image_from_content({}, "![Démonstration](/assets/images/demo.png)"),
            "assets/images/demo.png",
        )
        self.assertEqual(
            plain_excerpt(markdown, strip_heading_markers=True),
            "Titre Du **contenu** utile.",
        )

    def test_content_targets_keep_secondary_targets_for_filters(self) -> None:
        primary, filters = content_targets({
            "cible_principale": "Grand public",
            "cibles": ["Scolaires / Étudiants", "Grand public"],
        })

        self.assertEqual(primary, "Grand public")
        self.assertEqual(filters, ["Grand public", "Scolaires / Étudiants"])

    def test_content_targets_fall_back_to_legacy_first_target(self) -> None:
        primary, filters = content_targets({
            "cibles": ["Communauté éducative", "Scientifiques"],
        })

        self.assertEqual(primary, "Communauté éducative")
        self.assertEqual(filters, ["Communauté éducative", "Scientifiques"])

    def test_content_images_are_made_relative_to_nested_pages(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            image = repository / "docs/assets/images/portrait.webp"
            image.parent.mkdir(parents=True)
            image.touch()
            content = (
                "![Portrait](/assets/images/portrait.webp)\n\n"
                '<figure><img src="/assets/images/portrait.webp" alt="Portrait"></figure>'
            )

            normalized = normalize_markdown_images(
                content,
                "contenus/actualites/portrait/",
                repository,
            )

        expected = "../../../assets/images/portrait.webp"
        self.assertIn(f"![Portrait]({expected})", normalized)
        self.assertIn(f'src="{expected}"', normalized)


if __name__ == "__main__":
    unittest.main()
