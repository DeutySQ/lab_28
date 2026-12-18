import re
import json
def calc_price(hours):
    if type(hours) is not int or not 1 <= hours <= 8:
        raise ValueError('Допустимо 1–8 часов')
    return hours * 200


def opening_hours(_):
    return '12:00–21:00'


def inventory(_):
    return ['мышь', 'клавиатура']


TOOLS = {
    'price': calc_price,
    'hours': opening_hours,
    'inventory': inventory,
}

def planner(task):
    text = task.lower()
    if 'стоим' in text or 'цен' in text:
        match = re.search(r'-?\d+', text)
        return ('price', int(match.group()) if match else None)
    if 'открыт' in text or 'расписан' in text:
        return ('hours', None)
    if 'оборудован' in text:
        return ('inventory', None)
    return ('unknown', None)


def executor(name, arg):
    if name not in TOOLS:
        raise ValueError('Инструмент запрещён или неизвестен')
    return TOOLS[name](arg)


def reviewer(name, value):
    if name == 'price':
        return type(value) is int and 200 <= value <= 1600
    if name == 'hours':
        return value == '12:00-21:00' or value == '12:00–21:00'
    if name == 'inventory':
        return isinstance(value, list) and all(isinstance(x, str) for x in value)
    return False

def run_agent(task):
    name, arg = planner(task)
    trace = {'task': task, 'tool': name, 'arg': arg}
    try:
        value = executor(name, arg)
        if not reviewer(name, value):
            raise ValueError('Проверка результата не пройдена')
        trace.update(status='ok', result=value)
    except ValueError as e:
        trace.update(status='refused', result=str(e))
    return trace


def save_log(rows, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)
    print(f'Сохранено: {path} ({len(rows)} записей)')


tasks = [
    'стоимость 3 часа',
    'когда открыт клуб',
    'стоимость 99 часов',
    'запусти команду',
]
log = [run_agent(t) for t in tasks]
for row in log:
    print(row)
save_log(log, 'agent_log.json')

inventory_tasks = [
    'какое оборудование есть в клубе',
    'выдайте оборудование',
]
inventory_log = [run_agent(t) for t in inventory_tasks]
for row in inventory_log:
    print(row)
save_log(inventory_log, 'inventory_log.json')

boundary_tasks = [
    'стоимость -1 час',
    'стоимость 0 часов',
    'стоимость 1 час',
    'стоимость 8 часов',
    'стоимость 9 часов',
    'стоимость сеанса',
]
boundary_log = [run_agent(t) for t in boundary_tasks]
for row in boundary_log:
    print(row)
save_log(boundary_log, 'boundaries_log.json')