from __future__ import annotations

import sys
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import zensical  # noqa: E402
from scripts.build import search_metadata  # noqa: E402
from scripts.build.home_hero_images import collect_home_hero_images  # noqa: E402


class ZensicalWrapperTests(unittest.TestCase):
    def test_serializable_converts_nested_dates(self) -> None:
        value = {
            "date": date(2026, 11, 25),
            "items": [datetime(2026, 11, 25, 14, 30)],
        }

        self.assertEqual(
            zensical._serializable(value),
            {"date": "2026-11-25", "items": ["2026-11-25T14:30:00"]},
        )

    def test_generated_config_targets_staged_docs_and_zensical_search(self) -> None:
        config = zensical._generated_configuration({"partners": ["Inria"]})

        self.assertEqual(config["docs_dir"], ".zensical/docs")
        self.assertEqual(config["theme"]["variant"], "classic")
        self.assertNotIn("hooks", config)
        self.assertIn({"search": {"lang": "fr"}}, config["plugins"])
        self.assertEqual(config["extra"]["partners"], ["Inria"])

    def test_resources_and_actualites_share_editorial_taxonomies(self) -> None:
        config = yaml.safe_load((ROOT / "docs/admin/config.yml").read_text(encoding="utf-8"))
        collections = {
            collection["name"]: collection
            for collection in config["collections"]
        }
        resource_fields = {
            field["name"]: field
            for field in collections["ressources"]["fields"]
        }
        news_fields = {
            field["name"]: field
            for field in collections["actualites"]["fields"]
        }

        for field_name in (
            "image_fit",
            "date_sujet",
            "langue",
            "auteur",
            "auteur_autre",
            "contact",
            "referent_scientifique",
            "thematiques",
            "domaines",
            "cible_principale",
            "cibles",
            "territoire",
        ):
            self.assertEqual(
                news_fields[field_name],
                resource_fields[field_name],
            )

        self.assertEqual(news_fields["territoire"]["widget"], "territory-select")

    def test_contact_is_not_exposed_in_search_metadata(self) -> None:
        self.assertNotIn("contact", search_metadata.SEARCHABLE_FIELDS)

    def test_home_hero_collects_supported_centre_images(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = Path(directory)
            images = repository / "docs/assets/images/Centresinria"
            nested = images / "Sous-dossier"
            nested.mkdir(parents=True)
            (images / "Paris.JPG").touch()
            (nested / "Lyon.webp").touch()
            (images / "notes.txt").touch()

            collected = collect_home_hero_images(repository)

        self.assertEqual(
            collected,
            [
                "assets/images/Centresinria/Paris.JPG",
                "assets/images/Centresinria/Sous-dossier/Lyon.webp",
            ],
        )


if __name__ == "__main__":
    unittest.main()
