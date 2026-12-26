"""End-to-end Chrome CDP verification, click-through test, and screenshot capture."""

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
PORT = 8765
CDP_PORT = 9223


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_server():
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
        res = await asyncio.wait_for(fut, timeout=20)
        if "error" in res:
            raise RuntimeError(f"CDP error in {method}: {res['error']}")
        return res.get("result", {})

    async def eval(self, expr: str):
        r = await self.send("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        if "exceptionDetails" in r:
            raise RuntimeError(f"JS exception: {r['exceptionDetails']}")
        return r.get("result", {}).get("value")

    async def screenshot(self, path: Path, full_page: bool = False):
        params = {"format": "png"}
        if full_page:
            metrics = await self.send("Page.getLayoutMetrics")
            cs = metrics["contentSize"]
            params["clip"] = {"x": 0, "y": 0, "width": cs["width"], "height": min(cs["height"], 5500), "scale": 1}
            params["captureBeyondViewport"] = True
        res = await self.send("Page.captureScreenshot", params)
        path.write_bytes(base64.b64decode(res["data"]))


async def run_qa():
    httpd = start_server()
    tmp_profile = tempfile.mkdtemp(prefix="cdp_visdat_")
    proc = subprocess.Popen(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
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
        # Wait for CDP HTTP endpoint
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

            await cdp.send("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 900, "deviceScaleFactor": 1.5, "mobile": False})
            await cdp.send("Page.navigate", {"url": f"http://127.0.0.1:{PORT}/index.html"})
            await asyncio.sleep(2.2)

            # Confirm data loaded cleanly
            loaded = await cdp.eval("!document.getElementById('atlas-content').hidden && document.getElementById('global-error').hidden")
            assert loaded, "Atlas content did not become visible!"

            # Save Desktop default (Steam Dark) preview
            await cdp.screenshot(FIG_DIR / "vercel_desktop_preview.png")
            await cdp.screenshot(SHOT_DIR / "desktop_steam_dark_top.png")

            results = []
            # Overflow check Desktop
            ov_desk = await cdp.eval("document.documentElement.scrollWidth <= window.innerWidth")
            results.append(f"Desktop 1440px no horizontal overflow -> {ov_desk}")

            # Meta populated check
            meta_clean = await cdp.eval("document.getElementById('meta-clean').textContent")
            results.append(f"Metadata loaded real count -> {meta_clean}")

            # Check em dash absence in rendered body text
            has_em = await cdp.eval("document.body.innerText.includes('\\u2014')")
            results.append(f"No em dash in rendered copy -> {not has_em}")

            # Check Plate 01 interactions
            await cdp.eval("document.querySelector('[data-gran=\"yearly\"]').click()")
            p1_yr = await cdp.eval("document.getElementById('line-source-note').textContent")
            await cdp.eval("document.querySelector('.chapter-btn[data-year=\"2017\"]').click()")
            p1_ms = await cdp.eval("document.getElementById('line-scrubber-readout').textContent")
            await cdp.eval("document.getElementById('line-play-btn').click()")
            await asyncio.sleep(0.35)
            p1_playing = await cdp.eval("document.getElementById('line-play-btn').getAttribute('aria-pressed')")
            await cdp.eval("document.getElementById('line-play-btn').click()")
            await cdp.eval("document.querySelector('[data-gran=\"monthly\"]').click()")
            results.append(f"Plate 01 yearly -> {p1_yr}; milestone 2017 -> {p1_ms}; play toggled -> {p1_playing}")

            # Check Plate 02 interactions
            await cdp.eval("document.querySelector('.area-mode-btn[data-mode=\"cumulative\"]').click()")
            a_cum = await cdp.eval("document.getElementById('area-rail-title').textContent")
            await cdp.eval("document.querySelector('.area-mode-btn[data-mode=\"platform\"]').click()")
            a_plat = await cdp.eval("document.getElementById('area-rail-title').textContent")
            await cdp.eval("document.querySelector('.area-mode-btn[data-mode=\"price\"]').click()")
            await cdp.eval("{ const s=document.getElementById('area-scale'); s.value='pct'; s.dispatchEvent(new Event('change')); }")
            a_pct = await cdp.eval("document.getElementById('area-note').textContent")
            await cdp.eval("{ const s=document.getElementById('area-scale'); s.value='abs'; s.dispatchEvent(new Event('change')); }")
            results.append(f"Plate 02 modes -> cum='{a_cum}', plat='{a_plat}', pct='{a_pct}'")

            # Check Plate 03 empty state + reset
            await cdp.eval("document.getElementById('multi-metric').value='pos_ratio'; document.getElementById('multi-metric').dispatchEvent(new Event('change'));")
            m_note = await cdp.eval("document.getElementById('multi-note').textContent")
            await cdp.eval("document.querySelectorAll('.genre-chip[aria-pressed=\"true\"]').forEach(b=>b.click())")
            m_empty = await cdp.eval("!document.getElementById('multi-empty').hidden")
            await cdp.eval("document.getElementById('multi-empty-reset').click()")
            m_restored = await cdp.eval("document.getElementById('multi-empty').hidden && document.querySelectorAll('.genre-chip[aria-pressed=\"true\"]').length === 5")
            await cdp.eval("document.getElementById('multi-metric').value='count'; document.getElementById('multi-metric').dispatchEvent(new Event('change'));")
            results.append(f"Plate 03 metric='{m_note[:38]}...'; emptyState={m_empty}; reset5={m_restored}")

            # Check Plate 04 Heatmap drilldown modal + Escape close + Day-of-week profile
            await cdp.eval("document.querySelector('.seasonal-tab-btn[data-view=\"dow\"]').click()")
            s_dow = await cdp.eval("document.getElementById('seasonal-profile-note').textContent")
            await cdp.eval("document.querySelector('.heat-cell[aria-label^=\"November 2025\"]').dispatchEvent(new MouseEvent('click', {bubbles:true}))")
            await asyncio.sleep(0.2)
            dlg_open = await cdp.eval("document.getElementById('drill-dialog').open")
            dlg_rows = await cdp.eval("document.querySelectorAll('#drill-tbody tr').length")
            await cdp.screenshot(SHOT_DIR / "desktop_drilldown_modal.png")
            await cdp.send("Input.dispatchKeyEvent", {"type": "keyDown", "key": "Escape", "code": "Escape", "windowsVirtualKeyCode": 27})
            await cdp.send("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Escape", "code": "Escape", "windowsVirtualKeyCode": 27})
            await asyncio.sleep(0.15)
            dlg_closed = await cdp.eval("!document.getElementById('drill-dialog').open")
            await cdp.eval("document.querySelector('.seasonal-tab-btn[data-view=\"monthly\"]').click()")
            results.append(f"Plate 04 dow='{s_dow[:40]}...'; modalOpen={dlg_open} ({dlg_rows} games); EscClosed={dlg_closed}")

            # Check Plate 05 Trend Lab slider + Fit switch + screenshot
            await cdp.eval("document.getElementById('plate-trend').scrollIntoView({behavior:'instant'})")
            await asyncio.sleep(0.25)
            await cdp.eval("{ const r2=document.getElementById('ma-window-2'); r2.value='24'; r2.dispatchEvent(new Event('input')); }")
            nan2 = await cdp.eval("document.getElementById('readout-nan2').textContent")
            await cdp.eval("{ const f=document.getElementById('trend-fit-select'); f.value='exp'; f.dispatchEvent(new Event('change')); }")
            r2_exp = await cdp.eval("document.getElementById('readout-r2').textContent")
            await cdp.eval("{ const f=document.getElementById('trend-fit-select'); f.value='poly3'; f.dispatchEvent(new Event('change')); }")
            r2_p3 = await cdp.eval("document.getElementById('readout-r2').textContent")
            await cdp.screenshot(SHOT_DIR / "desktop_trend_lab.png")
            results.append(f"Plate 05 MA-24 NaN={nan2}; R2 exp={r2_exp} vs poly3={r2_p3}")

            # Check Plate 06 Race + Search empty state + real match
            await cdp.eval("document.querySelector('.race-mode-btn[data-mode=\"annual\"]').click()")
            await cdp.eval("{ const rs=document.getElementById('race-scrubber'); rs.value='2016'; rs.dispatchEvent(new Event('input')); }")
            r_yr = await cdp.eval("document.getElementById('race-year-display').textContent")
            await cdp.eval("{ const gs=document.getElementById('game-search'); gs.value='zzzznotarealgame'; gs.dispatchEvent(new Event('input')); }")
            g_empty = await cdp.eval("!document.getElementById('games-empty').hidden")
            await cdp.eval("document.getElementById('games-reset-btn').click()")
            await cdp.eval("{ const gs=document.getElementById('game-search'); gs.value='Terraria'; gs.dispatchEvent(new Event('input')); }")
            g_found = await cdp.eval("document.querySelectorAll('#games-tbody tr').length")
            await cdp.eval("document.getElementById('games-reset-btn').click()")
            results.append(f"Plate 06 raceYr={r_yr}; emptySearch={g_empty}; search('Terraria')={g_found} rows")

            # Capture Plate 01, Plate 04, Plate 06 screenshots
            await cdp.eval("document.getElementById('plate-line').scrollIntoView({behavior:'instant'})")
            await asyncio.sleep(0.2)
            await cdp.screenshot(SHOT_DIR / "desktop_plate1_line.png")
            await cdp.eval("document.getElementById('plate-seasonal').scrollIntoView({behavior:'instant'})")
            await asyncio.sleep(0.2)
            await cdp.screenshot(SHOT_DIR / "desktop_plate4_heat.png")
            await cdp.eval("document.getElementById('plate-race').scrollIntoView({behavior:'instant'})")
            await asyncio.sleep(0.2)
            await cdp.screenshot(SHOT_DIR / "desktop_plate6_race.png")

            # Check Light Mode toggle + screenshot (default is now Steam Dark!)
            await cdp.eval("window.scrollTo(0, 0)")
            await cdp.eval("document.getElementById('theme-toggle').click()")
            await asyncio.sleep(0.3)
            theme_switched = await cdp.eval("document.documentElement.getAttribute('data-theme')")
            await cdp.screenshot(SHOT_DIR / "desktop_steam_light_top.png")
            await cdp.eval("document.getElementById('theme-toggle').click()")
            results.append(f"Theme toggle -> {theme_switched} then back to dark")

            # Capture full Plate 03 screenshot (direct labeling check!)
            await cdp.eval("document.getElementById('plate-multi').scrollIntoView({behavior:'instant'})")
            await asyncio.sleep(0.2)
            await cdp.screenshot(SHOT_DIR / "desktop_multi_direct_label.png")

            # Tablet 820px check
            await cdp.send("Emulation.setDeviceMetricsOverride", {"width": 820, "height": 900, "deviceScaleFactor": 1.5, "mobile": False})
            await cdp.eval("window.scrollTo(0, 0)")
            await asyncio.sleep(0.25)
            ov_tab = await cdp.eval("document.documentElement.scrollWidth <= window.innerWidth")
            await cdp.screenshot(SHOT_DIR / "tablet_820.png")
            results.append(f"Tablet 820px no horizontal overflow -> {ov_tab}")

            # Mobile 390px check + menu toggle + form font size >= 16px
            await cdp.send("Emulation.setDeviceMetricsOverride", {"width": 390, "height": 844, "deviceScaleFactor": 2, "mobile": True})
            await cdp.eval("window.scrollTo(0, 0)")
            await asyncio.sleep(0.3)
            ov_mob = await cdp.eval("document.documentElement.scrollWidth <= window.innerWidth")
            await cdp.eval("document.getElementById('mobile-menu-toggle').click()")
            await asyncio.sleep(0.15)
            mob_menu_open = await cdp.eval("document.getElementById('primary-nav').classList.contains('is-open')")
            await cdp.screenshot(SHOT_DIR / "mobile_390_menu.png")
            await cdp.eval("document.getElementById('mobile-menu-toggle').click()")
            await cdp.screenshot(SHOT_DIR / "mobile_390_top.png")
            inp_fs = await cdp.eval("Math.min(...Array.from(document.querySelectorAll('select, input[type=\"search\"]')).map(e => parseFloat(getComputedStyle(e).fontSize)))")
            min_btn_h = await cdp.eval("Math.min(...Array.from(document.querySelectorAll('.btn, .seg-btn, .genre-chip')).map(e => e.getBoundingClientRect().height).filter(h => h > 0))")
            results.append(f"Mobile 390px noOverflow={ov_mob}; menuOpen={mob_menu_open}; minInputFont={inp_fs}px; minBtnH={min_btn_h:.0f}px")

            # Test direct file:// protocol (double-click from Windows Explorer!)
            file_url = (ROOT / "index.html").resolve().as_uri()
            await cdp.send("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 900, "deviceScaleFactor": 1.5, "mobile": False})
            await cdp.send("Page.navigate", {"url": file_url})
            await asyncio.sleep(1.4)
            file_loaded = await cdp.eval("!document.getElementById('atlas-content').hidden && document.getElementById('meta-clean').textContent === '114.372'")
            results.append(f"Direct file:// load (no server) -> {file_loaded}")

            # Check cursor: pointer and accessible names
            bad_a11y = await cdp.eval("""
                (() => {
                    const issues = [];
                    document.querySelectorAll('button').forEach(b => {
                        if (!b.disabled && getComputedStyle(b).cursor !== 'pointer') issues.push('cursor:' + b.textContent.trim().slice(0,20));
                    });
                    if (!document.documentElement.lang) issues.push('no lang');
                    if (document.querySelectorAll('h1').length !== 1) issues.push('h1 count');
                    return issues;
                })()
            """)
            results.append(f"A11y/R-39 checks issues -> {bad_a11y}")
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
