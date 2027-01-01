"""score = (1 + friend + author + space + popularity) * freshness, then spread authors."""
from collections import Counter
from math import log1p

def rank(posts, history, friends, likes, comments, now):
    authors, spaces = Counter(), Counter()
    for post, w in history:
        authors[post.author_id] += w
        spaces[post.space_id] += w
    pop = Counter(l.post_id for l in likes)
    for c in comments:
        pop[c.post_id] += 2
    top = max(spaces.values(), default=1)

    def score(p):
        age = (now - p.created).total_seconds() / 86400
        s = 1 + 1.5 * (p.author_id in friends) + .5 * log1p(authors[p.author_id]) \
            + spaces[p.space_id] / top + .4 * log1p(pop[p.id])
        return s / (1 + age) ** 1.2

    seen, scored = Counter(), []
    for p in sorted(posts, key=score, reverse=True):
        scored.append((score(p) * .7 ** seen[p.author_id], p))
        seen[p.author_id] += 1
    return [p for _, p in sorted(scored, key=lambda x: x[0], reverse=True)]
