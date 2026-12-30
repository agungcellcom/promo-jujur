#!/usr/bin/env python3
"""Create a Promo Jujur post page, prepend a home card, and update sitemap.xml."""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_PATH = "/promo-jujur"
SITE_ORIGIN = "https://agungcellcom.github.io/promo-jujur"
TEMPLATE_PATH = ROOT / "templates" / "post.html"
HOME_PATH = ROOT / "index.html"
SITEMAP_PATH = ROOT / "sitemap.xml"

MONTHS_ID = {
    1: "Januari",
    2: "Februari",
    3: "Maret",
    4: "April",
    5: "Mei",
    6: "Juni",
    7: "Juli",
    8: "Agustus",
    9: "September",
    10: "Oktober",
    11: "November",
    12: "Desember",
}

IMAGE_TYPES = {
    ".webp": "image/webp",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".svg": "image/svg+xml",
    ".gif": "image/gif",
}

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Buat artikel baru Promo Jujur: halaman /<slug>/index.html, "
            "kartu di beranda (terbaru di atas), dan entri sitemap.xml."
        )
    )
    parser.add_argument("--slug", required=True, help="Slug URL, contoh: cek-promo-alfamart-awal-januari-2027")
    parser.add_argument("--title", required=True, help="Judul artikel")
    parser.add_argument("--description", required=True, help="Ringkasan / meta description")
    parser.add_argument("--date", required=True, help="Tanggal terbit YYYY-MM-DD")
    parser.add_argument(
        "--verdict",
        required=True,
        help='Label di kartu dan artikel, contoh: "Cek Promo Mingguan" atau "Tips Belanja"',
    )
    parser.add_argument(
        "--featured-image",
        required=True,
        help="Path gambar unggulan, relatif ke root situs atau path file lokal. Contoh: media/artikel.svg",
    )
    body = parser.add_mutually_exclusive_group(required=True)
    body.add_argument("--body", help="HTML isi artikel")
    body.add_argument("--body-file", help="File berisi HTML isi artikel")
    parser.add_argument("--excerpt", help="Teks kartu beranda. Default: sama dengan --description")
    parser.add_argument("--week-range", help='Opsional. Contoh: "1–7 Januari 2027" untuk kotak ringkasan mingguan')
    parser.add_argument("--good-count", type=int, help="Opsional. Jumlah produk Beneran Murah")
    parser.add_argument("--fair-count", type=int, help="Opsional. Jumlah produk Wajar")
    parser.add_argument("--fake-count", type=int, help="Opsional. Jumlah produk Promo Semu")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Timpa /<slug>/index.html jika sudah ada, dan ganti kartu/sitemap untuk slug itu",
    )
    return parser.parse_args()


