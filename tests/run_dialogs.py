"""Прогон тестовых диалогов через бота: python3 tests/run_dialogs.py [id ...]
Шлёт реплики на тестовый webhook WF-02, пишет отчёт tests/reports/<время>.md, потом чистит тестовые данные."""
import json, sys, time, pathlib, urllib.request, concurrent.futures as cf
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'infra'))
from n8n_push import api  # noqa: E402

HERE = pathlib.Path(__file__).parent
URL = 'http://localhost:5678/webhook/dd-test-chat'
TABLES = {'bookings': 'uxURXXhArhS4dqkC', 'conversations': 'FSWSQCT6y76mLjS1', 'messages': 'nbtqEemS42aqFlOX'}
run = time.strftime('%m%d-%H%M')
scenarios = json.load(open(HERE / 'scenarios.json'))
if sys.argv[1:]:
    scenarios = [s for s in scenarios if s['id'] in sys.argv[1:]]


def say(user, text):
    req = urllib.request.Request(URL, data=json.dumps({'userId': user, 'userName': 'Тест', 'text': text}).encode(), headers={'Content-Type': 'application/json'})
    try:
        return json.load(urllib.request.urlopen(req, timeout=180)).get('reply', '')
    except Exception as e:  # ошибка тоже результат теста
        return f'!!! ERROR: {e}'


def play(s):
    user = f"{run}-{s['id']}"
    return s, [(t, say(user, t)) for t in s['turns']]


with cf.ThreadPoolExecutor(4) as pool:  # ponytail: 4 параллельно — дальше упрёмся в лимиты API
    results = list(pool.map(play, scenarios))

out = [f'# Прогон {run}: {len(results)} диалогов\n']
for s, turns in results:
    out.append(f"## {s['name']} (`{s['id']}`)\n")
    for q, a in turns:
        out.append(f"**Клиент:** {q}\n\n**Бот:** {a or '_(молчит)_'}\n".replace('\n', '\n\n', a.count('\n') and 0))
    out.append('---\n')
report = HERE / 'reports' / f'{run}.md'
report.parent.mkdir(exist_ok=True)
report.write_text('\n'.join(out))
print('report:', report)

# чистим тестовые данные этого прогона
flt = {'type': 'and', 'filters': [{'columnName': 'conversationId', 'condition': 'like', 'value': f'test:{run}-%'}]}
for name, tid in TABLES.items():
    api('DELETE', f'/data-tables/{tid}/rows/delete?filter=' + urllib.parse.quote(json.dumps(flt)))
print('cleaned test rows')
