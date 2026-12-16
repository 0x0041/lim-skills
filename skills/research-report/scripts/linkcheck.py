# Vault check before assembling a report: (1) file and folder names with mixed alphabets in one word;
# (2) wiki-links [[...]] that point to nothing;
# (3) words in the text where Cyrillic is glued to Latin (code blocks and inline code are skipped).
# Run: python3 linkcheck.py [vault root] [subfolder or file ...]
# The default root is $OBSIDIAN_VAULT_PATH, otherwise $NOTES_VAULT_PATH. Without subfolders all
# .md files of the root are checked.
import difflib
import os
import re
import sys
import unicodedata

argv = sys.argv[1:]
root = os.path.expanduser(argv.pop(0)) if argv and not argv[0].startswith('-') else (
    os.environ.get('OBSIDIAN_VAULT_PATH') or os.environ.get('NOTES_VAULT_PATH') or '')
if not root:
    print('vault root is not set: pass it as the first argument or set OBSIDIAN_VAULT_PATH / NOTES_VAULT_PATH')
    sys.exit(2)
root = os.path.abspath(root)


def script_of(ch):
    name = unicodedata.name(ch, '')
    return 'lat' if 'LATIN' in name else 'cyr' if 'CYRILLIC' in name else None


def mixed_words(name):
    bad = []
    for w in re.split(r'[\s\-.—_]+', name):
        scripts = {script_of(ch) for ch in w if ch.isalpha()}
        scripts.discard(None)
        if len(scripts) > 1:
            bad.append(w)
    return bad


SKIP = {'.git', '.obsidian', 'node_modules', '.venv', '.trash'}
names, files = [], []
for base, dirs, fs in os.walk(root):
    dirs[:] = [d for d in dirs if d not in SKIP]
    rel = os.path.relpath(base, root)
    for n in dirs + fs:
        names.append(os.path.normpath(os.path.join(rel, n)) if rel != '.' else n)
    files += [os.path.join(base, f) for f in fs if f.endswith('.md')]

print('root:', root, '| .md files:', len(files))
print('== 1. Mixed alphabets in names')
mixed = [n for n in names if mixed_words(n)]
for n in mixed[:40]:
    print('  ', n, '->', ' '.join(mixed_words(n)))
print('mixed total:', len(mixed))

print('== 2. Wiki-links without a target')
scopes = [os.path.join(root, a) if not os.path.isabs(a) else a for a in argv] or [root]
todo = []
for s in scopes:
    if os.path.isdir(s):
        for base, dirs, fs in os.walk(s):
            dirs[:] = [d for d in dirs if d not in SKIP]
            todo += [os.path.join(base, f) for f in fs if f.endswith('.md')]
    elif os.path.exists(s):
        todo.append(s)
by_base = {}
for n in names:
    by_base.setdefault(os.path.basename(n).removesuffix('.md'), []).append(n)
link_re = re.compile(r'\[\[([^\]\|#]+)(?:[#\|][^\]]*)?\]\]')
broken, total = [], 0
for p in todo:
    text = open(p, encoding='utf-8', errors='replace').read()
    for m in link_re.finditer(text):
        t = m.group(1).strip().rstrip('\\').strip()
        total += 1
        cands = [os.path.join(root, t), os.path.join(root, t + '.md'),
                 os.path.join(os.path.dirname(p), t), os.path.join(os.path.dirname(p), t + '.md')]
        if not any(os.path.exists(c) for c in cands) and os.path.basename(t).removesuffix('.md') not in by_base:
            broken.append((os.path.relpath(p, root), t))
print('files checked:', len(todo), '| links:', total, '| broken:', len(broken))
for f, t in broken[:40]:
    close = difflib.get_close_matches(t, names, n=1, cutoff=0.6)
    print('  ', f, '->', t, '| mixed alphabets:', mixed_words(t), '| closest:', close[:1])
print('== 3. Mixed alphabets in text')
# A word in which Cyrillic is glued to Latin is a stray Latin letter inside a Russian word,
# invisible to the eye. Code blocks and inline code are skipped: in identifiers alphabets are mixed legitimately.
texthits = []
word_re = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")
code_re = re.compile(r'`[^`\n]*`')
for p in todo:
    fenced = False
    for no, line in enumerate(open(p, encoding='utf-8', errors='replace').read().split('\n'), 1):
        if line.lstrip().startswith('```'):
            fenced = not fenced
            continue
        if fenced:
            continue
        for m in word_re.finditer(code_re.sub(' ', line)):
            if mixed_words(m.group(0)):
                texthits.append((os.path.relpath(p, root), no, m.group(0)))
print('words with mixed alphabets:', len(texthits))
for f, no, w in texthits[:40]:
    print('  ', f + ':' + str(no), '->', w)
sys.exit(1 if (broken or mixed or texthits) else 0)
