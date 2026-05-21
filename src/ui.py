"""Self-hosted browser UI for the local assistant."""

UI_HTML = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Local AI Assistant</title>
  <style>
    :root {
      --bg: #f6f1e8;
      --ink: #17140f;
      --muted: #686057;
      --line: #d7cdbc;
      --panel: #fffaf1;
      --panel-strong: #efe2cd;
      --accent: #0f766e;
      --accent-dark: #0b4f49;
      --danger: #b42318;
      --shadow: 0 18px 50px rgba(49, 39, 25, 0.14);
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      color: var(--ink);
      background:
        linear-gradient(90deg, rgba(15,118,110,0.08) 1px, transparent 1px),
        linear-gradient(rgba(15,118,110,0.06) 1px, transparent 1px),
        var(--bg);
      background-size: 44px 44px;
      font-family: Georgia, "Times New Roman", serif;
    }

    main {
      width: min(1180px, calc(100vw - 40px));
      min-height: 100vh;
      margin: 0 auto;
      padding: 34px 0;
      display: grid;
      grid-template-columns: minmax(320px, 430px) minmax(420px, 1fr);
      gap: 22px;
      align-items: stretch;
    }

    .workbench,
    .answer {
      border: 1px solid var(--line);
      background: rgba(255, 250, 241, 0.94);
      box-shadow: var(--shadow);
    }

    .workbench {
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 18px;
    }

    .brand {
      border-bottom: 1px solid var(--line);
      padding-bottom: 18px;
    }

    .eyebrow {
      color: var(--accent-dark);
      font: 700 12px/1.2 ui-monospace, SFMono-Regular, Consolas, monospace;
      letter-spacing: 0;
      text-transform: uppercase;
    }

    h1 {
      margin: 8px 0 0;
      font-size: clamp(34px, 5vw, 58px);
      line-height: 0.96;
      letter-spacing: 0;
      max-width: 9ch;
    }

    label {
      display: block;
      color: var(--muted);
      font: 700 12px/1.2 ui-monospace, SFMono-Regular, Consolas, monospace;
      letter-spacing: 0;
      text-transform: uppercase;
      margin-bottom: 8px;
    }

    textarea,
    input,
    select {
      width: 100%;
      border: 1px solid var(--line);
      background: #fffdf8;
      color: var(--ink);
      font: 16px/1.45 ui-monospace, SFMono-Regular, Consolas, monospace;
      padding: 12px 13px;
      outline: none;
    }

    textarea {
      min-height: 168px;
      resize: vertical;
    }

    textarea:focus,
    input:focus,
    select:focus {
      border-color: var(--accent);
      box-shadow: 0 0 0 3px rgba(15, 118, 110, 0.14);
    }

    .grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
    }

    .examples {
      display: grid;
      grid-template-columns: 1fr;
      gap: 8px;
    }

    .example {
      min-height: 42px;
      border: 1px solid var(--line);
      background: transparent;
      color: var(--ink);
      cursor: pointer;
      padding: 10px 12px;
      text-align: left;
      font: 14px/1.25 ui-monospace, SFMono-Regular, Consolas, monospace;
    }

    .example:hover {
      border-color: var(--accent);
      background: rgba(15, 118, 110, 0.08);
    }

    .actions {
      display: flex;
      gap: 10px;
      margin-top: auto;
    }

    button {
      border: 1px solid var(--ink);
      min-height: 48px;
      cursor: pointer;
      font: 800 14px/1 ui-monospace, SFMono-Regular, Consolas, monospace;
      letter-spacing: 0;
    }

    .primary {
      flex: 1;
      background: var(--accent);
      color: #fffdf8;
      border-color: var(--accent-dark);
    }

    .secondary {
      width: 54px;
      background: var(--panel-strong);
      color: var(--ink);
    }

    button:disabled {
      cursor: wait;
      opacity: 0.72;
    }

    .answer {
      display: grid;
      grid-template-rows: auto 1fr auto;
      min-height: calc(100vh - 68px);
    }

    .status {
      min-height: 64px;
      border-bottom: 1px solid var(--line);
      padding: 18px 22px;
      display: flex;
      justify-content: space-between;
      gap: 18px;
      align-items: center;
      font: 700 13px/1.2 ui-monospace, SFMono-Regular, Consolas, monospace;
      color: var(--muted);
    }

    .status strong { color: var(--ink); }

    .response {
      padding: 28px;
      overflow: auto;
      white-space: pre-wrap;
      font-size: clamp(23px, 2.7vw, 40px);
      line-height: 1.18;
      letter-spacing: 0;
    }

    .placeholder {
      color: #8a8176;
    }

    .error {
      color: var(--danger);
      font-size: clamp(20px, 2vw, 30px);
    }

    .metrics {
      border-top: 1px solid var(--line);
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      background: var(--panel-strong);
    }

    .metric {
      min-height: 74px;
      padding: 14px 16px;
      border-right: 1px solid var(--line);
    }

    .metric:last-child { border-right: 0; }

    .metric span {
      display: block;
      color: var(--muted);
      font: 700 11px/1.2 ui-monospace, SFMono-Regular, Consolas, monospace;
      text-transform: uppercase;
    }

    .metric strong {
      display: block;
      margin-top: 7px;
      font: 800 20px/1 ui-monospace, SFMono-Regular, Consolas, monospace;
    }

    @media (max-width: 880px) {
      main {
        width: min(100vw - 24px, 680px);
        grid-template-columns: 1fr;
        padding: 12px 0;
      }

      h1 { max-width: none; }
      .answer { min-height: 520px; }
      .metrics { grid-template-columns: repeat(2, 1fr); }
      .metric:nth-child(2) { border-right: 0; }
      .metric:nth-child(-n+2) { border-bottom: 1px solid var(--line); }
    }
  </style>
