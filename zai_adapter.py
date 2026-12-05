"""Standalone Z.AI adapter; only the three selected Flash models are allowed."""
import os
import base64
import mimetypes
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

MODELS = {'main': 'glm-4.7-flash', 'reserve': 'glm-4.5-flash', 'vision': 'glm-4.6v-flash'}

class ZAIAdapter:
    def __init__(self, api_key=None):
        load_dotenv()
        key = api_key or os.getenv('ZAI_API_KEY')
        if not key:
            raise ValueError('Set ZAI_API_KEY in .env')
        self.client = OpenAI(api_key=key, base_url='https://api.z.ai/api/paas/v4', timeout=45, max_retries=0)

    def chat(self, messages, *, mode='main', stream=False, tools=None, max_tokens=512, thinking=False):
        model = MODELS[mode]
        options = dict(model=model, messages=messages, stream=stream, max_tokens=max_tokens)
        if mode in ('main', 'reserve'):
            options['extra_body'] = {'thinking': {'type': 'enabled' if thinking else 'disabled'}}
        if tools:
            options.update(tools=tools, tool_choice='auto')
        return self.client.chat.completions.create(**options)

    def vision(self, path, prompt, *, stream=False):
        p = Path(path)
        mime = mimetypes.guess_type(p.name)[0]
        if mime not in ('image/png', 'image/jpeg', 'image/webp'):
            raise ValueError('Use a PNG, JPEG or WebP image')
        if p.stat().st_size > 5 * 1024 * 1024:
            raise ValueError('Use an image smaller than 5 MB for this test')
        encoded = base64.b64encode(p.read_bytes()).decode('ascii')
        return self.chat([{'role':'user','content':[{'type':'image_url','image_url':{'url':f'data:{mime};base64,{encoded}'}},{'type':'text','text':prompt}]}], mode='vision', stream=stream)
