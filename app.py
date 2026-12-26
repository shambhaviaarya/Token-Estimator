"""Local website for estimating OpenAI token costs before an API call."""

from __future__ import annotations

from flask import Flask, jsonify, render_template, request

from estimator import compare_models, estimate_cost, priced_models

app = Flask(__name__)


@app.get("/")
def home() -> str:
    """Render the estimator page."""
    return render_template("index.html", models=priced_models())


@app.post("/api/estimate")
def api_estimate():
    """Return token counts and estimated costs. Does not call OpenAI."""
    payload = request.get_json(silent=True) or {}
    text = payload.get("text", "")
    model = payload.get("model", "all")
    expected_output_tokens = payload.get("expected_output_tokens", 0)

    try:
        expected_output_tokens = int(expected_output_tokens)
    except (TypeError, ValueError):
        return jsonify({"error": "expected_output_tokens must be a whole number."}), 400

    try:
        if model == "all":
            results = compare_models(text, expected_output_tokens)
        else:
            results = [estimate_cost(text, model, expected_output_tokens)]
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify(
        {
            "character_count": len(text),
            "note": "Output cost is an estimate based on expected_output_tokens, not a real API reply.",
            "results": results,
        }
    )


if __name__ == "__main__":
    # 127.0.0.1 only: this is a local learning tool, not a public server.
    app.run(host="127.0.0.1", port=5000, debug=True)
