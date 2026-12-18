from flask import Flask, render_template, request
from grounded import check, omissions

app = Flask(__name__)
MAX_CHARS = 30000

@app.route('/', methods=['GET', 'POST'])
def home():
    reference = ''
    answer = ''
    results = None
    missing = []
    error = None
    if request.method == 'POST':
        reference = request.form.get('reference', '').strip()
        answer = request.form.get('answer', '').strip()
        if not reference or not answer:
            error = 'Add both a reference document and an answer to check.'
        elif len(reference) > MAX_CHARS or len(answer) > MAX_CHARS:
            error = f'Each text box must be {MAX_CHARS:,} characters or fewer.'
        else:
            results = check(reference, answer)
            missing = omissions(reference, answer)
    return render_template('index.html', reference=reference, answer=answer,
                           results=results, missing=missing, error=error)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