</head>
<body>
  <main>
    <section class="workbench" aria-label="Query controls">
      <div class="brand">
        <div class="eyebrow">Self-hosted Ollama</div>
        <h1>Local AI Assistant</h1>
      </div>

      <div>
        <label for="prompt">Prompt</label>
        <textarea id="prompt">What is the capital of France?</textarea>
      </div>

      <div class="grid">
        <div>
          <label for="model">Model</label>
          <select id="model">
            <option value="llama3.2:3b">llama3.2:3b</option>
            <option value="phi3:mini">phi3:mini</option>
            <option value="mistral:7b">mistral:7b</option>
          </select>
        </div>
        <div>
          <label for="temperature">Temperature</label>
          <input id="temperature" type="number" min="0" max="2" step="0.1" value="0">
        </div>
      </div>

      <div class="grid">
        <div>
          <label for="maxTokens">Max tokens</label>
          <input id="maxTokens" type="number" min="10" max="2000" step="10" value="80">
        </div>
        <div>
          <label for="format">Format</label>
          <select id="format">
            <option value="text">Text</option>
            <option value="json">JSON</option>
          </select>
        </div>
      </div>

      <div class="examples" aria-label="Example prompts">
        <button class="example" type="button">Explain recursion with a simple example.</button>
        <button class="example" type="button">Write a Python function to reverse a string.</button>
        <button class="example" type="button">List 5 fruits in JSON.</button>
      </div>

      <div class="actions">
        <button id="ask" class="primary" type="button">ASK</button>
        <button id="clear" class="secondary" type="button" title="Clear response">X</button>
      </div>
    </section>

    <section class="answer" aria-live="polite">
      <div class="status">
        <div><strong id="state">Ready</strong></div>
        <div id="activeModel">llama3.2:3b</div>
      </div>
      <div id="response" class="response placeholder">The answer will appear here.</div>
      <div class="metrics">
        <div class="metric"><span>Tokens</span><strong id="tokens">-</strong></div>
        <div class="metric"><span>Speed</span><strong id="speed">-</strong></div>
        <div class="metric"><span>Latency</span><strong id="latency">-</strong></div>
        <div class="metric"><span>Valid</span><strong id="valid">-</strong></div>
      </div>
    </section>
  </main>

  <script>
    const promptEl = document.getElementById("prompt");
    const modelEl = document.getElementById("model");
    const tempEl = document.getElementById("temperature");
    const maxTokensEl = document.getElementById("maxTokens");
    const formatEl = document.getElementById("format");
    const askEl = document.getElementById("ask");
    const clearEl = document.getElementById("clear");
    const stateEl = document.getElementById("state");
    const activeModelEl = document.getElementById("activeModel");
    const responseEl = document.getElementById("response");
    const tokensEl = document.getElementById("tokens");
    const speedEl = document.getElementById("speed");
    const latencyEl = document.getElementById("latency");
    const validEl = document.getElementById("valid");

    function setResponse(text, className = "") {
      responseEl.textContent = text;
      responseEl.className = `response ${className}`.trim();
    }

    function resetMetrics() {
      tokensEl.textContent = "-";
      speedEl.textContent = "-";
      latencyEl.textContent = "-";
      validEl.textContent = "-";
    }

    function jsonSchemaForPrompt() {
      if (formatEl.value !== "json") return undefined;
      return {
        type: "object",
        additionalProperties: true
      };
    }

    async function loadModels() {
      try {
        const response = await fetch("/models");
        if (!response.ok) return;
        const models = await response.json();
        if (!Array.isArray(models) || models.length === 0) return;
        const preferredModel = "llama3.2:3b";
        modelEl.innerHTML = "";
        for (const model of models) {
          const option = document.createElement("option");
          option.value = model.name;
          option.textContent = model.name;
          modelEl.appendChild(option);
        }
        if ([...modelEl.options].some((option) => option.value === preferredModel)) {
          modelEl.value = preferredModel;
        }
        activeModelEl.textContent = modelEl.value;
      } catch (_) {
        // The default model list remains usable if Ollama is not reachable yet.
      }
    }

    async function runQuery() {
      const prompt = promptEl.value.trim();
      if (!prompt) {
        setResponse("Enter a prompt first.", "error");
        return;
      }

      askEl.disabled = true;
      stateEl.textContent = "Running";
      activeModelEl.textContent = modelEl.value;
      setResponse("Thinking...", "placeholder");
      resetMetrics();

      const body = {
        prompt,
        model: modelEl.value,
        temperature: Number(tempEl.value),
        max_tokens: Number(maxTokensEl.value)
      };
      const schema = jsonSchemaForPrompt();
      if (schema) body.json_schema = schema;

      try {
        const response = await fetch("/query", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body)
        });
        const data = await response.json();
        if (!response.ok) {
          throw new Error(data.detail || "Query failed");
        }

        const output = typeof data.response === "string"
          ? data.response
          : JSON.stringify(data.response, null, 2);
        setResponse(output);
        stateEl.textContent = "Complete";
        activeModelEl.textContent = data.model;
        tokensEl.textContent = data.tokens_generated;
        speedEl.textContent = `${data.tokens_per_second.toFixed(1)} tok/s`;
        latencyEl.textContent = `${Math.round(data.total_latency_ms)} ms`;
        validEl.textContent = data.validated ? "yes" : "no";
      } catch (error) {
        stateEl.textContent = "Error";
        setResponse(error.message, "error");
      } finally {
        askEl.disabled = false;
      }
    }

    askEl.addEventListener("click", runQuery);
    clearEl.addEventListener("click", () => {
      stateEl.textContent = "Ready";
      setResponse("The answer will appear here.", "placeholder");
      resetMetrics();
    });

    document.querySelectorAll(".example").forEach((button) => {
      button.addEventListener("click", () => {
        promptEl.value = button.textContent;
        if (button.textContent.includes("JSON")) {
          formatEl.value = "json";
        }
      });
    });

    promptEl.addEventListener("keydown", (event) => {
      if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
        runQuery();
      }
    });

    loadModels();
  </script>
</body>
</html>
"""
