#!/usr/bin/env python3
"""Catalog consistency checks for the claude-crew plugin.

Run from the repository root: python3 scripts/check-catalog.py [root]
Exits 1 when it finds an issue or a consistency issue, 0 otherwise.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

P = 'agent-crew:'
PREFIX_PLACEHOLDERS = ('<name>', '<agent>')
PREFIX_USE = re.compile(re.escape(P) + r'(<[a-z]+>|[a-z0-9][a-z0-9-]*)?')
MAX_DESCRIPTION = 250  # skills; keeps more descriptions in the session's skill listing (hard limit 1,536)
COLLIDE = {'verify', 'doctor', 'batch', 'ship', 'steward', 'skill-doctor', 'dataviz', 'safe-system-change', 'systematic-debugging',
           'code-review', 'security-review', 'simplify', 'init', 'run', 'loop', 'schedule', 'review', 'debug', 'help', 'plan',
           'status', 'cleanup', 'publish', 'ingest', 'onboard', 'research', 'finding', 'kpi', 'interview', 'handover', 'strategic'}
AGENT_SECTIONS = ('## Reasoning', '## Responsibilities', '## Skillset', '## When invoked', '## Boundaries', '## Output', '## Memory')
STD = ["Load a skill with the Skill tool before doing its task. Load only what the task needs. Always use the fully qualified names below; bare names can collide with built-in or other plugins' skills.",
       "4. Load the matching skill(s) and follow their procedure.",
       "5. Produce the deliverable and check it against the skill's quality checklist.",
       "6. Report in the operating-principles format. Save durable learnings to memory."]
IGNORED_FIELDS = ('hooks:', 'mcpServers:', 'permissionMode:', 'initialPrompt:', 'thinking:')


def read(path: Path) -> str:
    return path.read_text(encoding='utf-8')


def fm(path: Path):
    t = read(path)
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', t, re.S)
    if not m:
        return None, t
    d, key = {}, None
    for line in m.group(1).splitlines():
        if re.match(r'^\s+- ', line) and key:
            if not isinstance(d.get(key), list):
                d[key] = []
            d[key].append(line.strip()[2:].strip())
            continue
        k, _, v = line.partition(':')
        key = k.strip()
        d[key] = v.strip()
    return d, m.group(2)


def check_skills(skills: dict, used: dict) -> list:
    issues = []
    for name, p in sorted(skills.items()):
        d, body = fm(p)
        if not d:
            issues.append(f'{p}: no frontmatter')
            continue
        if d.get('name') != name:
            issues.append(f'{p}: name {d.get("name")!r} != dir {name!r}')
        desc = d.get('description', '')
        if not desc:
            issues.append(f'{p}: missing description')
        if len(desc) > MAX_DESCRIPTION:
            issues.append(f'{p}: description {len(desc)} chars > {MAX_DESCRIPTION}')
        n = read(p).count('\n')
        if n >= 500:
            issues.append(f'{p}: {n} lines >= 500')
        for link in re.findall(r'\]\(([^)#]+)\)', body):
            if not (p.parent / link).exists():
                issues.append(f'{p}: broken link {link}')
        for ref in set(re.findall(r'`([a-z0-9]+(?:-[a-z0-9]+)+)`', body)):
            if ref in skills and ref != name:
                used.setdefault(ref, set()).add(f'skill:{name}')
            elif ref in COLLIDE:
                issues.append(f'{p}: collision-prone bare reference `{ref}`')
    return issues


def check_agents(root: Path, skills: dict, used: dict) -> list:
    issues = []
    for p in sorted(root.glob('agents/*.md')):
        d, body = fm(p)
        if d is None:
            issues.append(f'{p}: no frontmatter')
            continue
        a = d.get('name')
        if a != p.stem:
            issues.append(f'{p}: name {a!r} != file')
        if d.get('model') not in {'opus', 'sonnet', 'haiku', 'fable', 'inherit'}:
            issues.append(f'{p}: model {d.get("model")!r} not an alias')
        if d.get('effort') not in {'low', 'medium', 'high', 'xhigh', 'max'}:
            issues.append(f'{p}: effort {d.get("effort")!r}')
        tools = [t.strip() for t in d.get('tools', '').split(',')]
        pre = d.get('skills', []) if isinstance(d.get('skills'), list) else []
        for s in pre:
            if s not in skills:
                issues.append(f'{p}: preload skill {s} missing')
            used.setdefault(s, set()).add(f'preload:{a}')
        table = re.findall(r'^\| .+ \| `([^`]+)` \|$', body, re.M)
        if table and 'Skill' not in tools:
            issues.append(f'{p}: skillset but no Skill tool')
        for t in table:
            if not t.startswith(P):
                issues.append(f'{p}: bare skill name in table: {t}')
                continue
            s = t[len(P):]
            if s not in skills:
                issues.append(f'{p}: table skill {s} missing')
            used.setdefault(s, set()).add(f'agent:{a}')
        for need in AGENT_SECTIONS:
            if need not in body:
                issues.append(f'{p}: missing section {need}')
        print(f'agent {a}: model={d.get("model")} effort={d.get("effort")} memory={d.get("memory")} tools={len(tools)} preload={pre} skillset={len(table)}')
    return issues


def check_prefix(root: Path, skills: dict, agents: list) -> list:
    """Every agent-crew: reference names an existing agent or skill, or is a <name> or <agent> placeholder."""
    names = set(skills) | set(agents)
    paths = list(root.glob('agents/*.md')) + list(root.glob('skills/**/*.md'))
    paths += [p for p in root.glob('templates/*') if p.is_file()] + [root / 'SETUP.md']
    issues = []
    for p in sorted(set(paths)):
        if not p.is_file():
            continue
        for m in PREFIX_USE.finditer(read(p)):
            ref = m.group(1)
            if ref not in PREFIX_PLACEHOLDERS and ref not in names:
                issues.append(f'{p}: {P}{ref or ""} names no agent or skill')
    return issues


def check_routing(root: Path, agents: list) -> list:
    routing = root / 'skills/orchestration/routing.md'
    if not routing.is_file():
        return [f'{routing}: missing']
    rows = set(re.findall(r'^\| ([a-z0-9-]+) \|', read(routing), re.M))
    return [f'{routing}: no row for agent {a}' for a in agents if a not in rows]


def check_readme_counts(root: Path, n_agents: int, n_skills: int) -> list:
    readme = root / 'README.md'
    if not readme.is_file():
        return [f'{readme}: missing']
    text, out = read(readme), []
    for label, pattern, real in (('Agents', r'^\| Agents \| (\d+) in', n_agents), ('Skills', r'^\| Skills \| (\d+),', n_skills)):
        m = re.search(pattern, text, re.M)
        if not m:
            out.append(f'README.md: no "| {label} | N ..." row in the at-a-glance table')
        elif int(m.group(1)) != real:
            out.append(f'README.md: at-a-glance {label} says {m.group(1)}, {real} on disk')
    return out


def check_installer_catalog(root: Path, skills: dict, agents: list) -> list:
    out = []
    cat = json.loads(read(root / 'install/categories.json'))
    listed = [a for c in cat['categories'] for a in c['agents']]
    for a in sorted(set(listed)):
        if listed.count(a) > 1:
            out.append(f'install/categories.json: {a} is listed {listed.count(a)} times')
    out += [f'install/categories.json: {a} has no agent file' for a in sorted(set(listed) - set(agents))]
    out += [f'install/categories.json: agent {a} is in no category' for a in sorted(set(agents) - set(listed))]
    out += [f'install/categories.json: always_skills {s} missing' for s in cat['always_skills'] if s not in skills]
    spec = importlib.util.spec_from_file_location('release', Path(__file__).resolve().parent / 'release.py')
    release = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(release)
    if (root / 'SHA256SUMS').is_file() and read(root / 'SHA256SUMS') != release.render(root):
        out.append('SHA256SUMS is stale: run python3 scripts/release.py')
    return out


def check_consistency(root: Path, skills: dict, agents: list) -> list:
    extra = []
    for p in sorted(root.glob('agents/*.md')):
        t = read(p)
        extra += [f'{p}: missing standard line: {s[:60]}…' for s in STD if s not in t]
        if 'what the code does not show' not in t and 'what the repository does not show' not in t:
            extra.append(f'{p}: memory section not aligned with built-in memory rule')
        head = t.split('---')[1] if t.startswith('---') else ''
        extra += [f'{p}: field {f} is ignored for plugin agents' for f in IGNORED_FIELDS if f'\n{f}' in '\n' + head]
    for name, p in sorted(skills.items()):
        if name == 'operating-principles':
            continue
        t = read(p)
        extra += [f'{p}: missing section {h}' for h in ('## Quality checklist', '## Pitfalls') if h not in t]
    extra += check_installer_catalog(root, skills, agents)
    extra += check_routing(root, agents)
    extra += check_readme_counts(root, len(agents), len(skills))
    return extra


def main(argv) -> int:
    root = Path(argv[0]) if argv else Path('.')
    skills = {p.parent.name: p for p in root.glob('skills/*/SKILL.md')}
    agents = sorted(p.stem for p in root.glob('agents/*.md'))
    used = {}
    issues = check_skills(skills, used) + check_agents(root, skills, used) + check_prefix(root, skills, agents)
    print(f'\nskills={len(skills)} agents={len(agents)}')
    print('orphan skills:', [s for s in skills if s not in used] or 'none')
    print('skill usage:')
    for s, v in sorted(used.items()):
        print(f'  {s}: {sorted(v)}')
    print('\nISSUES:', len(issues))
    for i in issues:
        print(' -', i)
    extra = check_consistency(root, skills, agents)
    print('CONSISTENCY ISSUES:', len(extra))
    for i in extra:
        print(' -', i)
    return 1 if issues or extra else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
