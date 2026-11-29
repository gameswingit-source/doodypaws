# Doody Paws (doodypaws.com)

A static guide site about dog poop: health signs, yard cleanup, disposal, gear and pooper scooper services.
It earns money from affiliate links (Amazon Associates), display ads (AdSense, once approved) and, later,
paid listings for local pooper scooper businesses.

## How it works

- `content/guides/*.html` – articles. First line is `<!--meta {json} -->` (title, description, summary,
  category, date, optional updated/draft), then an HTML fragment.
- `content/pages/*.html` – About, Privacy, Affiliate disclosure.
- `data/links.*.json` – affiliate link keys used as `{{aff:key}}` in articles. The Amazon tracking tag from
  `config.json` is added automatically at build time.
- `config.json` – site settings: `amazon_tag`, `ga4_id`, `google_site_verification`, `adsense_client`,
  `contact_email`.
- `build.py` – builds everything into `docs/`, which GitHub Pages serves.
- `MANAGEMENT.md` – the weekly upkeep checklist.

## Build

```
python build.py                                  # production (doodypaws.com)
python build.py --preview https://user.github.io/doodypaws   # preview on github.io
```

Commit both the sources and `docs/`, then push to `main`.
