from flask import Flask
from io import StringIO
from contextlib import redirect_stdout
from main import PyTerm

app = Flask(__name__)

@app.route("/")
def home():
    buf = StringIO()
    term = PyTerm()
    with redirect_stdout(buf):
        term.run_demo()
    return f"<h2>PyTerm — Demo</h2><pre>{buf.getvalue()}</pre>"

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port)
