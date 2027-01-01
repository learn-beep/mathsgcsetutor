#!/usr/bin/env python3
"""Bring Oak National Academy quiz questions into the site as data.

Oak publishes its Key Stage 1 to 4 lessons, quizzes included, under the Open Government Licence v3.0
through a free API (https://open-api.thenational.academy/). This script is run by hand, a few times a year:
nothing is fetched when a student loads a page, and the API key never goes into the repository or onto Netlify.

Three steps:

  1. fetch    Download units, lessons, third-party restriction flags and quiz questions for one subject
              into .oak-cache/ (ignored by git).
                python3 scripts/oak_import.py fetch --subject maths --key-file "C:/Users/twhit/Sites/oak-key.txt"
  2. suggest  List Oak's units beside our topics, with a first guess at which belong together, and write
              a starting map if there is none. The map is then corrected by hand.
                python3 scripts/oak_import.py suggest --subject maths --topics src/data/topics.json --map scripts/oak-map.json
  3. build    Write the quiz data file the site reads.
                python3 scripts/oak_import.py build --subject maths --map scripts/oak-map.json --out src/data/quizzes.json

What is kept: multiple-choice questions whose question and answers are text only, from lessons Oak marks
as compatible with the Open Government Licence. Anything with an image, and every lesson flagged as holding
restricted third-party content, is left out.
"""
import argparse, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

API = 'https://open-api.thenational.academy/api/v1'
CACHE = '.oak-cache'


def read_key(args):
    key = os.environ.get('OAK_API_KEY', '').strip()
    if args.key_file:
        with open(args.key_file, encoding='utf-8-sig') as f:
            key = f.read().strip()
    if not key:
        sys.exit('No API key. Pass --key-file <path to a text file holding the key> or set OAK_API_KEY.')
    return key


def get(path, key, params=None):
    """One GET. Waits when the hourly allowance is nearly used. Never prints the key."""
    url = API + path + ('?' + urllib.parse.urlencode({k: v for k, v in (params or {}).items() if v is not None}) if params else '')
    for attempt in range(4):
        req = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + key, 'Accept': 'application/json', 'User-Agent': 'oak-import/1.0 (revision site build script)'})  # Oak refuses Python's default User-Agent with 403
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                left = r.headers.get('X-RateLimit-Remaining')
                if left is not None and left.isdigit() and int(left) < 5:
                    print('  allowance nearly used, pausing for a minute', file=sys.stderr); time.sleep(60)
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if e.code == 401:
                sys.exit('Oak refused the key (401). Check the key file holds only the key.')
            if e.code == 429 or e.code >= 500:
                time.sleep(20 * (attempt + 1)); continue
            sys.exit(f'Oak returned {e.code} for {path}')
        except urllib.error.URLError as e:
            time.sleep(10 * (attempt + 1))
    sys.exit(f'Could not reach Oak for {path}')


def paged(path, key, params=None, size=100):
    """Follow offset/limit paging until an empty page comes back. Lists are joined; objects are merged.
    Oak's limit (100 at most) counts lesson rows, not the groups they arrive in, and repeated rows are
    collapsed, so the length of a page says nothing about whether it was the last one."""
    out, offset = None, 0
    while True:
        page = get(path, key, {**(params or {}), 'offset': offset, 'limit': size})
        if not page:
            return out if out is not None else []
        if isinstance(page, dict):
            out = {**(out or {}), **page}
        else:
            out = (out or []) + page
        offset += size


def cache_path(subject):
    return os.path.join(CACHE, f'{subject}.json')


