#!/usr/bin/env python3
"""Build the Survivor League Planner page from BACKLOG.md.

    python3 tools/planner/build_planner.py            # write tools/planner/planner.html
    python3 tools/planner/build_planner.py --check    # health check only; exit 1 on problems
    python3 tools/planner/build_planner.py --branch main

Reads BACKLOG.md at the repo root, runs the health checks, and fills
tools/planner/template.html with the result. The output, planner.html, is not
committed: Claude publishes it as the planner artifact (see CLAUDE.md).
Standard library only.
"""
import argparse
import html
import json
import os
import re
import subprocess
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BACKLOG = os.path.join(ROOT, 'BACKLOG.md')
TEMPLATE = os.path.join(HERE, 'template.html')
OUT = os.path.join(HERE, 'planner.html')
PLACEHOLDER = '/*__PLANNER_DATA__*/'
REPO_URL = 'https://github.com/jaxdunes/survivor-fantasy-league'

PRIORITIES = ['Critical', 'High', 'Medium', 'Low']
STATUSES = ['Idea', 'Designing', 'Ready', 'Building', 'Built', 'Live', 'Verified', 'Closed']
DONE = {'Live', 'Verified', 'Closed'}
NEEDS_AS_BUILT = {'Built', 'Live', 'Verified'}
TARGETS = ['S51', 'Off-season', 'S52', 'Unplanned']
DESIGNS = ['Open', 'Closed']
EFFORTS = ['S', 'M', 'L', 'XL', '—']
KIND_LABEL = {'BUG': 'Bug', 'OPT': 'Optimization', 'FEAT': 'Feature'}
SECTION_KIND = {'1': 'BUG', '2': 'OPT', '3': 'FEAT'}
REQUIRED_LINES = ['Date Logged', 'Priority', 'Target', 'Design', 'Why']
ID_RE = r'(?:BUG|OPT|FEAT)-\d{3}'

branch = 'main'


# ---------------------------------------------------------------- helpers

def git(*args):
    try:
        return subprocess.run(['git', '-C', ROOT, *args], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ''


def esc(text):
    return html.escape(text, quote=True)


def slug(heading):
    """GitHub's heading anchor: lowercase, punctuation dropped, spaces to hyphens."""
    s = re.sub(r'[^\w\- ]', '', heading.strip().lower())
    return s.replace(' ', '-')


def resolve_url(target):
    """A link target from BACKLOG.md as a GitHub URL, or None if it can't be followed."""
    if target.startswith('https://'):
        return target
    if target.startswith('#'):
        return f'{REPO_URL}/blob/{branch}/BACKLOG.md{target}'
    if re.match(r'^[a-z][a-z0-9+.-]*:', target):  # file:, http:, mailto: ...
        return None
    path = target.split('#')[0]
    kind = 'tree' if path.endswith('/') or os.path.isdir(os.path.join(ROOT, path)) else 'blob'
    return f'{REPO_URL}/{kind}/{branch}/{target}'


LINK_RE = re.compile(r'\[([^\]]+)\]\(([^)\s]+)\)')


def spans(text):
    out = []
    for i, part in enumerate(re.split(r'(`[^`]+`)', text)):
        if i % 2:
            out.append('<code>' + esc(part[1:-1]) + '</code>')
            continue
        t = esc(part)
        t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
        t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', t)
        out.append(t)
    return ''.join(out)


def inline(md, links=True):
    """A small, escaped subset of inline Markdown: links, code, bold, italic."""
    if not links:
        return spans(md)
    out, pos = [], 0
    for m in LINK_RE.finditer(md):
        out.append(spans(md[pos:m.start()]))
        label = inline(m.group(1), links=False)
        url = resolve_url(m.group(2))
        out.append(f'<a href="{esc(url)}" target="_blank" rel="noopener">{label}</a>' if url else label)
        pos = m.end()
    out.append(spans(md[pos:]))
    return ''.join(out)


def plain(md):
    """Markdown cell text without its markup, for comparisons and labels."""
    md = LINK_RE.sub(r'\1', md)
    return re.sub(r'[`*]', '', md).strip()


def first_word(text):
    m = re.match(r'^\W*([A-Za-z][A-Za-z0-9-]*|—)', plain(text))
    return m.group(1) if m else ''


def split_row(line):
    line = line.strip()
    if not (line.startswith('|') and line.endswith('|')):
        return []
    return [c.strip() for c in line[1:-1].split('|')]


def nice_date(iso):
    try:
        return datetime.strptime(iso[:10], '%Y-%m-%d').strftime('%b %-d, %Y')
    except ValueError:
        return iso


# ---------------------------------------------------------------- parsing

def parse(text):
    rows, entries, shipped, stray = [], [], [], []
    section, current, in_code = None, None, False
    for n, line in enumerate(text.split('\n'), 1):
        if line.startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r'^## (\d)\. ', line)
        if m:
            section, current = m.group(1), None
            continue
        if line.startswith('## '):
            section, current = None, None
            continue
        m = re.match(rf'^### \[({ID_RE})\] (.+)$', line)
        if m:
            current = {'id': m.group(1), 'title': m.group(2).strip(), 'heading': line[4:],
                       'section': section, 'line': n, 'fields': []}
            entries.append(current)
            continue
        if line.startswith('[↑') or line.strip() == '---' or line.startswith('#'):
            current = None
            continue
        if current is not None:
            fm = re.match(r'^- \*\*(.+?):\*\*\s*(.*)$', line)
            if fm:
                current['fields'].append({'name': fm.group(1).strip(), 'value': fm.group(2).strip(), 'sub': []})
                continue
            sm = re.match(r'^\s{2,}- (.*)$', line)
            if sm and current['fields']:
                current['fields'][-1]['sub'].append(sm.group(1).strip())
            continue
        cells = split_row(line)
        if not cells:
            continue
        if section in SECTION_KIND:
            idm = re.match(rf'^\[\*\*({ID_RE})\*\*\]\(#([^)]+)\)$', cells[0])
            if idm and len(cells) >= 9:
                title_md, area_md = cells[1], ''
                am = re.match(r'^(.*) · \*([^*]+)\*$', title_md)
                if am:
                    title_md, area_md = am.group(1), am.group(2)
                rows.append({'id': idm.group(1), 'anchor': idm.group(2), 'section': section, 'line': n,
                             'title': title_md, 'area': area_md, 'priority': cells[2], 'status': cells[3],
                             'target': cells[4], 'build': cells[5], 'testing': cells[6],
                             'design': cells[7], 'from': cells[8]})
            elif re.search(ID_RE, cells[0]):
                stray.append((n, cells[0]))
        elif section == '4' and len(cells) >= 4 and re.match(r'^\d{4}-\d{2}-\d{2}$', cells[0]):
            dm = LINK_RE.search(cells[3])
            docs = None
            if dm:
                docs = {'path': plain(dm.group(1)), 'url': resolve_url(dm.group(2))}
            shipped.append({'date': cells[0], 'dateLabel': nice_date(cells[0]), 'kind': plain(cells[1]),
                            'what': inline(cells[2]), 'docs': docs})
    return rows, entries, shipped, stray


