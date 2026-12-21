// Clocell x2t 래퍼
//  - xls로 저장할 때: 변환기(x2t_core.exe)로 xlsx를 먼저 만들고, PC에 엑셀이 있으면 엑셀로 xls 저장
//    (ONLYOFFICE의 xls 쓰기는 도형·텍스트 상자·열 너비가 깨지기 때문). 엑셀이 없으면 원래 방식.
//  - 파일을 열 때: 아주 큰 사진(긴 변 1600px 초과)을 1600px로 줄여 메모리 사용을 줄임.
//  - 그 밖의 호출은 그대로 x2t_core.exe에 넘김.
using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;

static class ClocellX2t
{
    static readonly string Dir = AppDomain.CurrentDomain.BaseDirectory;
    static string CorePath { get { return Path.Combine(Dir, "x2t_core.exe"); } }
    const int MaxSide = 1600;

    static void Log(string s)
    {
        string line = DateTime.Now.ToString("s") + " " + s + "\r\n";
        try { File.AppendAllText(Path.Combine(Path.GetTempPath(), "clocell_x2t.log"), line); } catch { }
        try { File.AppendAllText(Path.Combine(Dir, "clocell_x2t.log"), line); } catch { }
    }

    static string Quote(string a) { return "\"" + a + "\""; }

    static int RunCore(string args)
    {
        var psi = new ProcessStartInfo(CorePath, args);
        psi.UseShellExecute = false;
        psi.CreateNoWindow = true;
        psi.WorkingDirectory = Dir;
        using (var p = Process.Start(psi)) { p.WaitForExit(); return p.ExitCode; }
    }

    static string Tag(string xml, string name)
    {
        var m = Regex.Match(xml, "<" + name + ">(.*?)</" + name + ">", RegexOptions.Singleline);
        return m.Success ? m.Groups[1].Value : null;
    }
    static string SetTag(string xml, string name, string value)
    {
        return Regex.Replace(xml, "<" + name + ">(.*?)</" + name + ">", "<" + name + ">" + value.Replace("$", "$$") + "</" + name + ">", RegexOptions.Singleline);
    }
    static string Unesc(string s)
    {
        if (s == null) return null;
        return s.Replace("&lt;", "<").Replace("&gt;", ">").Replace("&quot;", "\"").Replace("&apos;", "'").Replace("&amp;", "&");
    }
    static string Esc(string s)
    {
        return s.Replace("&", "&amp;").Replace("<", "&lt;").Replace(">", "&gt;").Replace("\"", "&quot;");
    }

    [STAThread]
    static int Main(string[] args)
    {
        try
        {
            if (args.Length == 1 && args[0].EndsWith(".xml", StringComparison.OrdinalIgnoreCase) && File.Exists(args[0]))
            {
                string xml = File.ReadAllText(args[0], Encoding.UTF8);
                string fmt = (Tag(xml, "m_nFormatTo") ?? "").Trim();
                string to = Unesc(Tag(xml, "m_sFileTo"));
                string from = Unesc(Tag(xml, "m_sFileFrom")) ?? "";
                bool hasPwd = !string.IsNullOrEmpty(Tag(xml, "m_sSavePassword")) || !string.IsNullOrEmpty(Tag(xml, "m_sPassword"));

                if (fmt == "258" && !hasPwd && to != null)
                {
                    int r = SaveXlsWithExcel(xml, to);
                    if (r == 0) return 0;
                }

                var sw = Stopwatch.StartNew();
                int rc = RunCore(Quote(args[0]));
                Log("x2t fmt=" + fmt + " rc=" + rc + " " + sw.ElapsedMilliseconds + "ms from=" + Path.GetFileName(from));

                if (rc == 0 && to != null && (fmt == "8194" || fmt == "8192"))
                {
                    string ext = Path.GetExtension(from).ToLowerInvariant();
                    if (ext == ".xls" || ext == ".xlsx" || ext == ".xlsm" || ext == ".xltx" || ext == ".xlt" || ext == ".ods" || ext == ".xlsb")
                    {
                        sw.Restart();
                        ShrinkMedia(Path.Combine(Path.GetDirectoryName(to), "media"));
                        Log("shrink " + sw.ElapsedMilliseconds + "ms");
                    }
                }
                return rc;
            }
        }
        catch (Exception e) { Log("wrapper error: " + e); }

        var sb = new StringBuilder();
        foreach (var a in args) { if (sb.Length > 0) sb.Append(' '); sb.Append(a.IndexOf(' ') >= 0 || a.Length == 0 ? Quote(a) : a); }
        return RunCore(sb.ToString());
    }

    // ---------- xls 저장: xlsx로 만든 뒤 엑셀로 xls 저장 ----------
    static int SaveXlsWithExcel(string xml, string to)
    {
        Type t = Type.GetTypeFromProgID("Excel.Application");
        if (t == null) { Log("excel not installed, using x2t xls"); return -1; }

        string tmp = Path.Combine(Path.GetTempPath(), "clocell_" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(tmp);
        try
        {
            string xlsx = Path.Combine(tmp, "save.xlsx");
            string xml2 = SetTag(SetTag(xml, "m_sFileTo", Esc(xlsx)), "m_nFormatTo", "257");
            string p2 = Path.Combine(tmp, "params.xml");
            File.WriteAllText(p2, xml2, new UTF8Encoding(false));
            int rc = RunCore(Quote(p2));
            if (rc != 0 || !File.Exists(xlsx)) { Log("x2t xlsx failed rc=" + rc); return -1; }

            string xls = Path.Combine(tmp, "save.xls");
            bool ok = false;
            var th = new Thread(() => { ok = ExcelConvert(t, xlsx, xls); });
            th.SetApartmentState(ApartmentState.STA);
            th.Start();
            if (!th.Join(TimeSpan.FromSeconds(90))) { Log("excel timeout"); KillOurExcel(); return -1; }
            if (!ok || !File.Exists(xls)) return -1;

            File.Copy(xls, to, true);
            Log("saved xls via excel: " + to);
            return 0;
        }
        catch (Exception e) { Log("excel path error: " + e.Message); return -1; }
        finally { try { Directory.Delete(tmp, true); } catch { } }
    }

    static int ourExcelPid = 0;
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);

