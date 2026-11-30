"""Automatic image assets for LeafDoc AI.

Images are loaded from Unsplash's image CDN, so no manual photo upload is needed.
An internet connection is required to display these photographs.
"""
from html import escape
from urllib.parse import quote

_PHOTOS = {
    "hero": "https://images.unsplash.com/photo-1500382017468-9049fed747ef?auto=format&fit=crop&w=1800&q=85",
    "farmers": "https://images.unsplash.com/photo-1500937386664-56d1dfef3854?auto=format&fit=crop&w=1200&q=85",
    "scan": "https://images.unsplash.com/photo-1416879595882-3373a0480b5b?auto=format&fit=crop&w=1200&q=85",
    "tomato": "https://images.unsplash.com/photo-1546094096-0df4bcaaa337?auto=format&fit=crop&w=1000&q=85",
    "potato": "https://images.unsplash.com/photo-1518977676601-b53f82aba655?auto=format&fit=crop&w=1000&q=85",
    "pepper": "https://images.unsplash.com/photo-1563565375-f3fdfdbefa83?auto=format&fit=crop&w=1000&q=85",
}


def source(name):
    """Return (image URL, True) for a built-in photograph."""
    url = _PHOTOS.get(name)
    return (url, True) if url else ("", False)


def img(name, alt, css="pic"):
    """Return responsive HTML for a built-in photograph."""
    url, found = source(name)
    if not found:
        return ""
    return (
        f'<img class="{escape(css)}" src="{url}" alt="{escape(alt)}" '
        'loading="lazy" decoding="async" />'
    )


def hero_style():
    """Apply the built-in hero photograph with a dark overlay for readable text."""
    url, found = source("hero")
    if not found:
        return ""
    return f"""
    <style>
      .stApp .hero {{
        background-image:
          linear-gradient(90deg, rgba(3,18,9,.96) 0%, rgba(5,35,16,.82) 54%, rgba(5,35,16,.35) 100%),
          url("{url}") !important;
        background-size: cover !important;
        background-position: center 48% !important;
      }}
    </style>
    """
