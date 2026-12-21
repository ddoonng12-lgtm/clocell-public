// 클로드 창 화면과 대화 흐름.
(function (window) {
  "use strict";

  var $ = function (id) { return document.getElementById(id); };
  var Sheet = window.ClocellSheet, Claude = window.ClocellClaude;
  var KEY = "clocell.apiKey", MODEL = "clocell.model", CONFIRM = "clocell.confirmCells", USAGE = "clocell.usage";
  var MAX_STEPS = 25;

  var history = [];      // API에 보내는 대화
  var busy = false;
  var abort = null;      // 정지용
  var stopped = false;

  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function apiKey() { return store(KEY) || ""; }
  function model() { return store(MODEL) || "claude-sonnet-5-5"; }
  function confirmLimit() { return parseInt(store(CONFIRM), 10) || 50; }
  function addUsage(u) {
    if (!u) return;
    var n = (parseInt(store(USAGE), 10) || 0) + (u.input_tokens || 0) + (u.output_tokens || 0);
    store(USAGE, String(n)); $("usage").textContent = n.toLocaleString();
  }

  function add(kind, text) {
    var d = document.createElement("div");
    d.className = "msg " + kind;
    d.textContent = text;
    $("log").appendChild(d);
    $("log").scrollTop = $("log").scrollHeight;
    return d;
  }

  function setBusy(on, text) {
    busy = on;
    $("status").classList.toggle("hidden", !on);
    if (text) $("statusText").textContent = text;
    $("btnSend").disabled = on;
  }

  // 큰 수정은 사용자에게 먼저 물어본다.
  function ask(text) {
    return new Promise(function (resolve) {
      var box = document.createElement("div");
      box.className = "confirm";
      box.textContent = text;
      var row = document.createElement("div"); row.className = "row";
      var yes = document.createElement("button"); yes.className = "primary"; yes.textContent = "진행";
      var no = document.createElement("button"); no.textContent = "취소";
      row.appendChild(yes); row.appendChild(no); box.appendChild(row);
      $("log").appendChild(box); $("log").scrollTop = $("log").scrollHeight;
      function done(v) { row.remove(); box.appendChild(document.createTextNode(v ? "  → 진행" : "  → 취소")); resolve(v); }
      yes.onclick = function () { done(true); };
      no.onclick = function () { done(false); };
    });
  }

  function where(inp) { return (inp.sheet ? inp.sheet + "!" : "") + inp.range; }

  function runTool(name, inp) {
    switch (name) {
      case "get_sheet_info":
        add("tool", "📋 시트 정보 확인");
        return Sheet.info();
      case "read_range":
        if (Sheet.cellCount(inp.range) > 2000) return Promise.resolve({ error: "2000칸이 넘어. 범위를 나눠서 읽어." });
        add("tool", "👀 " + where(inp) + " 읽는 중");
        return Sheet.read(inp.range, inp.sheet);
      case "write_range": {
        var n = Sheet.cellCount(inp.range);
        var go = n > confirmLimit() ? ask(where(inp) + " — " + n + "칸을 고치려고 해. 진행할까?") : Promise.resolve(true);
        return go.then(function (ok) {
          if (!ok) return { error: "사용자가 취소했어. 다른 방법을 묻거나 멈춰." };
          add("tool", "✏️ " + where(inp) + " " + n + "칸 수정");
          return Sheet.write(inp.range, inp.values, inp.sheet);
        });
      }
      case "format_range": {
        var fmt = {};
        ["bold", "italic", "fill", "fontColor", "fontSize", "fontName", "numberFormat", "align", "wrap", "border", "borderColor"]
          .forEach(function (k) { if (inp[k] !== undefined) fmt[k] = inp[k]; });
        add("tool", "🎨 " + where(inp) + " 서식 변경");
        return Sheet.format(inp.range, fmt, inp.sheet);
      }
      case "add_sheet":
        add("tool", "➕ 시트 추가: " + inp.name);
        return Sheet.addSheet(inp.name);
      default:
        return Promise.resolve({ error: "모르는 도구: " + name });
    }
  }

  function loop(step) {
    if (stopped) { add("tool", "⏹ 정지했어. 여기까지 바뀐 건 Ctrl+Z로 되돌릴 수 있어."); return Promise.resolve(); }
    if (step >= MAX_STEPS) { add("error", "작업 단계가 너무 많아서 멈췄어. 나눠서 시켜줘."); return Promise.resolve(); }
    setBusy(true, step === 0 ? "생각 중…" : "작업 중… (" + step + "단계)");
    abort = new AbortController();
    return Claude.call({ apiKey: apiKey(), model: model(), messages: history, signal: abort.signal }).then(function (res) {
      addUsage(res.usage);
      history.push({ role: "assistant", content: res.content });
      var uses = [];
      res.content.forEach(function (b) {
        if (b.type === "text" && b.text.trim()) add("claude", b.text.trim());
        if (b.type === "tool_use") uses.push(b);
      });
      if (res.stop_reason !== "tool_use" || !uses.length) return;
      // 도구는 순서대로 하나씩 실행 (시트가 꼬이지 않게)
      var results = [];
      return uses.reduce(function (p, u) {
        return p.then(function () {
          if (stopped) { results.push({ type: "tool_result", tool_use_id: u.id, content: "사용자가 정지함", is_error: true }); return; }
          return runTool(u.name, u.input || {}).then(function (out) {
            results.push({ type: "tool_result", tool_use_id: u.id, content: JSON.stringify(out), is_error: !!(out && out.error) });
          }, function (e) {
            results.push({ type: "tool_result", tool_use_id: u.id, content: "오류: " + (e && e.message || e), is_error: true });
          });
        });
      }, Promise.resolve()).then(function () {
        history.push({ role: "user", content: results });
        return loop(step + 1);
      });
    });
  }

  function send() {
    var text = $("input").value.trim();
    if (!text || busy) return;
    if (!apiKey()) { $("settings").classList.remove("hidden"); add("error", "설정에서 API 키를 먼저 넣어줘."); return; }
    $("input").value = "";
    add("user", text);
    history.push({ role: "user", content: text });
    stopped = false;
    loop(0).catch(function (e) {
      if (e && e.name === "AbortError") add("tool", "⏹ 정지했어.");
      else add("error", explain(e));
      // 실패한 마지막 요청은 대화에서 빼서 다음에 다시 보낼 수 있게
      while (history.length && history[history.length - 1].role === "user" && typeof history[history.length - 1].content !== "string") history.pop();
    }).then(function () { setBusy(false); });
  }

  function explain(e) {
    var s = e && e.status, m = (e && e.message) || String(e);
    if (s === 401) return "API 키가 틀렸어. 설정에서 다시 확인해줘.";
    if (s === 402 || /credit|balance/i.test(m)) return "크레딧이 부족해. 콘솔에서 충전해줘.";
    if (s === 429) return "요청이 너무 많아. 잠깐 뒤에 다시 해줘.";
    if (s === 529 || s === 503) return "클로드 서버가 바빠. 잠깐 뒤에 다시 해줘.";
    if (/Failed to fetch|NetworkError/i.test(m)) return "인터넷 연결을 확인해줘. (" + m + ")";
    return "오류: " + m;
  }

  function init() {
    $("apiKey").value = apiKey();
    $("model").value = model();
    $("confirmCells").value = confirmLimit();
    $("usage").textContent = (parseInt(store(USAGE), 10) || 0).toLocaleString();
    if (!apiKey()) $("settings").classList.remove("hidden");

    $("btnSettings").onclick = function () { $("settings").classList.toggle("hidden"); };
    $("btnSave").onclick = function () {
      store(KEY, $("apiKey").value.trim());
      store(MODEL, $("model").value);
      store(CONFIRM, String(parseInt($("confirmCells").value, 10) || 50));
      $("settings").classList.add("hidden");
      add("tool", "설정 저장했어.");
    };
    $("btnTest").onclick = function () {
      store(KEY, $("apiKey").value.trim());
      add("tool", "연결 확인 중…");
      Claude.call({ apiKey: apiKey(), model: $("model").value, messages: [{ role: "user", content: "연결 테스트야. '연결됐어'라고만 답해." }] })
        .then(function (r) { addUsage(r.usage); add("claude", (r.content[0] && r.content[0].text) || "응답 받음"); }, function (e) { add("error", explain(e)); });
    };
    $("btnNew").onclick = function () { if (busy) return; history = []; $("log").innerHTML = ""; add("tool", "새 대화를 시작했어."); };
    $("btnStop").onclick = function () { stopped = true; if (abort) abort.abort(); $("statusText").textContent = "정지하는 중…"; };
    $("btnSend").onclick = send;
    $("input").addEventListener("keydown", function (e) {
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); send(); }
    });
    add("tool", "클로셀 클로드 창 v1.010. 시트에 대해 뭐든 시켜줘.");
  }

  window.Asc.plugin.init = function () { init(); };
  window.Asc.plugin.button = function () { this.executeCommand("close", ""); };
})(window);
