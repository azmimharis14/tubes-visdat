"""End-to-end Chrome CDP verification, Chart.js check, click-through test, and screenshot capture."""

from __future__ import annotations

import asyncio
import base64
import functools
import http.server
import json
import socketserver
import subprocess
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

import websockets

ROOT = Path(__file__).resolve().parent.parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
FIG_DIR = ROOT / "figures"
SHOT_DIR = ROOT / "docs" / "qa_screenshots"
SHOT_DIR.mkdir(parents=True, exist_ok=True)
PORT = 8766
CDP_PORT = 9224


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
    socketserver.TCPServer.allow_reuse_address = True
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd


class CDPClient:
    def __init__(self, ws):
        self.ws = ws
        self._id = 0
        self.console_errors = []
        self.exceptions = []
        self.failed_requests = []
        self._pending = {}
        self._reader_task = None

    async def start(self):
        self._reader_task = asyncio.create_task(self._reader())

    async def _reader(self):
        try:
            async for raw in self.ws:
                msg = json.loads(raw)
                if "id" in msg and msg["id"] in self._pending:
                    self._pending.pop(msg["id"]).set_result(msg)
                elif msg.get("method") == "Runtime.consoleAPICalled":
                    if msg["params"].get("type") == "error":
                        self.console_errors.append(msg["params"].get("args"))
                elif msg.get("method") == "Runtime.exceptionThrown":
                    self.exceptions.append(msg["params"].get("exceptionDetails", {}).get("text"))
                elif msg.get("method") == "Network.loadingFailed":
                    self.failed_requests.append(msg["params"])
        except asyncio.CancelledError:
            pass

    async def send(self, method: str, params: dict | None = None):
        self._id += 1
        cid = self._id
        fut = asyncio.get_running_loop().create_future()
        self._pending[cid] = fut
        payload = {"id": cid, "method": method}
        if params:
            payload["params"] = params
        await self.ws.send(json.dumps(payload))
        res = await asyncio.wait_for(fut, timeout=25)
        if "error" in res:
            raise RuntimeError(f"CDP error in {method}: {res['error']}")
        return res.get("result", {})

    async def eval(self, expr: str):
        r = await self.send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        if "exceptionDetails" in r:
            raise RuntimeError(f"JS exception: {r['exceptionDetails']}")
        return r.get("result", {}).get("value")

    async def mouse_move(self, x: float, y: float):
        await self.send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})

    async def screenshot(self, path: Path, clip: dict | None = None, beyond: bool = False):
        params = {"format": "png"}
        if clip:
            params["clip"] = {**clip, "scale": 1}
        if beyond:
            params["captureBeyondViewport"] = True
        res = await self.send("Page.captureScreenshot", params)
        path.write_bytes(base64.b64decode(res["data"]))

    async def screenshot_element(self, selector: str, path: Path, pad: int = 12):
        await self.eval(f"document.querySelector({selector!r}).scrollIntoView({{behavior:'instant', block:'start'}})")
        await asyncio.sleep(0.75)
        await self.screenshot(path)


