from __future__ import annotations

import re
import sys
from datetime import date, datetime
from pathlib import Path

from mkdocs.structure.files import File, InclusionLevel

BUILD_DIR = Path(__file__).resolve().parent
if str(BUILD_DIR) not in sys.path:
    sys.path.insert(0, str(BUILD_DIR))

from content_utils import (
    DEFAULT_IMAGE,
    as_date as _as_date,
    as_datetime as _as_datetime,
    date_label as _date_label,
    content_targets as _content_targets,
    first_datetime as _first_datetime,
    git_update_date as _git_update_date,
    image_from_content as _image,
    parse_front_matter as _front_matter,
    plain_excerpt,
    slug as _slug,
)


ACTUALITES_DIR = Path("docs/contenus/actualites/posts")
RESSOURCES_DIR = Path("docs/contenus/ressources/posts")
DOCS_REFERENCE_DIR = Path("docs/docs/posts")
EVENTS_DIR = Path("docs/contenus/evenements")
ACTUALITES_PER_PAGE = 12


def _content_added_datetime(data: dict) -> datetime:
    return _first_datetime(data.get("date_publication"), data.get("date"))


def _excerpt(data: dict, body: str) -> str:
    return plain_excerpt(body)


def _post_from_file(path: Path, section: str, repository: Path) -> dict | None:
    data, body = _front_matter(path.read_text(encoding="utf-8"))
    title = data.get("title") or path.stem
    published = _as_datetime(data.get("date"))
    updated = _git_update_date(path, repository)
    display_date = updated or published
    added = _content_added_datetime(data)
    author = data.get("auteur_autre") or data.get("auteur") or ""
    primary_target, filter_targets = _content_targets(data)

    if published == datetime.min:
        return None

    section_details = {
        "actualites": ("contenus/actualites", "Actualité"),
        "ressources": ("contenus/ressources", "Ressource"),
        "docs": ("docs", "Document"),
    }
    url_base, type_label = section_details[section]

    return {
        "title": title,
        "url": f"{url_base}/{_slug(title)}/",
        "image": _image(data, body) or DEFAULT_IMAGE,
        "image_fit": data.get("image_fit") or "cover",
        "excerpt": _excerpt(data, body),
        "date": _date_label(published),
        "date_maj": _date_label(updated) if updated else "",
        "auteur": author,
        "themes": [item for item in data.get("thematiques", []) if item],
        "tags": [item for item in data.get("tags", []) if item],
        "support": [item for item in data.get("support", []) if item],
        "cible_principale": primary_target,
        "cibles": filter_targets,
        "external_url": data.get("url_externe") or "",
        "source": data.get("source") or author,
        "featured": data.get("featured", False) is True,
        "content_type": section,
        "type_label": type_label,
        "published": published,
        "updated": updated,
        "display_date": display_date,
        "added": added,
    }


def _collect_posts(config, posts_dir: Path, section: str) -> list[dict]:
    root = Path(config.config_file_path).parent
    posts_dir = root / posts_dir

    if not posts_dir.exists():
        return []

    posts = []
    for path in posts_dir.glob("*.md"):
        post = _post_from_file(path, section, root)
        if post:
            post["source_path"] = path.relative_to(root).as_posix()
            posts.append(post)

    if section == "ressources":
        return sorted(
            posts,
            key=lambda post: (post["display_date"].date(), post["published"]),
            reverse=True,
        )

    return sorted(posts, key=lambda post: post["published"], reverse=True)


def _feed_event_from_file(path: Path) -> dict | None:
    data, body = _front_matter(path.read_text(encoding="utf-8"))
    event_date = _as_date(data.get("date_debut") or data.get("date"))
    published = _first_datetime(data.get("date_publication"), event_date)
    added = _as_datetime(data.get("date_publication"))
    title = data.get("title") or data.get("titre") or path.stem

    if event_date == date.min or data.get("publie", True) is False:
        return None

    return {
        "title": title,
        "url": f"contenus/evenements/{path.stem}/",
        "image": _image(data, body) or DEFAULT_IMAGE,
        "excerpt": _excerpt({}, body),
        "date": _date_label(published),
        "auteur": data.get("lieu") or "",
        "themes": [data.get("type") or "Évènement"],
        "tags": [item for item in data.get("tags", []) if item],
        "featured": data.get("featured", False) is True,
        "content_type": "evenements",
        "type_label": "Évènement",
        "published": published,
        "added": added,
    }


def _collect_feed_events(config) -> list[dict]:
    events_dir = Path(config.config_file_path).parent / EVENTS_DIR

    if not events_dir.exists():
        return []

    events = []
    for path in events_dir.glob("*.md"):
        event = _feed_event_from_file(path)
        if event:
            events.append(event)

    return sorted(events, key=lambda event: event["published"], reverse=True)


def _event_to_featured_item(event: dict) -> dict:
    return {
        "title": event["title"],
        "url": event["url"],
        "image": event.get("image") or DEFAULT_IMAGE,
        "excerpt": event.get("description") or "",
        "date": event.get("month_label") or event.get("date_debut_label") or "",
        "auteur": event.get("lieu") or "",
        "themes": [event.get("type") or "Évènement"],
        "featured": True,
        "content_type": "evenements",
        "type_label": "Évènement",
        "published": _as_datetime(event.get("date_debut")),
        "added": _as_datetime(event.get("date_publication")),
        "source_path": f"docs/contenus/evenements/{event['entry_id']}.md",
    }