    static object Get(object o, string p) { return o.GetType().InvokeMember(p, BindingFlags.GetProperty, null, o, null); }
    static void Set(object o, string p, object v) { o.GetType().InvokeMember(p, BindingFlags.SetProperty, null, o, new object[] { v }); }
    static object Call(object o, string m, params object[] a) { return o.GetType().InvokeMember(m, BindingFlags.InvokeMethod, null, o, a); }

    static bool ExcelConvert(Type t, string src, string dst)
    {
        object app = null, books = null, wb = null;
        try
        {
            app = Activator.CreateInstance(t);
            try { uint pid; GetWindowThreadProcessId(new IntPtr(Convert.ToInt64(Get(app, "Hwnd"))), out pid); ourExcelPid = (int)pid; } catch { }
            Set(app, "Visible", false);
            Set(app, "DisplayAlerts", false);
            try { Set(app, "ScreenUpdating", false); } catch { }
            try { Set(app, "EnableEvents", false); } catch { }
            try { Set(app, "AutomationSecurity", 3); } catch { }   // 매크로 실행 안 함
            books = Get(app, "Workbooks");
            wb = Call(books, "Open", src, 0, true);                 // 링크 업데이트 안 함, 읽기 전용
            try { Set(wb, "CheckCompatibility", false); } catch { }
            Call(wb, "SaveAs", dst, 56);                             // 56 = Excel 97-2003 통합 문서(xls)
            Call(wb, "Close", false);
            return true;
        }
        catch (Exception e) { Log("excel convert error: " + e.Message); return false; }
        finally
        {
            try { if (app != null) Call(app, "Quit"); } catch { }
            foreach (var o in new object[] { wb, books, app }) { try { if (o != null) Marshal.FinalReleaseComObject(o); } catch { } }
            GC.Collect(); GC.WaitForPendingFinalizers();
        }
    }

    static void KillOurExcel()
    {
        try { if (ourExcelPid > 0) Process.GetProcessById(ourExcelPid).Kill(); } catch { }
    }

    // ---------- 열 때 큰 사진 줄이기 ----------
    static void ShrinkMedia(string dir)
    {
        if (!Directory.Exists(dir)) return;
        int n = 0;
        System.Threading.Tasks.Parallel.ForEach(Directory.GetFiles(dir), new System.Threading.Tasks.ParallelOptions { MaxDegreeOfParallelism = Math.Max(1, Environment.ProcessorCount) }, f =>
        {
            string ext = Path.GetExtension(f).ToLowerInvariant();
            if (ext != ".jpg" && ext != ".jpeg" && ext != ".png" && ext != ".bmp") return;
            try { if (ShrinkOne(f, ext)) Interlocked.Increment(ref n); } catch (Exception e) { Log("shrink skip " + Path.GetFileName(f) + ": " + e.Message); }
        });
        if (n > 0) Log("shrunk " + n + " images in " + dir);
    }

    static bool ShrinkOne(string f, string ext)
    {
        byte[] data = File.ReadAllBytes(f);
        Bitmap resized;
        using (var ms = new MemoryStream(data))
        using (var img = Image.FromStream(ms, false, false))
        {
            int w = img.Width, h = img.Height, m = Math.Max(w, h);
            if (m <= MaxSide) return false;
            foreach (int id in img.PropertyIdList) if (id == 0x0112) {          // EXIF 방향 정보가 있으면 건드리지 않음
                var pi = img.GetPropertyItem(0x0112);
                if (pi.Value != null && pi.Value.Length > 0 && pi.Value[0] != 1) return false;
            }
            double s = (double)MaxSide / m;
            int nw = Math.Max(1, (int)Math.Round(w * s)), nh = Math.Max(1, (int)Math.Round(h * s));
            resized = new Bitmap(nw, nh, ext == ".png" ? PixelFormat.Format32bppArgb : PixelFormat.Format24bppRgb);
            resized.SetResolution(img.HorizontalResolution, img.VerticalResolution);
            using (var g = Graphics.FromImage(resized))
            {
                g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                g.PixelOffsetMode = PixelOffsetMode.HighQuality;
                g.CompositingQuality = CompositingQuality.HighQuality;
                g.SmoothingMode = SmoothingMode.HighQuality;
                if (ext != ".png") g.Clear(Color.White);
                g.DrawImage(img, new Rectangle(0, 0, nw, nh));
            }
        }
        using (resized)
        {
            string tmp = f + ".clc";
            if (ext == ".jpg" || ext == ".jpeg")
            {
                ImageCodecInfo jpg = null;
                foreach (var c in ImageCodecInfo.GetImageEncoders()) if (c.FormatID == ImageFormat.Jpeg.Guid) jpg = c;
                var ep = new EncoderParameters(1);
                ep.Param[0] = new EncoderParameter(System.Drawing.Imaging.Encoder.Quality, 90L);
                resized.Save(tmp, jpg, ep);
            }
            else if (ext == ".png") resized.Save(tmp, ImageFormat.Png);
            else resized.Save(tmp, ImageFormat.Bmp);
            File.Copy(tmp, f, true);
            File.Delete(tmp);
        }
        return true;
    }
}