def die(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_date(value: str) -> date:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        die(f"tanggal harus YYYY-MM-DD, dapat: {value}")
        raise


def format_date_id(value: date) -> str:
    return f"{value.day} {MONTHS_ID[value.month]} {value.year}"


def site_path_for_image(raw: str) -> str:
    path = raw.strip()
    if path.startswith(SITE_ORIGIN):
        path = path[len(SITE_ORIGIN) :]
    if path.startswith(BASE_PATH + "/"):
        path = path[len(BASE_PATH) :]
    if path.startswith("/"):
        path = path[1:]
    return path


def resolve_featured_image(raw: str) -> tuple[str, Path]:
    """Return (site-relative path like media/foo.svg, filesystem path)."""
    given = Path(raw)
    if given.is_file():
        dest_name = given.name
        dest = ROOT / "media" / dest_name
        dest.parent.mkdir(parents=True, exist_ok=True)
        if given.resolve() != dest.resolve():
            shutil.copy2(given, dest)
        return f"media/{dest_name}", dest

    rel = site_path_for_image(raw)
    fs_path = ROOT / rel
    if not fs_path.is_file():
        die(f"gambar unggulan tidak ditemukan: {raw}")
    return rel.replace("\\", "/"), fs_path


def public_src(rel: str) -> str:
    return f"{BASE_PATH}/{rel.lstrip('/')}"


def og_image_for(rel: str, fs_path: Path) -> tuple[str, str]:
    webp = fs_path.with_suffix(".webp")
    if fs_path.suffix.lower() != ".webp" and webp.is_file():
        og_rel = str(Path(rel).with_suffix(".webp")).replace("\\", "/")
        return f"{SITE_ORIGIN}/{og_rel}", "image/webp"
    mime = IMAGE_TYPES.get(fs_path.suffix.lower(), "image/jpeg")
    return f"{SITE_ORIGIN}/{rel}", mime


def load_body(args: argparse.Namespace) -> str:
    if args.body_file:
        path = Path(args.body_file)
        if not path.is_file():
            die(f"file isi tidak ditemukan: {args.body_file}")
        return path.read_text(encoding="utf-8").strip()
    return (args.body or "").strip()


def week_summary_html(args: argparse.Namespace) -> str:
    counts = (args.good_count, args.fair_count, args.fake_count)
    if not args.week_range and all(c is None for c in counts):
        return ""
    if not args.week_range or any(c is None for c in counts):
        die("ringkasan mingguan membutuhkan --week-range, --good-count, --fair-count, dan --fake-count")
    return f"""<aside class="week-summary" aria-labelledby="ringkasan-minggu">
    <p class="kicker" id="ringkasan-minggu">Ringkasan minggu ini</p>
    <p class="week-range">{html.escape(args.week_range)}</p>
    <ul class="week-stats">
      <li><span class="badge badge-good">Beneran Murah</span><strong>{args.good_count}</strong></li>
      <li><span class="badge badge-fair">Wajar</span><strong>{args.fair_count}</strong></li>
      <li><span class="badge badge-fake">Promo Semu</span><strong>{args.fake_count}</strong></li>
    </ul>
  </aside>"""


def render_post(args: argparse.Namespace, featured_rel: str, featured_fs: Path, published: date, body_html: str) -> str:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    canonical = f"{SITE_ORIGIN}/{args.slug}/"
    og_image, og_type = og_image_for(featured_rel, featured_fs)
    json_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": args.title,
        "description": args.description,
        "datePublished": published.isoformat(),
        "dateModified": published.isoformat(),
        "inLanguage": "id",
        "image": og_image,
        "author": {"@type": "Person", "name": "Agung Jatmiko"},
        "publisher": {"@type": "Organization", "name": "Promo Jujur"},
        "mainEntityOfPage": canonical,
        "url": canonical,
    }
    replacements = {
        "{{TITLE}}": html.escape(args.title, quote=True),
        "{{DESCRIPTION}}": html.escape(args.description, quote=True),
        "{{CANONICAL}}": html.escape(canonical, quote=True),
        "{{OG_IMAGE}}": html.escape(og_image, quote=True),
        "{{OG_IMAGE_TYPE}}": html.escape(og_type, quote=True),
        "{{JSON_LD}}": json.dumps(json_ld, ensure_ascii=False, separators=(",", ":")),
        "{{FEATURED_SRC}}": html.escape(public_src(featured_rel), quote=True),
        "{{VERDICT}}": html.escape(args.verdict),
        "{{DATE}}": published.isoformat(),
        "{{DATE_DISPLAY}}": format_date_id(published),
        "{{WEEK_SUMMARY}}": week_summary_html(args),
        "{{BODY}}": body_html,
    }
    rendered = template
    for key, value in replacements.items():
        rendered = rendered.replace(key, value)
    leftover = re.findall(r"\{\{[A-Z0-9_]+\}\}", rendered)
    if leftover:
        die(f"placeholder template belum terisi: {', '.join(leftover)}")
    return rendered