def cmd_fetch(args):
    key = read_key(args)
    ks, subject = args.key_stage, args.subject
    base = f'/key-stages/{ks}/subject/{subject}'
    print(f'Fetching Oak {ks} {subject} ...')
    years = paged(base + '/units', key, {'examBoard': args.board} if args.board else None)
    units = {}
    for y in years:
        for u in y.get('units', []):
            units[u['unitSlug']] = {'title': u['unitTitle'], 'year': y.get('yearSlug', ''), 'boards': [b.get('slug') for b in u.get('examBoards', []) or []]}
    print(f'  {len(units)} units')
    lessons_by_unit = paged(base + '/lessons', key)
    titles = {l['lessonSlug']: l.get('lessonTitle', l['lessonSlug']) for row in lessons_by_unit for l in row.get('lessons', [])}
    for row in lessons_by_unit:
        have = units.setdefault(row['unitSlug'], {'title': row.get('unitTitle', row['unitSlug']), 'year': '', 'boards': []}).setdefault('lessons', [])
        have.extend(l['lessonSlug'] for l in row.get('lessons', []) if l['lessonSlug'] not in have)  # a unit can span pages, and a lesson can be listed twice
    restricted = paged(base + '/check-restricted', key)
    # The reply is keyed by lesson slug; the status is either the value itself or held in a "status"-like field.
    status = {}
    for slug, v in (restricted.items() if isinstance(restricted, dict) else []):
        s = v if isinstance(v, str) else next((str(x) for x in v.values() if isinstance(x, str)), '') if isinstance(v, dict) else ''
        status[slug] = s
    questions = paged(base + '/questions', key)
    by_lesson = {q['lessonSlug']: q for q in questions}
    if not by_lesson:
        # For some subjects (science, Jan 2027) the subject-wide list comes back empty although each lesson's
        # quiz is there. Ask lesson by lesson, and only for lessons Oak marks as compatible with the licence.
        wanted = sorted({l for u in units.values() for l in u.get('lessons', []) if status.get(l) == 'ogl-compatible'})
        print(f'  subject-wide question list is empty; asking for {len(wanted)} lessons one at a time')
        for slug in wanted:
            quiz = get(f'/lessons/{slug}/quiz', key)
            if isinstance(quiz, dict) and (quiz.get('starterQuiz') or quiz.get('exitQuiz')):
                by_lesson[slug] = {'lessonSlug': slug, 'lessonTitle': titles.get(slug, slug), **quiz}
            time.sleep(0.2)
    os.makedirs(CACHE, exist_ok=True)
    with open(cache_path(subject), 'w', encoding='utf-8') as f:
        json.dump({'fetched': time.strftime('%Y-%m-%d'), 'keyStage': ks, 'subject': subject, 'board': args.board, 'units': units, 'restriction': status, 'lessons': by_lesson}, f, ensure_ascii=False)
    n_rest = sum(1 for s in status.values() if s and s != 'ogl-compatible')
    print(f'  {len(by_lesson)} lessons with quizzes, {n_rest} lessons flagged as restricted')
    print(f'Saved to {cache_path(subject)} (not committed).')


def load_cache(subject):
    try:
        with open(cache_path(subject), encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f'No cache for {subject}. Run the fetch step first.')


def load_topics(path):
    with open(path, encoding='utf-8') as f:
        t = json.load(f)
    t = t if isinstance(t, list) else t.get('topics', t)
    return [{'slug': x['slug'], 'name': x.get('name', x['slug'])} for x in t]


STOP = set('a an and the of in to for with on by from using use how what is are its their our your into as at or vs'.split())
def words(s):
    return {w[:-1] if len(w) > 4 and w.endswith('s') else w for w in re.findall(r'[a-z]+', s.lower()) if w not in STOP and len(w) > 2}


def cmd_suggest(args):
    cache, topics = load_cache(args.subject), load_topics(args.topics)
    units = cache['units']
    existing = {}
    if os.path.exists(args.map):
        with open(args.map, encoding='utf-8') as f:
            existing = json.load(f)
    out = {}
    for t in topics:
        tw = words(t['name'] + ' ' + t['slug'].replace('-', ' '))
        scored = sorted(((len(tw & words(u['title'] + ' ' + slug.replace('-', ' '))) / max(1, len(tw)), slug) for slug, u in units.items()), reverse=True)
        guess = [slug for score, slug in scored[:3] if score >= 0.5]
        out[t['slug']] = existing.get(t['slug'], guess)
        mark = 'kept' if t['slug'] in existing else 'guess'
        print(f"{t['slug']:45s} {mark}: {', '.join(out[t['slug']]) or '(none)'}")
    print('\nOak units not used by any topic:')
    used = {u.partition('::')[0] for v in out.values() for u in v}
    for slug, u in sorted(units.items()):
        if slug not in used:
            print(f"  {slug:60s} {u['title']}  [{u.get('year','')}] {','.join(b for b in u.get('boards',[]) if b)}")
    with open(args.map, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=2, ensure_ascii=False); f.write('\n')
    print(f'\nWrote {args.map}. Guesses are a starting point only: correct them by hand, then run build.')


