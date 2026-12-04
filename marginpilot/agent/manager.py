"""MarginPilot bounded AI editor. Standard library only; no secrets in repository."""
import datetime as dt
import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "data/site.json"
ARTICLES = ROOT / "data/articles.json"
BANNED = re.compile(r"guarantee|risk.free|100% success|get rich|secret hack|studies prove", re.I)

def valid_text(s, lo, hi):
    return isinstance(s, str) and lo <= len(s.strip()) <= hi and "<" not in s and ">" not in s and "http" not in s.lower() and not BANNED.search(s)

def valid_article(a, existing):
    if not isinstance(a, dict):
        return False
    slug = a.get("slug")
    if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+){1,8}", slug):
        return False
    if slug in {x.get("slug") for x in existing}:
        return False
    sections = a.get("sections")
    return (valid_text(a.get("title"), 25, 85) and valid_text(a.get("description"), 50, 180)
            and isinstance(sections, list) and len(sections) in (3, 4)
            and all(isinstance(s, dict) and valid_text(s.get("heading"), 10, 80)
                    and valid_text(s.get("body"), 180, 850) for s in sections))

def get_metrics():
    """Optional manually aggregated metrics from GitHub Actions secret, not public git."""
    try:
        raw = json.loads(os.environ.get("BUSINESS_METRICS_JSON", "{}"))
        if not isinstance(raw, dict):
            return {}
        keys = ("visitors", "checkout_clicks", "orders", "revenue_usd", "fees_usd", "other_costs_usd")
        result = {}
        for key in keys:
            v = raw.get(key, 0)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 1e9:
                return {}
            result[key] = float(v)
        if result["orders"] > result["checkout_clicks"] or result["checkout_clicks"] > result["visitors"]:
            return {}
        return result
    except (TypeError, ValueError):
        return {}

def main():
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key:
        print("No GROQ_API_KEY: no AI changes. Free tools remain fully functional.")
        return
    site = json.loads(SITE.read_text())
    articles = json.loads(ARTICLES.read_text())
    if not isinstance(articles, list) or len(articles) >= 30:
        print("Editorial cap reached or invalid articles."); return
    metrics = get_metrics()
    instruction = (
        "You are a cautious marketing editor for MarginPilot, free service-business pricing calculators. "
        "Goal: sustainable net profit while keeping all mandatory operating costs zero. "
        "Return ONLY a JSON object containing article and copy. article fields: slug (lowercase hyphens), "
        "title (25-85 chars), description (50-180 chars), sections (exactly 3 or 4 objects, "
        "each with heading 10-80 chars and body 180-850 chars). copy fields: hero_title (30-75 chars) "
        "and hero_description (90-220 chars). Write one original high-value educational guide for "
        "independent service providers, using correct math and clearly hypothetical examples. "
        "No invented statistics, testimonials, unverifiable facts, external links, HTML, false urgency, "
        "legal/tax advice or guaranteed financial outcomes. No topic duplication. "
        "Never modify price, checkout, support, security, software, or payment instructions."
    )
    prompt = json.dumps({"existing_titles": [x.get("title") for x in articles],
                         "current_hero": [site.get("hero_title"), site.get("hero_description")],
                         "aggregated_metrics": metrics if metrics else "No real conversion data",
                         "instruction": "Create a fresh useful guide and optional experiment copy."})
    data = json.dumps({"model": os.environ.get("GROQ_MODEL", "llama-3.1-8b-instant"),
                       "temperature": 0.4, "max_tokens": 2200,
                       "response_format": {"type": "json_object"},
                       "messages": [{"role": "system", "content": instruction},
                                    {"role": "user", "content": prompt}]}).encode()
    request = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions",
                                     data=data, method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer "+key})
    try:
        with urllib.request.urlopen(request, timeout=30) as r:
            resp = json.load(r)
        result = json.loads(resp["choices"][0]["message"]["content"])
    except Exception as exc:
        print("Free model request failed; no changes:", type(exc).__name__)
        return
    article = result.get("article") if isinstance(result, dict) else None
    if valid_article(article, articles):
        clean = {"slug": article["slug"], "title": article["title"].strip(),
                 "description": article["description"].strip(),
                 "sections": [{"heading": s["heading"].strip(), "body": s["body"].strip()}
                              for s in article["sections"]]}
        articles.append(clean)
        ARTICLES.write_text(json.dumps(articles, indent=2, ensure_ascii=False)+"\n")
        print("Added one validated guide:", clean["slug"])
    else:
        print("Rejected draft guide (schema or editorial safety gate).")
    # Copy changes require a human-entered real data baseline; never autonomous price changes.
    if metrics.get("visitors", 0) < 100 or metrics.get("orders", 0) < 2:
        print("No measured conversion baseline. Keep landing copy unchanged.")
        return
    try:
        last = dt.date.fromisoformat(site.get("last_ai_copy_update", ""))
    except ValueError:
        last = dt.date(2000, 1, 1)
    today = dt.datetime.now(dt.timezone.utc).date()
    copy = result.get("copy", {}) if isinstance(result, dict) else {}
    if ((today-last).days >= 28 and isinstance(copy, dict)
        and valid_text(copy.get("hero_title"), 30, 75)
        and valid_text(copy.get("hero_description"), 90, 220)):
        # Explicit allowlist: changes exactly 3 fields.
        site["hero_title"] = copy["hero_title"].strip()
        site["hero_description"] = copy["hero_description"].strip()
        site["last_ai_copy_update"] = today.isoformat()
        SITE.write_text(json.dumps(site, indent=2, ensure_ascii=False)+"\n")
        print("Saved reversible landing-copy experiment.")

if __name__ == "__main__":
    main()