def card_html(args: argparse.Namespace, featured_rel: str, published: date) -> str:
    excerpt = args.excerpt or args.description
    href = f"{BASE_PATH}/{args.slug}/"
    src = public_src(featured_rel)
    title = html.escape(args.title)
    return (
        f'      <li class="post-card">\n'
        f'        <a class="card-media" href="{html.escape(href, quote=True)}">\n'
        f'          <img src="{html.escape(src, quote=True)}" alt="{html.escape(args.title, quote=True)}" width="1200" height="630">\n'
        f"        </a>\n"
        f'        <div class="card-body">\n'
        f'          <p class="kicker">{html.escape(args.verdict)}</p>\n'
        f'          <h2><a href="{html.escape(href, quote=True)}">{title}</a></h2>\n'
        f'          <p class="meta"><time datetime="{published.isoformat()}">{format_date_id(published)}</time></p>\n'
        f'          <p class="excerpt">{html.escape(excerpt)}</p>\n'
        f"        </div>\n"
        f"      </li>\n"
    )


def update_home(args: argparse.Namespace, featured_rel: str, published: date) -> None:
    home = HOME_PATH.read_text(encoding="utf-8")
    slug_href = f"{BASE_PATH}/{args.slug}/"
    if slug_href in home:
        if not args.force:
            die(f"kartu untuk {args.slug} sudah ada di beranda; pakai --force untuk mengganti")
        home = re.sub(
            rf'\s*<li class="post-card">\s*<a class="card-media" href="{re.escape(slug_href)}">.*?</li>\n?',
            "\n",
            home,
            count=1,
            flags=re.S,
        )
    marker = '<ol class="post-list">'
    if marker not in home:
        die("tidak menemukan <ol class=\"post-list\"> di index.html")
    insertion = marker + "\n" + card_html(args, featured_rel, published)
    home = home.replace(marker, insertion, 1)
    HOME_PATH.write_text(home, encoding="utf-8")


def update_sitemap(args: argparse.Namespace, published: date) -> None:
    sitemap = SITEMAP_PATH.read_text(encoding="utf-8")
    loc = f"{SITE_ORIGIN}/{args.slug}/"
    block = (
        "  <url>\n"
        f"    <loc>{loc}</loc>\n"
        f"    <lastmod>{published.isoformat()}</lastmod>\n"
        "  </url>\n"
    )
    if loc in sitemap:
        if not args.force:
            die(f"sitemap sudah memuat {loc}; pakai --force untuk memperbarui lastmod")
        sitemap = re.sub(
            rf"  <url>\s*<loc>{re.escape(loc)}</loc>.*?</url>\n?",
            block,
            sitemap,
            count=1,
            flags=re.S,
        )
    else:
        sitemap = sitemap.replace("</urlset>", block + "</urlset>")
    SITEMAP_PATH.write_text(sitemap, encoding="utf-8")


def main() -> None:
    args = parse_args()
    if not SLUG_RE.match(args.slug):
        die("slug hanya boleh huruf kecil, angka, dan tanda hubung")
    reserved = {"tentang-promo-jujur", "media", "scripts", "templates"}
    if args.slug in reserved:
        die(f"slug dilindungi: {args.slug}")

    published = parse_date(args.date)
    body_html = load_body(args)
    if not body_html:
        die("isi artikel kosong")

    featured_rel, featured_fs = resolve_featured_image(args.featured_image)
    dest_dir = ROOT / args.slug
    dest_file = dest_dir / "index.html"
    if dest_file.exists() and not args.force:
        die(f"{dest_file.relative_to(ROOT)} sudah ada; pakai --force untuk menimpa")

    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_file.write_text(
        render_post(args, featured_rel, featured_fs, published, body_html),
        encoding="utf-8",
    )
    update_home(args, featured_rel, published)
    update_sitemap(args, published)
    print(f"created {dest_file.relative_to(ROOT)}")
    print(f"updated {HOME_PATH.relative_to(ROOT)}")
    print(f"updated {SITEMAP_PATH.relative_to(ROOT)}")
    print(f"url {SITE_ORIGIN}/{args.slug}/")


if __name__ == "__main__":
    main()
