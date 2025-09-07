from flask import Flask, render_template, request
import pyflakes.api, pyflakes.reporter
import pycodestyle, io

app = Flask(__name__)

def analyze_code(code):
    results = []

    # --- 1. Syntax errors + unused variables/imports (Pyflakes) ---
    output = io.StringIO()
    reporter = pyflakes.reporter.Reporter(output, output)
    pyflakes.api.check(code, "<input>", reporter=reporter)
    flakes_output = output.getvalue().strip()

    if flakes_output:
        results.append("🔎 Pyflakes Report:")
        results.extend(flakes_output.split("\n"))

    # --- 2. Style errors (PEP8 - pycodestyle) ---
    style_checker = pycodestyle.Checker(lines=code.split("\n"))
    style_checker.check_all()
    for err in style_checker.report._deferred_print:
        line_num, col, code_id, text, doc = err
        results.append(f"⚠️ PEP8 Line {line_num}: {text}")

    # --- If no issues found ---
    if not results:
        results.append("✅ No issues found! Code looks good.")

    return results

@app.route("/", methods=["GET", "POST"])
def index():
    feedback, code = [], ""
    if request.method == "POST":
        code = request.form["code"]
        feedback = analyze_code(code)
    return render_template("index.html", feedback=feedback, code=code)

if __name__ == "__main__":
    app.run(debug=True)