def field(entry, name):
    for f in entry['fields'] if entry else []:
        if f['name'].lower() == name.lower():
            return f
    return None


def design_line(entry):
    """(design, build, testing) from '**Design:** Open · **Estimated effort:** Build M · Testing S'."""
    f = field(entry, 'Design')
    if not f:
        return None, None, None
    m = re.search(r'Build\s+(\S+)\s*·\s*Testing\s+(\S+)', plain(f['value']))
    return first_word(f['value']), (m.group(1) if m else None), (m.group(2) if m else None)


# ---------------------------------------------------------------- health check

def health_check(rows, entries, stray):
    issues = []

    def add(item_id, level, message):
        issues.append({'id': item_id, 'level': level, 'message': message})

    row_ids = [r['id'] for r in rows]
    entry_ids = [e['id'] for e in entries]
    for ids, where in ((row_ids, 'table rows'), (entry_ids, 'entries')):
        for i in sorted({i for i in ids if ids.count(i) > 1}):
            add(i, 'error', f'{i} is used by more than one of the {where}. IDs are never reused.')
    for n, cell in stray:
        add(None, 'error', f'BACKLOG.md line {n}: the table row "{plain(cell)}" has the wrong shape '
                           '(it needs 9 columns and an ID like [**FEAT-001**](#slug)).')

    entries_by_id = {e['id']: e for e in entries}
    rows_by_id = {r['id']: r for r in rows}
    known = set(row_ids) | set(entry_ids)

    for r in rows:
        i, e = r['id'], entries_by_id.get(r['id'])
        if not i.startswith(SECTION_KIND[r['section']]):
            add(i, 'error', f'{i} sits in the wrong table: {KIND_LABEL[i.split("-")[0]]} IDs go in their own section.')
        if not e:
            add(i, 'error', f'{i} has a table row but no entry below the table.')
        elif r['anchor'] != slug(e['heading']):
            add(i, 'warn', f'{i}\'s table link points at #{r["anchor"]}, but its heading\'s anchor is '
                           f'#{slug(e["heading"])}. Update the link.')
        status = first_word(r['status'])
        if r['priority'] not in PRIORITIES:
            add(i, 'error', f'{i} has an unknown priority "{plain(r["priority"])}" '
                            f'(use {", ".join(PRIORITIES)}).')
        if status not in STATUSES:
            add(i, 'error', f'{i} has an unknown status "{plain(r["status"])}" (use {", ".join(STATUSES)}).')
        if r['target'] not in TARGETS:
            add(i, 'error', f'{i} has an unknown target "{plain(r["target"])}" (use {", ".join(TARGETS)}).')
        if r['design'] not in DESIGNS and not (r['design'] == '—' and status in DONE):
            add(i, 'error', f'{i} has an unknown design state "{plain(r["design"])}" (use Open or Closed).')
        for col in ('build', 'testing'):
            if r[col] not in EFFORTS:
                add(i, 'error', f'{i} has an unknown {col} estimate "{plain(r[col])}" (use S, M, L, XL or —).')
        if not e:
            continue

        # The row and the entry must say the same thing.
        ep = field(e, 'Priority')
        if ep and first_word(ep['value']) != r['priority']:
            add(i, 'error', f'{i}: the table says priority {r["priority"]}, the entry says '
                            f'{first_word(ep["value"])}.')
        et = field(e, 'Target')
        if et and first_word(et['value']) != r['target']:
            add(i, 'error', f'{i}: the table says target {r["target"]}, the entry says {first_word(et["value"])}.')
        d, b, t = design_line(e)
        if d and d != r['design'] and r['design'] != '—':
            add(i, 'error', f'{i}: the table says design {r["design"]}, the entry says {d}.')
        if b and b != r['build']:
            add(i, 'error', f'{i}: the table says build {r["build"]}, the entry says Build {b}.')
        if t and t != r['testing']:
            add(i, 'error', f'{i}: the table says testing {r["testing"]}, the entry says Testing {t}.')

        # Lines the entry needs.
        if status not in DONE:
            missing = [name for name in REQUIRED_LINES if not field(e, name)]
            if missing:
                add(i, 'warn', f'{i}\'s entry is missing: {", ".join(missing)}.')
            if i.startswith('BUG') and not field(e, 'Cause'):
                add(i, 'warn', f'{i} is an open bug with no Cause line (Known, Likely or Unknown).')
            rd = field(e, 'Remaining design')
            if r['design'] == 'Open' and not rd:
                add(i, 'warn', f'{i}\'s design is Open but nothing says what\'s left to decide '
                               '(add a Remaining design line).')
            if r['design'] == 'Closed' and rd:
                add(i, 'warn', f'{i}\'s design is Closed but it still has Remaining design lines.')
        if status in NEEDS_AS_BUILT and not field(e, 'As built'):
            add(i, 'warn', f'{i} is {status} but has no As built line saying what was checked.')
        dep = field(e, 'Depends on')
        if dep:
            for ref in re.findall(ID_RE, dep['value']):
                if ref not in known:
                    add(i, 'error', f'{i} depends on {ref}, which isn\'t in the backlog.')
        docs = field(e, 'Docs')
        if docs:
            for path in re.findall(r'(?:features|bug_fixes)/[\w\-]+/?', docs['value']):
                if not os.path.isdir(os.path.join(ROOT, path)):
                    add(i, 'error', f'{i}\'s Docs folder {path} doesn\'t exist.')

    for e in entries:
        if e['id'] not in rows_by_id:
            add(e['id'], 'error', f'{e["id"]} has an entry but no row in its table.')
    return issues


