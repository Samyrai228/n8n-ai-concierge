"""Залить workflow JSON в n8n: python3 infra/n8n_push.py workflows/07-booking-tools.json [--activate]
Ищет workflow по имени: есть — обновляет, нет — создаёт. Адрес и ключ API: переменные N8N_API_URL и N8N_API_KEY."""
import json, os, sys, urllib.request, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
env = os.environ  # N8N_API_URL и N8N_API_KEY из окружения
BASE, KEY = env['N8N_API_URL'] + '/api/v1', env['N8N_API_KEY']


def api(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method, headers={'X-N8N-API-KEY': KEY, 'Content-Type': 'application/json'},
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        sys.exit(f'{method} {path} -> {e.code}: {e.read().decode()[:800]}')


if __name__ == '__main__':
    wf = json.load(open(sys.argv[1]))
    body = {k: wf[k] for k in ('name', 'nodes', 'connections', 'settings')}
    existing = [w for w in api('GET', '/workflows?limit=250')['data'] if w['name'] == wf['name']]
    if existing:
        wid = existing[0]['id']
        api('PUT', f'/workflows/{wid}', body)
        print('updated', wid, wf['name'])
    else:
        wid = api('POST', '/workflows', body)['id']
        print('created', wid, wf['name'])
    if '--activate' in sys.argv:
        api('POST', f'/workflows/{wid}/activate')
        print('active')
