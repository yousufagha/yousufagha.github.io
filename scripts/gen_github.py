#!/usr/bin/env python3
"""Write src/data/github.json: what a visitor sees on the GitHub profile, for the site's GitHub section.

- The contribution calendar and its total come from the public page the profile itself uses, so they match it.
- Pinned repos, merged pull requests and reviews come from the API, public items only.

Usage: python scripts/gen_github.py <user> <output_path>    (GITHUB_TOKEN in the environment)
"""
import datetime, html, json, os, re, sys, urllib.parse, urllib.request


def get(url, token=None, body=None):
    h = {"User-Agent": "Mozilla/5.0"}
    if token:
        h["Authorization"] = f"bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=h, data=body), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def calendar(user):
    page = get(f"https://github.com/users/{user}/contributions")
    total = int(re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)[1].replace(",", ""))
    tips = dict(re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*(\d+|No) contribution', page))
    days = []
    for td in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        at = dict(re.findall(r'([\w-]+)="([^"]*)"', td))
        n = tips.get(at["id"], "No")
        days.append({"d": at["data-date"], "n": 0 if n == "No" else int(n), "l": int(at["data-level"])})
    days.sort(key=lambda x: x["d"])
    assert len(days) > 360 and sum(x["n"] for x in days) == total, "calendar did not add up to its own total"
    return total, days


def search(q, token):
    return json.loads(get("https://api.github.com/search/issues?per_page=100&q=" + urllib.parse.quote(q), token))


def main(user, out):
    token = os.environ["GITHUB_TOKEN"]
    total, days = calendar(user)
    q = ('{user(login:"%s"){pinnedItems(first:6){nodes{... on Repository{nameWithOwner url description isPrivate '
         "stargazerCount primaryLanguage{name color}}}}}}" % user)
    pins = json.loads(get("https://api.github.com/graphql", token, json.dumps({"query": q}).encode()))["data"]["user"]["pinnedItems"]["nodes"]
    merged = search(f"author:{user} type:pr is:merged is:public", token)
    reviews = search(f"reviewed-by:{user} -author:{user} type:pr is:public", token)
    repos = {}
    for p in sorted(merged["items"], key=lambda p: p["closed_at"], reverse=True):
        name = p["repository_url"].split("/repos/")[1]
        if name.split("/")[0].lower() == user.lower():
            continue
        r = repos.setdefault(name, {"name": name, "merged": 0, "latest": html.unescape(p["title"]), "url": p["html_url"], "date": p["closed_at"][:10]})
        r["merged"] += 1
    data = {
        "generated": datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
        "total": total, "days": days, "merged": merged["total_count"], "reviews": reviews["total_count"],
        "pinned": [{"name": p["nameWithOwner"], "url": p["url"], "about": p["description"] or "", "stars": p["stargazerCount"],
                    "lang": (p["primaryLanguage"] or {}).get("name", ""), "color": (p["primaryLanguage"] or {}).get("color", "")}
                   for p in pins if p and not p["isPrivate"]],
        "contributed": list(repos.values()),
    }
    with open(out, "w") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print(f"Wrote {out}: {total} contributions, {data['merged']} merged, {len(data['pinned'])} pinned")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