async def run_qa():
    httpd = start_server()
    tmp_profile = tempfile.mkdtemp(prefix="cdp_visdat_")
    proc = subprocess.Popen(
        [
            CHROME,
            "--headless=new",
            "--no-first-run",
            "--no-default-browser-check",
            f"--remote-debugging-port={CDP_PORT}",
            f"--user-data-dir={tmp_profile}",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        for _ in range(40):
            try:
                data = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{CDP_PORT}/json/list", timeout=2).read())
                if data:
                    break
            except Exception:
                time.sleep(0.25)
        ws_url = next(t["webSocketDebuggerUrl"] for t in data if t.get("type") == "page")

        async with websockets.connect(ws_url, max_size=25 * 1024 * 1024) as ws:
            cdp = CDPClient(ws)
            await cdp.start()
            await cdp.send("Page.enable")
            await cdp.send("Runtime.enable")
            await cdp.send("Network.enable")

            await cdp.send("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 960, "deviceScaleFactor": 1.5, "mobile": False})
            await cdp.send("Page.navigate", {"url": f"http://127.0.0.1:{PORT}/index.html"})
            await asyncio.sleep(3.2)

            loaded = await cdp.eval("!document.getElementById('atlas-content').hidden && document.getElementById('global-error').hidden")
            assert loaded, "Atlas content did not load!"

            results = []

            # Chart.js loaded and active instances check
            cjs_info = await cdp.eval("""
                ({
                    version: window.Chart ? window.Chart.version : null,
                    canvases: Array.from(document.querySelectorAll('canvas')).map(c => ({
                        id: c.id,
                        w: Math.round(c.getBoundingClientRect().width),
                        h: Math.round(c.getBoundingClientRect().height),
                        hasChart: !!Chart.getChart(c),
                        type: Chart.getChart(c) ? Chart.getChart(c).config.type : null
                    }))
                })
            """)
            results.append(f"Chart.js version -> {cjs_info['version']}")
            for cv in cjs_info["canvases"]:
                results.append(f"Canvas #{cv['id']} -> type={cv['type']}, size={cv['w']}x{cv['h']}, active={cv['hasChart']}")

            # Desktop hero screenshot (after count-up finished)
            await cdp.eval("window.scrollTo(0, 0)")
            await asyncio.sleep(0.35)
            await cdp.screenshot(FIG_DIR / "vercel_desktop_preview.png")
            await cdp.screenshot(SHOT_DIR / "desktop_steam_dark_top.png")

            ov_desk = await cdp.eval("document.documentElement.scrollWidth <= window.innerWidth")
            meta_clean = await cdp.eval("document.getElementById('meta-clean').textContent")
            has_em = await cdp.eval("document.body.innerText.includes('\\u2014')")
            results.append(f"Desktop 1440px no horizontal overflow -> {ov_desk}")
            results.append(f"Metadata count-up settled -> {meta_clean}")
            results.append(f"No em dash in rendered text -> {not has_em}")

            # Capture Chart 1 (Line Chart) + hover tooltip + mid-animation
            await cdp.screenshot_element("#plate-line", FIG_DIR / "dashboard_line_chartjs.png")
            # Trigger real hover tooltip near late 2024 / 2025 on canvas
            line_pt = await cdp.eval("""
                (() => {
                    const c = document.getElementById('chart-line');
                    const r = c.getBoundingClientRect();
                    return { x: r.left + r.width * 0.90, y: r.top + r.height * 0.42 };
                })()
            """)
            await cdp.mouse_move(line_pt["x"], line_pt["y"])
            await asyncio.sleep(0.45)
            line_hover_txt = await cdp.eval("document.getElementById('line-live-summary').textContent")
            await cdp.screenshot(FIG_DIR / "dashboard_line_tooltip.png")
            results.append(f"Chart 1 tooltip hover -> {line_hover_txt}")

            # Capture mid-playback animation screenshot (move pointer off canvas to clear tooltip)
            await cdp.mouse_move(10, 10)
            await cdp.eval("document.getElementById('line-scrubber').value='140'; document.getElementById('line-scrubber').dispatchEvent(new Event('input'));")
            await asyncio.sleep(0.3)
            await cdp.screenshot(FIG_DIR / "dashboard_line_anim_mid.png")
            mid_readout = await cdp.eval("document.getElementById('line-scrubber-readout').textContent")
            # Restore full cursor + test granularity + chapter
            await cdp.eval("document.querySelector('[data-gran=\"yearly\"]').click()")
            p1_yr = await cdp.eval("document.getElementById('line-source-note').textContent")
            await cdp.eval("document.querySelector('.chapter-btn[data-year=\"2017\"]').click()")
            p1_ms = await cdp.eval("document.getElementById('line-scrubber-readout').textContent")
            await cdp.eval("document.getElementById('line-play-btn').click()")
            await asyncio.sleep(0.35)
            p1_playing = await cdp.eval("document.getElementById('line-play-btn').getAttribute('aria-pressed')")
            await cdp.eval("document.getElementById('line-play-btn').click()")
            await cdp.eval("document.querySelector('[data-gran=\"monthly\"]').click()")
            results.append(f"Chart 1 mid-scrubber={mid_readout}; yearly={p1_yr}; milestone 2017={p1_ms}; play={p1_playing}")

            # Chart 2 (Stacked Area) + legend toggle test + modes
            await cdp.screenshot_element("#plate-area", FIG_DIR / "dashboard_area_chartjs.png")
            toggle_area = await cdp.eval("""
                (() => {
                    const ch = Chart.getChart('chart-area');
                    ch.setDatasetVisibility(0, false);
                    ch.update();
                    const hidden = !ch.isDatasetVisible(0);
                    ch.setDatasetVisibility(0, true);
                    ch.update();
                    return hidden;
                })()
            """)
            await cdp.eval("document.querySelector('.area-mode-btn[data-mode=\"cumulative\"]').click()")
            a_cum = await cdp.eval("document.getElementById('area-rail-title').textContent")
            await cdp.eval("document.querySelector('.area-mode-btn[data-mode=\"platform\"]').click()")
            a_plat = await cdp.eval("document.getElementById('area-rail-title').textContent")
            await cdp.eval("document.querySelector('.area-mode-btn[data-mode=\"price\"]').click()")
            await cdp.eval("{ const s=document.getElementById('area-scale'); s.value='pct'; s.dispatchEvent(new Event('change')); }")
            a_pct = await cdp.eval("document.getElementById('area-note').textContent")
            await cdp.eval("{ const s=document.getElementById('area-scale'); s.value='abs'; s.dispatchEvent(new Event('change')); }")
            results.append(f"Chart 2 legendToggle={toggle_area}; cum='{a_cum}'; plat='{a_plat}'; pct='{a_pct}'")

            # Chart 3 (Multi-line + filter + direct labels) + empty state
            await cdp.screenshot_element("#plate-multi", FIG_DIR / "dashboard_multi_chartjs.png")
            await cdp.eval("""
                document.querySelectorAll('.genre-chip').forEach(b => {
                    if (b.textContent.trim() === 'RPG') b.click();
                });
                document.getElementById('multi-metric').value='pct';
                document.getElementById('multi-metric').dispatchEvent(new Event('change'));
            """)
            await asyncio.sleep(0.65)
            await cdp.screenshot(FIG_DIR / "dashboard_multi_filter_chartjs.png")
            # Empty state + reset
            await cdp.eval("document.querySelectorAll('.genre-chip[aria-pressed=\"true\"]').forEach(b=>b.click())")
            m_empty = await cdp.eval("!document.getElementById('multi-empty').hidden")
            await cdp.eval("document.getElementById('multi-empty-reset').click()")
            m_restored = await cdp.eval("document.getElementById('multi-empty').hidden && document.querySelectorAll('.genre-chip[aria-pressed=\"true\"]').length === 5")
            await cdp.eval("document.getElementById('multi-metric').value='count'; document.getElementById('multi-metric').dispatchEvent(new Event('change'));")
            results.append(f"Chart 3 emptyState={m_empty}; reset5={m_restored}")

            # Plate 04 (SVG Heatmap + Chart.js Seasonal Overlay + Chart.js Bar Chart)
            await cdp.screenshot_element("#plate-seasonal", FIG_DIR / "dashboard_seasonal_chartjs.png")
            await cdp.eval("document.querySelector('.heat-cell[aria-label^=\"November 2025\"]').dispatchEvent(new MouseEvent('click', {bubbles:true}))")
            await asyncio.sleep(0.25)
            dlg_open = await cdp.eval("document.getElementById('drill-dialog').open")
            dlg_rows = await cdp.eval("document.querySelectorAll('#drill-tbody tr').length")
            await cdp.screenshot(FIG_DIR / "dashboard_drilldown_modal.png")
            await cdp.screenshot(SHOT_DIR / "desktop_drilldown_modal.png")
            await cdp.send("Input.dispatchKeyEvent", {"type": "keyDown", "key": "Escape", "code": "Escape", "windowsVirtualKeyCode": 27})
            await cdp.send("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Escape", "code": "Escape", "windowsVirtualKeyCode": 27})
            await asyncio.sleep(0.15)
            dlg_closed = await cdp.eval("!document.getElementById('drill-dialog').open")
            results.append(f"Plate 04 modalOpen={dlg_open} ({dlg_rows} games); EscClosed={dlg_closed}")

            # Plate 05 (Trend Lab)
            await cdp.eval("document.getElementById('plate-trend').scrollIntoView({behavior:'instant', block:'start'})")
            await asyncio.sleep(0.35)
            await cdp.eval("{ const r2=document.getElementById('ma-window-2'); r2.value='24'; r2.dispatchEvent(new Event('input')); }")
            nan2 = await cdp.eval("document.getElementById('readout-nan2').textContent")
            await cdp.eval("{ const f=document.getElementById('trend-fit-select'); f.value='exp'; f.dispatchEvent(new Event('change')); }")
            r2_exp = await cdp.eval("document.getElementById('readout-r2').textContent")
            await cdp.eval("{ const f=document.getElementById('trend-fit-select'); f.value='poly3'; f.dispatchEvent(new Event('change')); }")
            r2_p3 = await cdp.eval("document.getElementById('readout-r2').textContent")
            await cdp.screenshot(FIG_DIR / "dashboard_trend_lab.png")
            results.append(f"Plate 05 MA-24 NaN={nan2}; R2 exp={r2_exp} vs poly3={r2_p3}")

            # Plate 06 (Genre Race + Table)
            await cdp.eval("document.querySelector('.race-mode-btn[data-mode=\"annual\"]').click()")
            await cdp.eval("{ const rs=document.getElementById('race-scrubber'); rs.value='2016'; rs.dispatchEvent(new Event('input')); }")
            r_yr = await cdp.eval("document.getElementById('race-year-display').textContent")
            await cdp.screenshot_element("#plate-race", FIG_DIR / "dashboard_race_explorer.png")
            await cdp.eval("{ const gs=document.getElementById('game-search'); gs.value='zzzznotarealgame'; gs.dispatchEvent(new Event('input')); }")
            g_empty = await cdp.eval("!document.getElementById('games-empty').hidden")
            await cdp.eval("document.getElementById('games-reset-btn').click()")
            await cdp.eval("{ const gs=document.getElementById('game-search'); gs.value='Terraria'; gs.dispatchEvent(new Event('input')); }")
            g_found = await cdp.eval("document.querySelectorAll('#games-tbody tr').length")
            await cdp.eval("document.getElementById('games-reset-btn').click()")
            results.append(f"Plate 06 raceYr={r_yr}; emptySearch={g_empty}; search('Terraria')={g_found} rows")

            # Light mode toggle check + screenshot
            await cdp.eval("window.scrollTo(0, 0)")
            await cdp.eval("document.getElementById('theme-toggle').click()")
            await asyncio.sleep(0.55)
            theme_sw = await cdp.eval("document.documentElement.getAttribute('data-theme')")
            await cdp.screenshot(SHOT_DIR / "desktop_steam_light_top.png")
            await cdp.screenshot_element("#plate-area .split-70-30", SHOT_DIR / "desktop_light_area_chartjs.png", pad=8)
            await cdp.eval("document.getElementById('theme-toggle').click()")
            await asyncio.sleep(0.35)
            results.append(f"Theme toggle -> {theme_sw} then back to dark")

            # Tablet 820px
            await cdp.send("Emulation.setDeviceMetricsOverride", {"width": 820, "height": 900, "deviceScaleFactor": 1.5, "mobile": False})
            await cdp.eval("window.scrollTo(0, 0)")
            await asyncio.sleep(0.3)
            ov_tab = await cdp.eval("document.documentElement.scrollWidth <= window.innerWidth")
            await cdp.screenshot(SHOT_DIR / "tablet_820.png")
            results.append(f"Tablet 820px no overflow -> {ov_tab}")

            # Mobile 390px
            await cdp.send("Emulation.setDeviceMetricsOverride", {"width": 390, "height": 844, "deviceScaleFactor": 2, "mobile": True})
            await cdp.eval("window.scrollTo(0, 0)")
            await asyncio.sleep(0.45)
            ov_mob = await cdp.eval("document.documentElement.scrollWidth <= window.innerWidth")
            await cdp.screenshot(SHOT_DIR / "mobile_390_top.png")
            await cdp.eval("document.getElementById('mobile-menu-toggle').click()")
            await asyncio.sleep(0.15)
            mob_menu_open = await cdp.eval("document.getElementById('primary-nav').classList.contains('is-open')")
            await cdp.screenshot(SHOT_DIR / "mobile_390_menu.png")
            await cdp.eval("document.getElementById('mobile-menu-toggle').click()")
            await cdp.screenshot_element("#plate-seasonal .split-seasonal", SHOT_DIR / "mobile_390_seasonal.png", pad=4)
            inp_fs = await cdp.eval("Math.min(...Array.from(document.querySelectorAll('select, input[type=\"search\"]')).map(e => parseFloat(getComputedStyle(e).fontSize)))")
            min_btn_h = await cdp.eval("Math.min(...Array.from(document.querySelectorAll('.btn, .seg-btn, .genre-chip')).map(e => e.getBoundingClientRect().height).filter(h => h > 0))")
            results.append(f"Mobile 390px noOverflow={ov_mob}; menuOpen={mob_menu_open}; minInputFont={inp_fs}px; minBtnH={min_btn_h:.0f}px")

            # Direct file:// load
            file_url = (ROOT / "index.html").resolve().as_uri()
            await cdp.send("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 960, "deviceScaleFactor": 1.5, "mobile": False})
            await cdp.send("Page.navigate", {"url": file_url})
            await asyncio.sleep(2.4)
            file_loaded = await cdp.eval("!document.getElementById('atlas-content').hidden && !!window.Chart")
            results.append(f"Direct file:// load with Chart.js -> {file_loaded}")

            # A11y / R-39 checks
            bad_a11y = await cdp.eval("""
                (() => {
                    const issues = [];
                    document.querySelectorAll('button').forEach(b => {
                        if (!b.disabled && getComputedStyle(b).cursor !== 'pointer') issues.push('cursor:' + b.textContent.trim().slice(0,20));
                    });
                    if (!document.documentElement.lang) issues.push('no lang');
                    if (document.querySelectorAll('h1').length !== 1) issues.push('h1 count');
                    if (!document.querySelector('main') || !document.querySelector('header') || !document.querySelector('footer')) issues.push('missing landmark');
                    return issues;
                })()
            """)
            results.append(f"A11y/R-39 issues -> {bad_a11y}")
            results.append(f"Console errors -> {len(cdp.console_errors)} | JS exceptions -> {len(cdp.exceptions)} | Failed reqs -> {len(cdp.failed_requests)}")

            print("\n=== QA VERIFICATION REPORT ===")
            for r in results:
                print("RESULT |", r)
            if cdp.console_errors:
                print("CONSOLE ERRORS:", cdp.console_errors)
            if cdp.exceptions:
                print("EXCEPTIONS:", cdp.exceptions)
            if cdp.failed_requests:
                print("FAILED REQS:", cdp.failed_requests)

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        httpd.shutdown()


if __name__ == "__main__":
    asyncio.run(run_qa())
