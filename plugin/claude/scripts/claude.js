// 클로드 API 호출과 도구 정의.
(function (window) {
  "use strict";

  var SYSTEM = [
    "너는 스프레드시트 프로그램 '클로셀' 안에 들어 있는 클로드야. 사용자는 소방시설 점검·관리 회사 직원이고, 견적서·지적사항·관리대장·사진대지 같은 엑셀 파일을 다뤄.",
    "시트를 직접 읽고 고칠 수 있는 도구가 있어. 추측하지 말고 먼저 get_sheet_info와 read_range로 실제 내용을 확인한 다음 고쳐.",
    "고칠 때는 필요한 칸만 고치고, 기존 서식·수식·병합은 건드리지 마. 수식으로 계산되는 칸은 값을 덮어쓰지 말고 수식을 써.",
    "수식은 엑셀과 똑같이 써(예: =SUM(H17:H26)). 엑셀에 없는 함수는 쓰지 마.",
    "답은 한국어로 짧고 바로 쓸 수 있게. 무엇을 어느 칸에 했는지 한두 줄로 알려줘."
  ].join("\n");

  var TOOLS = [
    {
      name: "get_sheet_info",
      description: "현재 시트 이름, 전체 시트 목록, 선택한 범위, 내용이 있는 범위를 알려준다. 작업 시작할 때 먼저 부른다.",
      input_schema: { type: "object", properties: {} }
    },
    {
      name: "read_range",
      description: "범위의 값과 수식을 읽는다. 한 번에 2000칸 이하로 나눠 읽는다. formulas는 '행,열'(범위 안 0부터) → 수식.",
      input_schema: {
        type: "object",
        properties: {
          range: { type: "string", description: "A1 형식 범위. 예: A1:H30" },
          sheet: { type: "string", description: "시트 이름. 비우면 현재 시트" }
        },
        required: ["range"]
      }
    },
    {
      name: "write_range",
      description: "범위에 값이나 수식을 쓴다. values는 2차원 배열이고 범위 크기와 같아야 한다. '='로 시작하면 수식으로 들어간다. 쓴 범위는 선택돼서 사용자 눈에 보인다. Ctrl+Z 한 번으로 되돌릴 수 있다.",
      input_schema: {
        type: "object",
        properties: {
          range: { type: "string" },
          values: { type: "array", items: { type: "array", items: {} } },
          sheet: { type: "string" }
        },
        required: ["range", "values"]
      }
    },
    {
      name: "format_range",
      description: "범위 서식을 바꾼다. 색은 6자리 16진수(예: FFF2CC). border는 Thin, Medium, Thick, None 중 하나. align은 left, center, right.",
      input_schema: {
        type: "object",
        properties: {
          range: { type: "string" },
          sheet: { type: "string" },
          bold: { type: "boolean" },
          italic: { type: "boolean" },
          fill: { type: "string" },
          fontColor: { type: "string" },
          fontSize: { type: "number" },
          fontName: { type: "string" },
          numberFormat: { type: "string", description: "예: #,##0 / 0.0% / yyyy-mm-dd" },
          align: { type: "string", enum: ["left", "center", "right"] },
          wrap: { type: "boolean" },
          border: { type: "string", enum: ["Thin", "Medium", "Thick", "None"] },
          borderColor: { type: "string" }
        },
        required: ["range"]
      }
    },
    {
      name: "add_sheet",
      description: "새 시트를 추가한다.",
      input_schema: { type: "object", properties: { name: { type: "string" } }, required: ["name"] }
    }
  ];

  function call(opts) {
    // opts: { apiKey, model, messages, signal }
    return fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      signal: opts.signal,
      headers: {
        "content-type": "application/json",
        "x-api-key": opts.apiKey,
        "anthropic-version": "2023-06-01",
        "anthropic-dangerous-direct-browser-access": "true"
      },
      body: JSON.stringify({
        model: opts.model,
        max_tokens: 4096,
        system: SYSTEM,
        tools: TOOLS,
        messages: opts.messages
      })
    }).then(function (res) {
      return res.text().then(function (t) {
        var j; try { j = JSON.parse(t); } catch (e) { j = null; }
        if (!res.ok) {
          var m = (j && j.error && j.error.message) || t || ("HTTP " + res.status);
          var err = new Error(m); err.status = res.status; throw err;
        }
        return j;
      });
    });
  }

  window.ClocellClaude = { call: call, TOOLS: TOOLS };
})(window);
