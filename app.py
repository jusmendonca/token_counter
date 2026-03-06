#!/usr/bin/env python3

import json
import os
import io

from flask import Flask, request, jsonify, render_template
from pypdf import PdfReader
import tiktoken

app = Flask(__name__)

ALLOWED_EXTENSIONS = {'txt', 'md', 'json', 'pdf'}
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

AVAILABLE_MODELS = [
    "gpt-3.5-turbo",
    "gpt-4",
    "gpt-4o",
    "gpt-4o-mini",
    "gpt-4-turbo",
    "text-davinci-003",
]


def get_file_type(filename):
    _, ext = os.path.splitext(filename)
    ext = ext.lower()
    if ext == '.json':
        return 'json'
    elif ext == '.md':
        return 'markdown'
    elif ext == '.pdf':
        return 'pdf'
    elif ext == '.txt':
        return 'text'
    else:
        return 'unknown'


def extract_text(file_bytes, file_type):
    if file_type == 'json':
        text = file_bytes.decode('utf-8')
        data = json.loads(text)
        return json.dumps(data, indent=2, ensure_ascii=False)
    elif file_type in ('markdown', 'text', 'unknown'):
        return file_bytes.decode('utf-8')
    elif file_type == 'pdf':
        reader = PdfReader(io.BytesIO(file_bytes))
        content = ""
        for page in reader.pages:
            content += page.extract_text() or ""
        return content
    return ""


def count_tokens(text, model_name="gpt-3.5-turbo"):
    try:
        encoding = tiktoken.encoding_for_model(model_name)
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))


@app.route('/')
def index():
    return render_template('index.html', models=AVAILABLE_MODELS)


@app.route('/count', methods=['POST'])
def count():
    model = request.form.get('model', 'gpt-3.5-turbo')

    # Text input mode
    if 'text' in request.form and request.form['text'].strip():
        text = request.form['text']
        tokens = count_tokens(text, model)
        return jsonify({
            'tokens': tokens,
            'characters': len(text),
            'file_type': 'text',
            'model': model,
        })

    # File upload mode
    if 'file' not in request.files or request.files['file'].filename == '':
        return jsonify({'error': 'Nenhum arquivo ou texto enviado.'}), 400

    file = request.files['file']
    filename = file.filename
    file_type = get_file_type(filename)

    try:
        file_bytes = file.read()
        text = extract_text(file_bytes, file_type)
    except Exception as e:
        return jsonify({'error': f'Erro ao processar arquivo: {str(e)}'}), 422

    if not text:
        return jsonify({
            'tokens': 0,
            'characters': 0,
            'file_type': file_type,
            'model': model,
            'warning': 'Nenhum conteúdo extraído do arquivo.',
        })

    tokens = count_tokens(text, model)
    return jsonify({
        'tokens': tokens,
        'characters': len(text),
        'file_type': file_type,
        'filename': filename,
        'model': model,
    })


if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)
