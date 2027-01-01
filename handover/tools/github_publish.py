#!/usr/bin/env python3
"""
Публикация сайта и APK на GitHub: репозиторий → файлы → GitHub Pages → Release.

Токен берётся из переменной GITHUB_TOKEN или из файла .secrets/github_token.txt
(классический PAT со scope: repo, workflow — или fine-grained с Contents/Pages/Administration: write).

Запуск:
    python3 tools/github_publish.py --dry-run      # что будет сделано, без сети
    python3 tools/github_publish.py                # сделать
    python3 tools/github_publish.py --repo suno-arranger --tag v1.10 --dir web
"""
import argparse, base64, json, os, pathlib, sys, urllib.error, urllib.request, urllib.parse

API = 'https://api.github.com'
UPLOADS = 'https://uploads.github.com'
ROOT = pathlib.Path(__file__).resolve().parent.parent

SKIP = {'.git'}


def token():
    t = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    if t:
        return t.strip()
    f = ROOT / '.secrets' / 'github_token.txt'
    if f.exists():
        return f.read_text(encoding='utf8').strip()
    return ''


def call(method, url, tok, data=None, raw=None, ctype='application/json'):
    body = raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header('Authorization', 'Bearer ' + tok)
    req.add_header('Accept', 'application/vnd.github+json')
    req.add_header('User-Agent', 'suno-arranger-publisher')
    if body is not None:
        req.add_header('Content-Type', ctype)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            txt = r.read().decode('utf8', 'replace')
            return r.status, (json.loads(txt) if txt.strip() else {})
    except urllib.error.HTTPError as e:
        txt = e.read().decode('utf8', 'replace')
        try:
            return e.code, json.loads(txt)
        except Exception:
            return e.code, {'message': txt[:500]}


