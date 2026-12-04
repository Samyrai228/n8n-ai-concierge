"""Перезалить базу знаний бота в Data Tables: python3 infra/seed_kb.py
Источник истины — kb/detailing-demo.json и prompts/detailing-concierge.md.
Таблицы dd_services и dd_config очищаются и заполняются заново (брони и диалоги не трогаются)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from n8n_push import api, ROOT  # noqa: E402

SERVICES, CONFIG = 'Iy289hhNXsvwNcF2', '4S49oa4N7LxGPBUb'
kb = json.load(open(ROOT / 'kb/detailing-demo.json'))
prompt = (ROOT / 'prompts/detailing-concierge.md').read_text()

services = [{'serviceId': s['id'], 'skill': s['skill'], 'hours': s['hours'], 'per': s.get('per', 'car'),
             **{'price' + c: s['price'][c] for c in ('S', 'M', 'L', 'XL')},
             'nameRu': s['name']['ru'], 'nameEn': s['name']['en'], 'nameKa': s['name']['ka'],
             'description': s['desc'], 'active': True} for s in kb['services']]
config = [{'key': k, 'value_object': json.dumps(kb[k], ensure_ascii=False)} for k in ('business', 'car_classes', 'masters', 'extras', 'policies')]
config.append({'key': 'system_prompt', 'value_object': json.dumps(prompt, ensure_ascii=False)})

for table, rows in ((SERVICES, services), (CONFIG, config)):
    api('DELETE', f'/data-tables/{table}/rows/clear')
    print(table, api('POST', f'/data-tables/{table}/rows', {'data': rows}))
