# 클로셀: 그림 '투명한 색 설정'(a:clrChange) 화면/인쇄 반영 — sdk-all.js 또는 ShapeDrawer.js에 적용
import sys,io
p=sys.argv[1]; s=io.open(p,encoding='utf-8').read()
if 'clcClrChangeCanvas' in s: print('already'); sys.exit()
helper=r'''
var clcClrChangeCache = {};
function clcClrChangeCanvas(fill, imageData) {
	try {
		if (!fill || !fill.Effects || !fill.Effects.length || !imageData || !imageData.Image) return null;
		var eff = null;
		for (var i = 0; i < fill.Effects.length; ++i) if (fill.Effects[i] && fill.Effects[i].Type === 27) { eff = fill.Effects[i]; break; }
		if (!eff || !eff.clrFrom || !eff.clrFrom.color || !eff.clrFrom.color.RGBA) return null;
		var c = eff.clrFrom.color.RGBA;
		var key = imageData.src + '|' + c.R + ',' + c.G + ',' + c.B;
		if (clcClrChangeCache[key]) return clcClrChangeCache[key];
		var img = imageData.Image, w = img.naturalWidth || img.width, h = img.naturalHeight || img.height;
		if (!w || !h) return null;
		var cv = document.createElement('canvas'); cv.width = w; cv.height = h;
		var ctx = cv.getContext('2d'); ctx.drawImage(img, 0, 0, w, h);
		var id = ctx.getImageData(0, 0, w, h), d = id.data, T = 30;
		for (var k = 0, n = d.length; k < n; k += 4) {
			if (Math.abs(d[k] - c.R) <= T && Math.abs(d[k + 1] - c.G) <= T && Math.abs(d[k + 2] - c.B) <= T) d[k + 3] = 0;
		}
		ctx.putImageData(id, 0, 0);
		clcClrChangeCache[key] = cv;
		return cv;
	} catch (e) { return null; }
}
'''
a='CShapeDrawer.prototype.drawBlipFillStretch = function (imageData) {'
assert s.count(a)==1; s=s.replace(a,helper+a)
old='\t\t\tthis.UniFill.fill.canvas\n\t\t);'
n=s.count(old); assert n==2,n
s=s.replace(old,'\t\t\t(this.UniFill.fill.canvas || clcClrChangeCanvas(this.UniFill.fill, imageData))\n\t\t);')
b='const image = getFullImageSrc2(this.UniFill.fill.RasterImageId);'
assert s.count(b)==1
s=s.replace(b,'let image = getFullImageSrc2(this.UniFill.fill.RasterImageId); { const _cv = clcClrChangeCanvas(this.UniFill.fill, Asc.editor.ImageLoader.map_image_index[image]); if (_cv) { if (!_cv._clcUrl) _cv._clcUrl = _cv.toDataURL("image/png"); image = _cv._clcUrl; } }')
io.open(p,'w',encoding='utf-8').write(s); print('patched')