def collect(dirpath):
    files = []
    for p in sorted(pathlib.Path(dirpath).rglob('*')):
        if p.is_file() and '.git' not in p.parts:
            files.append(p)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default=str(ROOT / 'web'))
    ap.add_argument('--repo', default='suno-arranger')
    ap.add_argument('--tag', default='v1.10')
    ap.add_argument('--title', default='Suno Arranger 1.10 — Android APK + веб-версия')
    ap.add_argument('--notes', default=str(ROOT / 'docs' / 'RELEASE_NOTES_v1.10.md'))
    ap.add_argument('--asset', default=str(ROOT / 'SunoArranger-1.10.apk'))
    ap.add_argument('--description', default='Suno Arranger — конструктор промптов для Suno: Android APK + веб-версия (PWA)')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    files = collect(a.dir)
    total = sum(p.stat().st_size for p in files)
    print(f'Файлов: {len(files)}, суммарно {total} Б, папка {a.dir}')

    if a.dry_run:
        for p in files:
            print('  ', p.relative_to(a.dir), p.stat().st_size)
        print('\nПлан: создать репозиторий %s → залить %d файлов → включить Pages → Release %s + %s'
              % (a.repo, len(files), a.tag, pathlib.Path(a.asset).name))
        return

    tok = token()
    if not tok:
        print('НЕТ ТОКЕНА: положи его в .secrets/github_token.txt или в переменную GITHUB_TOKEN.\n'
              'Нужны права: repo (или Contents/Pages/Administration: write у fine-grained PAT).')
        sys.exit(1)

    st, me = call('GET', API + '/user', tok)
    if st != 200:
        print('Не удалось получить пользователя:', st, me); sys.exit(1)
    owner = me['login']
    print('Пользователь:', owner)

    st, repo = call('GET', f'{API}/repos/{owner}/{a.repo}', tok)
    if st == 404:
        st, repo = call('POST', API + '/user/repos', tok, data={
            'name': a.repo, 'private': False, 'description': a.description,
            'has_issues': False, 'has_wiki': False, 'auto_init': False,
        })
        if st not in (201, 200):
            print('Не удалось создать репозиторий:', st, repo); sys.exit(1)
        print('Репозиторий создан:', repo['html_url'])
    elif st == 200:
        print('Репозиторий уже есть:', repo['html_url'])
    else:
        print('Ошибка доступа к репозиторию:', st, repo); sys.exit(1)

    full = f'{owner}/{a.repo}'

    # --- текущее состояние ветки main ---
    st, ref = call('GET', f'{API}/repos/{full}/git/ref/heads/main', tok)
    parent_sha, base_tree = None, None
    if st == 200:
        parent_sha = ref['object']['sha']
        st2, commit = call('GET', f'{API}/repos/{full}/git/commits/{parent_sha}', tok)
        if st2 == 200:
            base_tree = commit['tree']['sha']
        print('Ветка main существует, обновляем поверх', parent_sha[:8])
    else:
        print('Ветка main ещё не создана — делаем первый коммит')

    # --- блобы ---
    tree = []
    for p in files:
        content = p.read_bytes()
        st, blob = call('POST', f'{API}/repos/{full}/git/blobs', tok,
                        data={'content': base64.b64encode(content).decode(), 'encoding': 'base64'})
        if st not in (201, 200):
            print('Ошибка загрузки', p, st, blob); sys.exit(1)
        tree.append({'path': str(p.relative_to(a.dir)).replace(os.sep, '/'),
                     'mode': '100644', 'type': 'blob', 'sha': blob['sha']})
    print('Блобы загружены:', len(tree))

    body = {'tree': tree}
    if base_tree:
        body['base_tree'] = base_tree
    st, newtree = call('POST', f'{API}/repos/{full}/git/trees', tok, data=body)
    if st not in (201, 200):
        print('Ошибка создания дерева:', st, newtree); sys.exit(1)

    st, commit = call('POST', f'{API}/repos/{full}/git/commits', tok, data={
        'message': f'Suno Arranger 1.10 — сайт, APK, PWA ({a.tag})',
        'tree': newtree['sha'],
        'parents': [parent_sha] if parent_sha else [],
    })
    if st not in (201, 200):
        print('Ошибка создания коммита:', st, commit); sys.exit(1)

    if parent_sha:
        st, _ = call('PATCH', f'{API}/repos/{full}/git/refs/heads/main', tok, data={'sha': commit['sha'], 'force': True})
    else:
        st, _ = call('POST', f'{API}/repos/{full}/git/refs', tok, data={'ref': 'refs/heads/main', 'sha': commit['sha']})
    if st not in (201, 200):
        print('Ошибка обновления ссылки:', st); sys.exit(1)
    print('Коммит:', commit['sha'][:10])

    call('PATCH', f'{API}/repos/{full}', tok, data={'default_branch': 'main'})

    # --- GitHub Pages ---
    st, pg = call('GET', f'{API}/repos/{full}/pages', tok)
    if st == 200:
        print('Pages уже включён:', pg.get('html_url'))
    else:
        st, pg = call('POST', f'{API}/repos/{full}/pages', tok, data={'source': {'branch': 'main', 'path': '/'}})
        if st in (201, 200):
            print('GitHub Pages включён:', pg.get('html_url'))
        else:
            print('Pages: не удалось включить (%s): %s' % (st, pg.get('message')))

    # --- Release + APK ---
    notes = pathlib.Path(a.notes).read_text(encoding='utf8') if pathlib.Path(a.notes).exists() else ''
    st, rel = call('GET', f'{API}/repos/{full}/releases/tags/{a.tag}', tok)
    if st == 200:
        print('Релиз уже существует:', rel['html_url'])
    else:
        st, rel = call('POST', f'{API}/repos/{full}/releases', tok, data={
            'tag_name': a.tag, 'target_commitish': 'main', 'name': a.title,
            'body': notes, 'draft': False, 'prerelease': False,
        })
        if st not in (201, 200):
            print('Ошибка создания релиза:', st, rel); sys.exit(1)
        print('Релиз создан:', rel['html_url'])

    asset = pathlib.Path(a.asset)
    if asset.exists():
        st, assets = call('GET', f'{API}/repos/{full}/releases/{rel["id"]}/assets', tok)
        names = [x['name'] for x in assets] if isinstance(assets, list) else []
        if asset.name in names:
            print('APK уже прикреплён к релизу')
        else:
            q = urllib.parse.quote(asset.name)
            st, up = call('POST', f'{UPLOADS}/repos/{full}/releases/{rel["id"]}/assets?name={q}', tok,
                          raw=asset.read_bytes(), ctype='application/vnd.android.package-archive')
            if st in (201, 200):
                print('APK прикреплён:', up.get('browser_download_url'))
            else:
                print('Не удалось прикрепить APK:', st, up)
    else:
        print('APK не найден:', asset)

    print()
    print('Сайт:      https://%s.github.io/%s/' % (owner, a.repo))
    print('Политика:  https://%s.github.io/%s/privacy.html' % (owner, a.repo))
    print('Репозиторий: https://github.com/%s' % full)
    print('Релиз:     https://github.com/%s/releases/tag/%s' % (full, a.tag))


if __name__ == '__main__':
    main()
