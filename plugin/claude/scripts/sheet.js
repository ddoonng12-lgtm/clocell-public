// 시트 읽기·쓰기. ONLYOFFICE 편집기 안에서 실행되는 함수는 바깥 변수를 못 쓰므로 Asc.scope로만 값을 넘긴다.
(function (window) {
  "use strict";

  function run(fn, scope, recalc) {
    return new Promise(function (resolve, reject) {
      window.Asc.scope = scope || {};
      try {
        window.Asc.plugin.callCommand(fn, false, !!recalc, function (res) {
          if (res === undefined || res === null || res === "") return resolve({});
          try { resolve(JSON.parse(res)); } catch (e) { resolve({ raw: String(res) }); }
        });
      } catch (e) { reject(e); }
    });
  }

  // "B3:D10" → 셀 수. 열 전체·행 전체 같은 건 크게 잡는다.
  function colNum(s) { var n = 0; for (var i = 0; i < s.length; i++) n = n * 26 + (s.charCodeAt(i) - 64); return n; }
  function cellCount(addr) {
    var a = String(addr).replace(/\$/g, "").toUpperCase().split("!").pop();
    var m = a.match(/^([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?$/);
    if (!m) return 1e9;
    if (!m[3]) return 1;
    return (Math.abs(colNum(m[3]) - colNum(m[1])) + 1) * (Math.abs(+m[4] - +m[2]) + 1);
  }

  function to2D(v) {
    if (Array.isArray(v)) return v.map(function (r) { return Array.isArray(r) ? r : [r]; });
    return [[v]];
  }

  var Sheet = {
    cellCount: cellCount,

    info: function () {
      return run(function () {
        var ws = Api.GetActiveSheet();
        var names = [];
        var all = Api.GetSheets();
        for (var i = 0; i < all.length; i++) names.push(all[i].GetName());
        var sel = Api.GetSelection();
        var used = ws.GetUsedRange();
        return JSON.stringify({
          activeSheet: ws.GetName(),
          sheets: names,
          selection: sel ? sel.GetAddress(false, false, "xlA1", false) : "",
          usedRange: used ? used.GetAddress(false, false, "xlA1", false) : ""
        });
      });
    },

    read: function (range, sheet) {
      return run(function () {
        var s = Asc.scope;
        var ws = s.sheet ? Api.GetSheet(s.sheet) : Api.GetActiveSheet();
        if (!ws) return JSON.stringify({ error: "시트를 찾을 수 없음: " + s.sheet });
        var r = ws.GetRange(s.range);
        if (!r) return JSON.stringify({ error: "범위가 잘못됨: " + s.range });
        return JSON.stringify({
          sheet: ws.GetName(),
          address: r.GetAddress(false, false, "xlA1", false),
          values: r.GetValue(),
          formulas: r.GetFormula()
        });
      }, { range: range, sheet: sheet || "" }).then(function (res) {
        if (res.error) return res;
        var vals = to2D(res.values), fs = to2D(res.formulas);
        // 수식이 있는 칸만 따로 표시해서 토큰을 아낀다.
        var formulas = {};
        for (var i = 0; i < fs.length; i++) for (var j = 0; j < fs[i].length; j++) {
          var f = fs[i][j];
          if (typeof f === "string" && f.charAt(0) === "=") formulas[i + "," + j] = f;
        }
        return { sheet: res.sheet, address: res.address, values: vals, formulas: formulas };
      });
    },

    write: function (range, values, sheet) {
      return run(function () {
        var s = Asc.scope;
        var ws = s.sheet ? Api.GetSheet(s.sheet) : Api.GetActiveSheet();
        if (!ws) return JSON.stringify({ error: "시트를 찾을 수 없음: " + s.sheet });
        var r = ws.GetRange(s.range);
        if (!r) return JSON.stringify({ error: "범위가 잘못됨: " + s.range });
        var v = s.values;
        if (v.length === 1 && v[0].length === 1) r.SetValue(v[0][0]); else r.SetValue(v);
        ws.SetActive();
        r.Select();
        return JSON.stringify({ ok: true, sheet: ws.GetName(), address: r.GetAddress(false, false, "xlA1", false) });
      }, { range: range, values: to2D(values), sheet: sheet || "" }, true);
    },

    format: function (range, fmt, sheet) {
      return run(function () {
        var s = Asc.scope, f = s.fmt;
        var ws = s.sheet ? Api.GetSheet(s.sheet) : Api.GetActiveSheet();
        if (!ws) return JSON.stringify({ error: "시트를 찾을 수 없음: " + s.sheet });
        var r = ws.GetRange(s.range);
        if (!r) return JSON.stringify({ error: "범위가 잘못됨: " + s.range });
        function rgb(hex) {
          var h = String(hex).replace("#", "");
          return Api.CreateColorFromRGB(parseInt(h.substr(0, 2), 16), parseInt(h.substr(2, 2), 16), parseInt(h.substr(4, 2), 16));
        }
        if (f.bold !== undefined) r.SetBold(!!f.bold);
        if (f.italic !== undefined) r.SetItalic(!!f.italic);
        if (f.fill) r.SetFillColor(rgb(f.fill));
        if (f.fontColor) r.SetFontColor(rgb(f.fontColor));
        if (f.fontSize) r.SetFontSize(f.fontSize);
        if (f.fontName) r.SetFontName(f.fontName);
        if (f.numberFormat) r.SetNumberFormat(f.numberFormat);
        if (f.align) r.SetAlignHorizontal(f.align);
        if (f.wrap !== undefined) r.SetWrap(!!f.wrap);
        if (f.border) {
          var c = rgb(f.borderColor || "000000");
          var sides = ["Top", "Bottom", "Left", "Right", "InsideHorizontal", "InsideVertical"];
          for (var i = 0; i < sides.length; i++) r.SetBorders(sides[i], f.border, c);
        }
        ws.SetActive();
        r.Select();
        return JSON.stringify({ ok: true, address: r.GetAddress(false, false, "xlA1", false) });
      }, { range: range, fmt: fmt || {}, sheet: sheet || "" }, true);
    },

    addSheet: function (name) {
      return run(function () {
        Api.AddSheet(Asc.scope.name);
        return JSON.stringify({ ok: true, sheet: Api.GetActiveSheet().GetName() });
      }, { name: name }, true);
    },

    select: function (range, sheet) {
      return run(function () {
        var s = Asc.scope;
        var ws = s.sheet ? Api.GetSheet(s.sheet) : Api.GetActiveSheet();
        if (!ws) return JSON.stringify({ error: "시트를 찾을 수 없음" });
        ws.SetActive();
        ws.GetRange(s.range).Select();
        return JSON.stringify({ ok: true });
      }, { range: range, sheet: sheet || "" });
    }
  };

  window.ClocellSheet = Sheet;
})(window);