def _event_to_feed_item(event: dict) -> dict:
    return {
        "title": event["title"],
        "url": event["url"],
        "image": event.get("image") or DEFAULT_IMAGE,
        "excerpt": event.get("description") or "",
        "date": event.get("date_debut_label") or event.get("month_label") or "",
        "auteur": event.get("lieu") or "",
        "themes": [event.get("type") or "Évènement"],
        "tags": [item for item in event.get("tags", []) if item],
        "featured": event.get("featured", False) is True,
        "content_type": "evenements",
        "type_label": "Évènement",
        "published": _first_datetime(event.get("date_publication"), event.get("date_ajout"), event.get("date_debut")),
        "added": _as_datetime(event.get("date_publication")),
    }


def _page_url(base_url: str, index: int) -> str:
    return base_url if index == 0 else f"{base_url}page/{index + 1}/"


def _paginate(items: list[dict], base_url: str) -> list[dict]:
    chunks = [
        items[index:index + ACTUALITES_PER_PAGE]
        for index in range(0, len(items), ACTUALITES_PER_PAGE)
    ] or [[]]
    total = len(chunks)
    pages = []

    for index, chunk in enumerate(chunks):
        pagination = None

        if total > 1:
            pagination = {
                "current": index + 1,
                "total": total,
                "prev_url": _page_url(base_url, index - 1) if index > 0 else "",
                "next_url": _page_url(base_url, index + 1) if index < total - 1 else "",
                "pages": [
                    {"number": page_index + 1, "url": _page_url(base_url, page_index)}
                    for page_index in range(total)
                ],
            }

        pages.append({
            "items": chunk,
            "pagination": pagination,
        })

    return pages


# Public API shared by the MkDocs hook and the Zensical preparation layer.
collect_posts = _collect_posts
event_to_feed_item = _event_to_feed_item
paginate = _paginate


def _unique_by_url(items: list[dict]) -> list[dict]:
    seen = set()
    unique = []

    for item in items:
        url = item.get("url")

        if url in seen:
            continue

        seen.add(url)
        unique.append(item)

    return unique


def _generated_actualites_page(config, path: str, view: str, index: int) -> File:
    title = "Actualités"

    return File.generated(
        config,
        path,
        content=(
            "---\n"
            f"title: {title}\n"
            "template: toutes-actualites.html\n"
            f"actualites_view: {view}\n"
            f"actualites_page_index: {index}\n"
            "hide:\n"
            "  - navigation\n"
            "  - toc\n"
            "---\n\n"
            "# Actualités\n"
        ),
        inclusion=InclusionLevel.NOT_IN_NAV,
    )


def on_files(files, config, **kwargs):
    actualites = _collect_posts(config, ACTUALITES_DIR, "actualites")
    events = _collect_feed_events(config)
    feed = sorted(actualites + events, key=lambda item: item["added"], reverse=True)
    feed_pages = _paginate(feed, "contenus/actualites/")
    actualites_only_pages = _paginate(actualites, "contenus/actualites/actualites/")

    for index in range(1, len(feed_pages)):
        files.append(_generated_actualites_page(config, f"contenus/actualites/page/{index + 1}.md", "actualites", index))

    for index in range(0, len(actualites_only_pages)):
        files.append(_generated_actualites_page(config, f"contenus/actualites/actualites/{'index' if index == 0 else f'page/{index + 1}'}.md", "actualites_only", index))

    return files


def on_env(env, config, files, **kwargs):
    actualites = _collect_posts(config, ACTUALITES_DIR, "actualites")
    ressources = _collect_posts(config, RESSOURCES_DIR, "ressources")
    docs_reference = _collect_posts(config, DOCS_REFERENCE_DIR, "docs")
    feed_events = []
    featured_events = []
    all_events = env.globals.get("all_evenements", [])

    for event in all_events:
        if not event.get("publie"):
            continue

        feed_events.append(_event_to_feed_item(event))

        if event.get("featured"):
            featured_events.append(_event_to_featured_item(event))

    selected_featured = [
        post
        for post in actualites + ressources + docs_reference
        if post["featured"]
    ] + featured_events
    selected_featured = sorted(selected_featured, key=lambda item: item["published"], reverse=True)
    home_featured_items = selected_featured
    home_featured_urls = {item["url"] for item in home_featured_items}
    latest_actualites = [
        post for post in actualites
        if post["url"] not in home_featured_urls
    ]
    actualites_feed = sorted(actualites + feed_events, key=lambda item: item["added"], reverse=True)

    env.globals["featured_actualites"] = latest_actualites[:4]
    env.globals["home_featured_items"] = home_featured_items
    env.globals["all_actualites"] = actualites
    env.globals["actualites_feed_pages"] = _paginate(actualites_feed, "contenus/actualites/")
    env.globals["actualites_only_pages"] = _paginate(actualites, "contenus/actualites/actualites/")
    env.globals["featured_resources"] = ressources[:3]
    env.globals["all_resources"] = ressources
    return env
