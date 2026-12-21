# 클로셀: 인쇄 열 너비를 엑셀처럼 계산 (페이지 나뉨 위치를 엑셀과 맞춤)
#  엑셀은 화면에선 숫자 폭을 정수로 반올림(돋움 11pt=9px)하지만, 인쇄할 땐 실제 글꼴 폭(약 8.55px)으로 계산해서
#  한 장에 열이 더 들어감. 클로셀은 화면 폭 그대로 인쇄해서 마지막 열(비고 등)이 다음 장으로 넘어갔음.
#  1) 인쇄용 숫자 폭 = 실제 글꼴 폭(힌팅 없는 값)  2) 인쇄 그릴 때도 같은 열 너비로 그림(잘림 방지)
import sys,io
p=sys.argv[1]; s=io.open(p,encoding='utf-8').read()
if 'clc: print mdw' in s: print('already'); sys.exit()
a='''		this.maxDigitWidthForPrint = this.model.workbook.maxDigitWidth;
		this.defaultColWidthPxForPrint = asc_ceil(defaultColWidthPx / 8) * 8;
'''
b=a+'''		try { // clc: print mdw
			var _clcF = AscCommonExcel.g_oDefaultFormat.Font, _clcCtx = document.createElement('canvas').getContext('2d');
			_clcCtx.font = (_clcF.getSize() * 96 / 72 * 10) + 'px "' + _clcF.getName() + '"';
			var _clcM = 0; for (var _clcD = 0; _clcD < 10; _clcD++) { _clcM = Math.max(_clcM, _clcCtx.measureText('' + _clcD).width); }
			_clcM = _clcM / 10;
			if (_clcM > 2 && _clcM < this.maxDigitWidthForPrint && _clcM > this.maxDigitWidthForPrint * 0.8) {
				this.maxDigitWidthForPrint = _clcM;
				this.defaultColWidthPxForPrint = asc_ceil(Asc.floor(((256 * defaultColWidthChars + Asc.floor(128 / _clcM)) / 256) * _clcM) / 8) * 8;
			}
		} catch (e) {}
'''
assert s.count(a)==1, s.count(a); s=s.replace(a,b)
c='	WorksheetView.prototype.drawForPrint = function (drawingCtx, printPagesData, indexPrintPage, pages) {'
assert s.count(c)==1
wrap='''	WorksheetView.prototype.drawForPrint = function () { // clc: draw print with print column widths
		var t = this, saved = null;
		try {
			if (t.maxDigitWidthForPrint && t.model && t.model.workbook && t.maxDigitWidthForPrint !== t.model.workbook.maxDigitWidth && t.cols && t.cols.length) {
				saved = {w: [], def: t.defaultColWidthPx};
				var z = t.getZoom(true) * t.getRetinaPixelRatio();
				for (var i = 0; i < t.cols.length; i++) {
					var c = t.cols[i]; saved.w.push(c.width);
					if (c.width > 0 && c._widthForPrint) c.width = c._widthForPrint * z;
				}
				if (t.defaultColWidthPxForPrint) t.defaultColWidthPx = t.defaultColWidthPxForPrint;
				t.updateColumnsStart = 0; t._updateColumnPositions(); t._cleanCellsTextMetricsCache();
			}
		} catch (e) { saved = null; }
		try {
			return t._clcDrawForPrintOrig.apply(t, arguments);
		} finally {
			if (saved) {
				try {
					for (var j = 0; j < saved.w.length && j < t.cols.length; j++) t.cols[j].width = saved.w[j];
					t.defaultColWidthPx = saved.def;
					t.updateColumnsStart = 0; t._updateColumnPositions(); t._cleanCellsTextMetricsCache();
				} catch (e) {}
			}
		}
	};
	WorksheetView.prototype._clcDrawForPrintOrig = function (drawingCtx, printPagesData, indexPrintPage, pages) {'''
s=s.replace(c,wrap)
io.open(p,'w',encoding='utf-8').write(s); print('patched')