def clean(text):
    return re.sub(r'\s+', ' ', str(text or '')).strip()


def usable(q):
    """Text-only multiple choice with at least one right and one wrong answer."""
    if q.get('questionType') != 'multiple-choice' or q.get('questionImage'):
        return None
    ans = q.get('answers') or []
    if not ans or any(a.get('type') != 'text' or not clean(a.get('content')) for a in ans):
        return None
    right = [i for i, a in enumerate(ans) if a.get('distractor') is False]
    if not right or len(right) == len(ans) or not clean(q.get('question')):
        return None
    return {'q': clean(q['question']), 'options': [clean(a['content']) for a in ans], 'answer': right}


def cmd_build(args):
    cache = load_cache(args.subject)
    with open(args.map, encoding='utf-8') as f:
        mapping = json.load(f)
    units, lessons, restriction = cache['units'], cache['lessons'], cache['restriction']
    out, report = {}, []
    for topic, unit_slugs in mapping.items():
        qs, used_lessons, seen = [], [], set()
        for entry in unit_slugs:
            # An entry is an Oak unit slug, or "unit-slug::pattern" to keep only the lessons of that unit whose
            # title matches the pattern (a regular expression, case ignored). Oak's units are broad: one unit
            # can hold lessons for several of our topics.
            u, _, pattern = entry.partition('::')
            if u not in units:
                print(f'  ! {topic}: unknown Oak unit "{u}"', file=sys.stderr); continue
            for ls in units[u].get('lessons', []):
                row = lessons.get(ls)
                if not row or (restriction.get(ls) and restriction[ls] != 'ogl-compatible'):
                    continue
                if pattern and not re.search(pattern, row.get('lessonTitle', ''), re.I):
                    continue
                got = 0
                # The exit quiz tests the lesson itself; the starter quiz tests what came before it.
                for q in (row.get('exitQuiz') or []) + (row.get('starterQuiz') or [] if args.starter else []):
                    item = usable(q)
                    if not item or item['q'] in seen:
                        continue
                    seen.add(item['q']); item['lesson'] = len(used_lessons); qs.append(item); got += 1
                if got:
                    used_lessons.append({'slug': ls, 'title': row.get('lessonTitle', ls)})
        if len(qs) >= args.min:
            # Spread the kept questions across the lessons rather than taking the first few lessons whole.
            if len(qs) > args.per_topic:
                step = len(qs) / args.per_topic
                qs = [qs[int(i * step)] for i in range(args.per_topic)]
            keep = sorted({q['lesson'] for q in qs})
            renum = {old: new for new, old in enumerate(keep)}
            for q in qs:
                q['lesson'] = renum[q['lesson']]
            out[topic] = {'questions': qs, 'lessons': [used_lessons[i] for i in keep]}
        report.append((topic, len(qs)))
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump({'source': 'Oak National Academy', 'licence': 'Open Government Licence v3.0', 'fetched': cache.get('fetched', ''), 'topics': out}, f, ensure_ascii=False, separators=(',', ':')); f.write('\n')
    for topic, n in report:
        print(f'{topic:45s} {n if n >= args.min else "none (too few usable questions)"}')
    print(f'\n{len(out)} of {len(mapping)} topics have a quiz. Wrote {args.out}.')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    f = sub.add_parser('fetch'); f.add_argument('--subject', required=True); f.add_argument('--key-stage', default='ks4'); f.add_argument('--board', default=None); f.add_argument('--key-file', default=None); f.set_defaults(fn=cmd_fetch)
    s = sub.add_parser('suggest'); s.add_argument('--subject', required=True); s.add_argument('--topics', required=True); s.add_argument('--map', required=True); s.set_defaults(fn=cmd_suggest)
    b = sub.add_parser('build'); b.add_argument('--subject', required=True); b.add_argument('--map', required=True); b.add_argument('--out', required=True)
    b.add_argument('--per-topic', type=int, default=20); b.add_argument('--min', type=int, default=5); b.add_argument('--starter', action='store_true', help='also use starter-quiz questions'); b.set_defaults(fn=cmd_build)
    args = p.parse_args(); args.fn(args)


if __name__ == '__main__':
    main()