# ---------------------------------------------------------------- page data

SHOWN_IN_HEADER = {'priority', 'target', 'design', 'remaining design', 'depends on', 'docs', 'date logged'}


def build_items(rows, entries, issues):
    entries_by_id = {e['id']: e for e in entries}
    issue_count = {}
    for x in issues:
        if x['id']:
            issue_count[x['id']] = issue_count.get(x['id'], 0) + 1
    items = []
    for r in rows:
        e = entries_by_id.get(r['id'])
        status = first_word(r['status'])
        detail = re.sub(r'^\W*[A-Za-z-]+\W*', '', r['status'], count=1).strip()
        kind = r['id'].split('-')[0]
        fields, questions, depends, docs = [], [], [], []
        logged = ''
        if e:
            for f in e['fields']:
                key = f['name'].lower()
                if key == 'design':
                    for s in f['sub']:  # "**Build (M):** ..." explanations
                        sm = re.match(r'^\*\*(.+?):\*\*\s*(.*)$', s)
                        if sm:
                            fields.append({'name': sm.group(1), 'html': inline(sm.group(2))})
                elif key == 'remaining design':
                    if f['value']:
                        fields.append({'name': 'Still to decide', 'html': inline(f['value'])})
                    for s in f['sub']:
                        qm = re.match(r'^\[( |x|X)\]\s*(.*)$', s)
                        if qm:
                            questions.append({'done': qm.group(1) != ' ', 'html': inline(qm.group(2))})
                elif key == 'depends on':
                    depends = sorted(set(re.findall(ID_RE, f['value'])))
                    if plain(f['value']).lower().rstrip('.') not in ('none', ''):
                        fields.append({'name': 'Depends on', 'html': inline(f['value'])})
                elif key == 'docs':
                    for path in re.findall(r'(?:features|bug_fixes)/[\w\-]+/?', f['value']):
                        docs.append({'path': path, 'url': resolve_url(path)})
                elif key == 'date logged':
                    logged = inline(f['value'])
                if key not in SHOWN_IN_HEADER:
                    fields.append({'name': f['name'], 'html': inline(f['value']),
                                   'sub': [inline(s) for s in f['sub']]})
        group = ''
        gm = re.match(r'^(.+) group$', r['area'])
        if gm:
            group = gm.group(1)
        items.append({
            'id': r['id'], 'kind': kind, 'kindLabel': KIND_LABEL[kind],
            'title': inline(r['title']), 'titleText': plain(r['title']),
            'area': '' if group else inline(r['area']), 'group': group,
            'priority': r['priority'], 'status': status, 'statusDetail': inline(detail),
            'target': r['target'] if r['target'] in TARGETS else 'Unplanned',
            'build': r['build'], 'testing': r['testing'], 'design': r['design'], 'from': plain(r['from']),
            'done': status in DONE, 'questions': questions, 'dependsOn': depends, 'docs': docs,
            'fields': fields, 'logged': logged,
            'url': f'{REPO_URL}/blob/{branch}/BACKLOG.md#{slug(e["heading"]) if e else r["anchor"]}',
            'issues': issue_count.get(r['id'], 0),
        })
    return items


