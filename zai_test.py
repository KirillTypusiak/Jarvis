"""Small, sequential smoke test. No real tools or load testing."""
import argparse
import json
import time
from openai import APIStatusError
from zai_adapter import ZAIAdapter, MODELS

parser = argparse.ArgumentParser()
parser.add_argument('--image', help='Optional non-private image to upload to Z.AI')
args = parser.parse_args()
a = ZAIAdapter()

def run(name, fn):
    print(f'\n--- {name} ---', flush=True)
    start = time.perf_counter()
    try:
        fn()
    except APIStatusError as e:
        print('HTTP:', e.status_code, 'body:', e.body)
    except Exception as e:
        print(type(e).__name__, str(e))
    finally:
        print(f'Total: {time.perf_counter()-start:.2f} s')

def stream_test(mode):
    start = time.perf_counter()
    first = None
    chars = 0
    with a.chat([{'role':'user','content':'Ответь по-русски: объясни в 5 коротких предложениях, как работает DNS.'}], mode=mode, stream=True) as response:
        for chunk in response:
            if not chunk.choices:
                continue
            text = chunk.choices[0].delta.content
            if text:
                if first is None:
                    first = time.perf_counter()
                    print(f'First visible text: {first-start:.2f} s')
                chars += len(text)
                print(text, end='', flush=True)
    print()
    if first is not None:
        print(f'Visible characters/sec: {chars/max(time.perf_counter()-first, 0.001):.1f}')
    else:
        print('No visible text received')

def context_test():
    messages = [{'role':'user','content':'Запомни код: BLUE-731. Ответь ОК.'},{'role':'assistant','content':'ОК.'},{'role':'user','content':'Какой код я назвал? Напиши только код.'}]
    r = a.chat(messages, mode="reserve")
    text = r.choices[0].message.content or ''
    print(text, '\nContext:', 'PASS' if 'BLUE-731' in text else 'FAIL', '\nUsage:', r.usage)

def tool_test():
    tools = [{'type':'function','function':{'name':'get_mock_battery','description':'Read simulated laptop battery percentage','parameters':{'type':'object','properties':{},'required':[]}}}]
    messages = [{'role':'user','content':'Вызови get_mock_battery и сообщи заряд батареи.'}]
    r = a.chat(messages, tools=tools, mode="reserve")
    m = r.choices[0].message
    print('Usage:', r.usage)
    calls = m.tool_calls or []
    if len(calls) != 1 or calls[0].function.name != 'get_mock_battery' or json.loads(calls[0].function.arguments) != {}:
        print('Tool test FAIL:', calls, m.content)
        return
    c = calls[0]
    print('Tool selection PASS:', c.function.name)
    messages.append({'role':'assistant','content':m.content or '', 'tool_calls':[{'id':c.id,'type':'function','function':{'name':c.function.name,'arguments':c.function.arguments}}]})
    messages.append({'role':'tool','tool_call_id':c.id,'content':'{"battery_percent":73}'})
    final = a.chat(messages, tools=tools, mode="reserve")
    text = final.choices[0].message.content or ''
    print(text, '\nTool result:', 'PASS' if '73' in text else 'FAIL', '\nUsage:', final.usage)

if __name__ == '__main__':
    for mode in ('main','reserve'):
        run(MODELS[mode]+' streaming', lambda mode=mode: stream_test(mode))
    run('Context recall', context_test)
    run('Mock tool roundtrip', tool_test)
    if args.image:
        run('Vision', lambda: print(a.vision(args.image, 'Опиши изображение и прочитай видимый текст.').choices[0].message.content))
    else:
        print('\nVision skipped. Use --image test.png to test it.')