def active_season():
    seasons = os.path.join(ROOT, 'seasons')
    try:
        names = sorted(os.listdir(seasons))
    except OSError:
        return ''
    for name in names:
        if name.endswith('.json'):
            try:
                with open(os.path.join(seasons, name)) as fh:
                    d = json.load(fh)
            except (OSError, ValueError):
                continue
            if d.get('status') == 'active':
                return d.get('title', '')
    return ''


def main():
    global branch
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--branch', help='branch the GitHub links point at (default: this branch if it is on '
                                     'GitHub, else main)')
    ap.add_argument('--check', action='store_true', help='print the health check only; exit 1 on problems')
    args = ap.parse_args()

    current = git('rev-parse', '--abbrev-ref', 'HEAD')
    if args.branch:
        branch = args.branch
    elif current and git('rev-parse', '--verify', '--quiet', f'refs/remotes/origin/{current}'):
        branch = current

    with open(BACKLOG, encoding='utf-8') as fh:
        text = fh.read()
    rows, entries, shipped, stray = parse(text)
    issues = health_check(rows, entries, stray)

    errors = sum(1 for x in issues if x['level'] == 'error')
    label = 'All clear' if not issues else f'{len(issues)} problem(s), {errors} error(s)'
    print(f'Health check: {label} ({len(rows)} items, {len(shipped)} shipped before the backlog)')
    for x in issues:
        print(f'  [{x["level"]}] {x["message"]}')
    if args.check:
        sys.exit(1 if issues else 0)

    log = git('log', '-1', '--format=%h%x09%cI', '--', 'BACKLOG.md').split('\t')
    meta = {
        'branch': branch,
        'commit': log[0] if log and log[0] else '',
        'commitDate': nice_date(log[1]) if len(log) > 1 else '',
        'dirty': bool(git('status', '--porcelain', '--', 'BACKLOG.md')),
        'built': datetime.now().strftime('%b %-d, %Y'),
        'backlogUrl': f'{REPO_URL}/blob/{branch}/BACKLOG.md',
        'repoUrl': REPO_URL,
        'season': active_season(),
    }
    data = {'meta': meta, 'items': build_items(rows, entries, issues), 'shipped': shipped, 'health': issues}

    with open(TEMPLATE, encoding='utf-8') as fh:
        template = fh.read()
    if PLACEHOLDER not in template:
        sys.exit(f'{TEMPLATE} has no {PLACEHOLDER} placeholder.')
    blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(template.replace(PLACEHOLDER, blob))
    print(f'Wrote {os.path.relpath(OUT, ROOT)}')


if __name__ == '__main__':
    main()
