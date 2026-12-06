#!/usr/bin/env python
"""Independent UI/EN audit harness for StudyGraph.

This is QA evidence tooling only: it measures, it does not judge or fix.
It starts its own server unless one is already answering at --base-url,
drives Chromium through Playwright, and writes screenshots + JSON + markdown
under qa/<tag>/.

What it measures
  1. Visible CJK text still present per view, in EN (default UI language) and
     ZH (reference), with up to 12 offending snippets and a CSS-ish selector.
  2. Login -> workspace transition: #app-shell timing, #workspace-transition /
     #app-toast appearance, account correspondence, for both the demo
     credential path and the demo-account-card path.
  3. Report view provenance: fixture numbers (18 / 14 / 77.8) or seed/telemetry
     wording vs an account-scoped dashboard; report API network traffic.
  4. Quiz attempt persistence: does clicking a quiz option POST
     /api/reports/attempts, and with what status (0 == not fired).
  5. Backend probes: GET /api/reports/summary (with/without account params),
     GET /api/reports/trend, POST /api/reports/attempts.

Usage
  python scripts/ui_en_audit.py --tag baseline
  python scripts/ui_en_audit.py --tag after --base-url http://127.0.0.1:8320

Exit code is 0 whenever a measurement report was produced (findings are
expected output); 2 only when the harness itself could not run.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlparse

import requests
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
QA_ROOT = ROOT / "qa"
DEFAULT_BASE = "http://127.0.0.1:8320"
DEFAULT_TAG = "run"
DEMO_STUDENT_ID = "50106070"
DEMO_NAME_TOKENS = ("Wu Yuxuan", "吴宇轩", DEMO_STUDENT_ID)

ATTEMPTS_PAYLOAD = {
    "accountId": DEMO_STUDENT_ID,
    "itemId": "qa-baseline",
    "subject": "se",
    "correct": True,
    "chosen": "B",
    "source": "qa",
    "lang": "en",
}

# ---------------------------------------------------------------------------
# CJK counting
# ---------------------------------------------------------------------------
CJK_IDEO = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f]")
CJK_KANA = re.compile(r"[\u3040-\u30ff\u31f0-\u31ff]")
CJK_PUNCT = re.compile(
    r"[\u3001-\u303f\uff01-\uff0f\uff1a-\uff20\uff3b-\uff40\uff5b-\uff65]"
)


def count_cjk(text: str) -> dict:
    if not text:
        return {"total": 0, "ideographs": 0, "kana": 0, "punct": 0}
    ideo = len(CJK_IDEO.findall(text))
    kana = len(CJK_KANA.findall(text))
    punct = len(CJK_PUNCT.findall(text))
    return {"total": ideo + kana + punct, "ideographs": ideo, "kana": kana, "punct": punct}


def has_cjk(text: str) -> bool:
    return bool(CJK_IDEO.search(text) or CJK_KANA.search(text) or CJK_PUNCT.search(text))


def short(value, limit: int = 400) -> str:
    text = str(value) if value is not None else ""
    return text if len(text) <= limit else text[:limit] + "…"


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# Browser-side extraction JS
# ---------------------------------------------------------------------------
EXTRACT_JS = r"""
() => {
  const CJK = /[\u3001-\u303f\uff01-\uff0f\uff1a-\uff20\uff3b-\uff40\uff5b-\uff65\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/;
  const SKIP = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "TEMPLATE", "OPTION", "SELECT", "HEAD", "TITLE"]);

  const visible = (el) => {
    if (!el || !el.isConnected) return false;
    try {
      if (el.closest("[hidden]")) return false;
      const cs = window.getComputedStyle(el);
      if (cs.display === "none" || cs.visibility === "hidden" || cs.visibility === "collapse") return false;
      if (Number(cs.opacity) === 0) return false;
      if (el.getClientRects().length === 0) return false;
    } catch (e) {
      return false;
    }
    return true;
  };

  const selectorFor = (el) => {
    const parts = [];
    let cur = el, guard = 0;
    while (cur && cur.nodeType === 1 && cur !== document.documentElement && guard < 6) {
      if (cur === document.body) { parts.unshift("body"); break; }
      let seg = cur.tagName.toLowerCase();
      if (cur.id) { parts.unshift("#" + cur.id); break; }
      const classes = Array.from(cur.classList || []).filter((c) => /^[A-Za-z_][\w-]*$/.test(c)).slice(0, 2);
      if (classes.length) seg += "." + classes.join(".");
      const parent = cur.parentElement;
      if (parent) {
        const same = Array.from(parent.children).filter((s) => s.tagName === cur.tagName);
        if (same.length > 1) seg += ":nth-of-type(" + (same.indexOf(cur) + 1) + ")";
      }
      parts.unshift(seg);
      cur = cur.parentElement;
      guard += 1;
    }
    return parts.join(" > ");
  };

  const textCjk = [];
  let textChars = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
  let node = walker.nextNode();
  while (node) {
    const raw = node.nodeValue;
    if (raw && raw.trim()) {
      const parent = node.parentElement;
      if (parent && !SKIP.has(parent.tagName) && visible(parent)) {
        const text = raw.replace(/\s+/g, " ").trim();
        if (text) {
          textChars += text.length;
          if (CJK.test(text) && textCjk.length < 40) {
            textCjk.push({text: text.slice(0, 240), selector: selectorFor(parent), tag: parent.tagName.toLowerCase()});
          }
        }
      }
    }
    node = walker.nextNode();
  }

  const attrCjk = [];
  const seenAttr = new Set();
  const attrEls = document.querySelectorAll("[placeholder], [aria-label], [title], input, textarea, select, button");
  for (const el of attrEls) {
    if (!visible(el)) continue;
    for (const attr of ["placeholder", "aria-label", "title"]) {
      const val = (el.getAttribute(attr) || "").trim();
      if (!val || !CJK.test(val)) continue;
      const key = attr + "|" + val;
      if (seenAttr.has(key)) continue;
      seenAttr.add(key);
      if (attrCjk.length < 20) {
        attrCjk.push({text: val.slice(0, 240), selector: selectorFor(el), attr: attr});
      }
    }
  }

  return {
    text: (document.body.innerText || "").slice(0, 200000),
    textChars: textChars,
    chunks: textCjk,
    attrs: attrCjk,
    htmlLang: document.documentElement.lang || "",
    title: (document.title || "").slice(0, 300),
    url: location.href,
  };
}
"""

REPORT_JS = r"""
() => {
  const v = document.querySelector("#view-report");
  if (!v) return {present: false};
  const text = v.innerText || "";
  return {
    present: true,
    active: v.classList.contains("active"),
    text: text,
    textLen: text.length,
    charts: v.querySelectorAll("canvas, svg").length,
    tables: v.querySelectorAll("table").length,
    accountRefs: (text.match(/50106070/g) || []).length,
    reportNodes: v.querySelectorAll('[id^="report-"], [class*="report-"]').length,
    ids: Array.from(v.querySelectorAll("[id]")).map((e) => e.id).slice(0, 80),
    textPreview: text.slice(0, 4000),
  };
}
"""

TABS_JS = r"""
() => {
  const visible = (el) => {
    if (!el) return false;
    try {
      const cs = getComputedStyle(el);
      if (cs.display === "none" || cs.visibility === "hidden") return false;
      return el.getClientRects().length > 0;
    } catch (e) { return false; }
  };
  const section = document.querySelector("#view-personal");
  const tabs = Array.from(document.querySelectorAll('.pw-tabs [data-pw="tab"], #view-personal [data-pw="tab"]'))
    .filter(visible)
    .map((b) => ({id: (b.dataset.id || "").slice(0, 40), text: (b.innerText || "").trim().slice(0, 80)}));
  const courses = Array.from(document.querySelectorAll('#view-personal [data-pw="course"], #view-personal .pw-course-card'))
    .filter(visible).length;
  return {
    exists: !!section,
    active: !!section && section.classList.contains("active"),
    visible: visible(section),
    htmlChars: section ? section.innerHTML.length : 0,
    tabs: tabs,
    courses: courses,
  };
}
"""

FLOW_STATE_JS = r"""
() => {
  const q = (sel) => document.querySelector(sel);
  const visible = (el) => {
    if (!el) return false;
    try {
      const cs = getComputedStyle(el);
      if (cs.display === "none" || cs.visibility === "hidden" || Number(cs.opacity) === 0) return false;
      return el.getClientRects().length > 0;
    } catch (e) { return false; }
  };
  const toast = q("#app-toast") || document.querySelector('[class*="toast"]');
  const transition = q("#workspace-transition") || document.querySelector('[class*="workspace-transition"]');
  const shell = q("#app-shell");
  return {
    shell: visible(shell),
    shellDisplay: shell ? getComputedStyle(shell).display : null,
    shellClass: shell ? shell.className : "",
    transition: visible(transition),
    transitionExists: !!transition,
    transitionClass: transition ? transition.className : "",
    transitionText: transition ? (transition.innerText || "").trim().slice(0, 300) : "",
    toast: visible(toast),
    toastExists: !!toast,
    toastClass: toast ? toast.className : "",
    toastText: toast ? (toast.innerText || "").trim().slice(0, 300) : "",
    modal: visible(q("#login-modal")),
    modalExists: !!q("#login-modal"),
    portal: visible(q("#portal-landing")),
    banner: (q("#auth-feedback-banner") ? q("#auth-feedback-banner").innerText || "" : "").trim().slice(0, 300),
    bodyClass: (document.body && document.body.className) || "",
  };
}
"""

ACCOUNT_JS = r"""
() => {
  const txt = (sel) => { const el = document.querySelector(sel); return el ? (el.innerText || "").trim().slice(0, 200) : ""; };
  let stored = null;
  try { stored = JSON.parse(localStorage.getItem("smartstudy_current_user") || "null"); } catch (e) { stored = null; }
  const storedId = stored && (stored.id || stored.student_id || stored.studentId)
    ? String(stored.id || stored.student_id || stored.studentId) : "";
  const storedName = stored && (stored.name || stored.display_name) ? String(stored.name || stored.display_name) : "";
  let lang = null;
  try { lang = localStorage.getItem("smartstudy_lang"); } catch (e) { lang = null; }
  return {
    name: txt("#current-user-name"),
    role: txt("#current-user-role"),
    avatar: txt("#current-user-avatar"),
    storedId: storedId,
    storedName: storedName,
    storedKeys: stored ? Object.keys(stored) : [],
    lang: lang,
    activeNav: Array.from(document.querySelectorAll(".nav-tab-item.active")).map((e) => e.dataset.view || (e.innerText || "").trim()),
    activeView: Array.from(document.querySelectorAll(".view-section.active")).map((e) => e.id),
    hash: location.hash,
    url: location.href,
  };
}
"""

DEMO_CARDS_JS = r"""
() => {
  const visible = (el) => { try { const cs = getComputedStyle(el); if (cs.display === "none" || cs.visibility === "hidden") return false; return el.getClientRects().length > 0; } catch (e) { return false; } };
  const cards = Array.from(document.querySelectorAll("#demo-accounts-list .demo-user-card, #portal-demo-accounts .demo-user-card, [data-student-id]"));
  const out = [];
  const seen = new Set();
  for (const card of cards) {
    if (!visible(card)) continue;
    const label = (card.innerText || "").trim().replace(/\s+/g, " ").slice(0, 160);
    const key = label + "|" + (card.dataset.studentId || "");
    if (seen.has(key)) continue;
    seen.add(key);
    out.push({label: label, studentId: card.dataset.studentId || card.getAttribute("data-student-id") || ""});
  }
  return out;
}
"""

JS_VISIBLE = r"""
(sel) => {
  const el = document.querySelector(sel);
  if (!el) return false;
  try {
    const cs = getComputedStyle(el);
    if (cs.display === "none" || cs.visibility === "hidden" || Number(cs.opacity) === 0) return false;
    return el.getClientRects().length > 0;
  } catch (e) { return false; }
}
"""

JS_VISIBLE_ANY = r"""
(sels) => {
  for (const sel of sels) {
    let el = null;
    try { el = document.querySelector(sel); } catch (e) { continue; }
    if (!el) continue;
    try {
      const cs = getComputedStyle(el);
      if (cs.display === "none" || cs.visibility === "hidden" || Number(cs.opacity) === 0) continue;
      if (el.getClientRects().length === 0) continue;
      return sel;
    } catch (e) { continue; }
  }
  return null;
}
"""


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------
def sha1_text(text: str) -> str:
    import hashlib

    return hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()[:16]


def port_free(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.4)
        return sock.connect_ex(("127.0.0.1", port)) != 0


def next_free_port(start: int, limit: int = 30) -> int:
    for port in range(start, start + limit):
        if port_free(port):
            return port
    raise RuntimeError(f"no free port in {start}..{start + limit - 1}")


def http_ready(base: str, timeout: float = 1.5) -> tuple[bool, str | None, int | None]:
    for path in ("/api/health", "/"):
        try:
            resp = requests.get(base + path, timeout=timeout)
            if resp.status_code < 500:
                return True, path, resp.status_code
        except Exception:
            continue
    return False, None, None


def wait_http_ready(base: str, timeout: float) -> tuple[bool, str | None, int | None]:
    deadline = time.time() + timeout
    last: tuple[bool, str | None, int | None] = (False, None, None)
    while time.time() < deadline:
        last = http_ready(base, 1.5)
        if last[0]:
            return last
        time.sleep(0.3)
    return last


class ServerHandle:
    def __init__(self, proc, log_file, port: int, log_path: Path):
        self.proc = proc
        self.log_file = log_file
        self.port = port
        self.log_path = log_path


def read_log_tail(path: Path, limit: int = 2500) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""
    return text[-limit:]


def ensure_server(base_url: str, tag: str, outdir: Path, no_server: bool) -> tuple[str, ServerHandle | None, dict]:
    base = base_url.rstrip("/")
    ok, path, status = http_ready(base)
    if ok:
        return base, None, {"mode": "external", "probe": path, "status": status}

    if no_server:
        raise RuntimeError(f"no server reachable at {base} and --no-server was given")

    parsed = urlparse(base)
    host = parsed.hostname or "127.0.0.1"
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise RuntimeError(f"refusing to start a local server for external host {host!r}")
    requested_port = parsed.port or 8320
    port = requested_port if port_free(requested_port) else next_free_port(requested_port + 1)
    if port != requested_port:
        base = f"http://127.0.0.1:{port}"

    log_path = outdir / "server.log"
    log_file = open(log_path, "w", encoding="utf-8", errors="replace")
    creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "backend.app.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
        "--log-level",
        "warning",
    ]
    print(f"[ui-audit] starting server: {' '.join(cmd)} (cwd={ROOT})", flush=True)
    env = dict(os.environ)
    env.setdefault("PYTHONUTF8", "1")
    env.setdefault("PYTHONIOENCODING", "utf-8")
    # main.py's cross-site guard builds its CORS allow-list from settings.PORT
    # (default 8000) and rejects any browser POST whose Origin port differs with
    # 403. Force the app to see the port we are actually serving on so browser
    # POSTs (auth login, diagnose, attempt persistence) behave like production.
    env["PORT"] = str(port)
    env["HOST"] = "127.0.0.1"
    proc = subprocess.Popen(
        cmd,
        cwd=str(ROOT),
        stdout=log_file,
        stderr=subprocess.STDOUT,
        env=env,
        creationflags=creationflags,
    )
    handle = ServerHandle(proc, log_file, port, log_path)
    ok, path, status = wait_http_ready(base, 35.0)
    if not ok:
        tail = read_log_tail(log_path)
        stop_server(handle)
        raise RuntimeError(f"server on port {port} never became ready (last={status})\n--- server.log tail ---\n{tail}")
    print(f"[ui-audit] server ready on {base} (probe={path}, status={status})", flush=True)
    return base, handle, {"mode": "managed", "port": port, "pid": proc.pid, "log": str(log_path.relative_to(QA_ROOT))}


def stop_server(handle: ServerHandle | None) -> None:
    if handle is None:
        return
    try:
        handle.proc.terminate()
    except Exception:
        pass
    try:
        handle.proc.wait(timeout=8)
    except Exception:
        try:
            handle.proc.kill()
            handle.proc.wait(timeout=5)
        except Exception:
            pass
    try:
        handle.log_file.close()
    except Exception:
        pass
    deadline = time.time() + 6
    while time.time() < deadline and not port_free(handle.port):
        time.sleep(0.2)


# ---------------------------------------------------------------------------
# diagnostics + network sinks
# ---------------------------------------------------------------------------
class Diagnostics:
    def __init__(self, lang: str):
        self.lang = lang
        self.view = "boot"
        self.events: list[dict] = []

    def add(self, kind: str, text, **extra) -> None:
        self.events.append(
            {
                "lang": self.lang,
                "view": self.view,
                "kind": kind,
                "text": short(text, 1000),
                "ts": round(time.time(), 3),
                **extra,
            }
        )


class NetSink:
    def __init__(self):
        self.requests: list[dict] = []
        self.responses: list[dict] = []
        self.failures: list[dict] = []
        self._pending: dict[tuple[str, str], list[dict]] = {}

    def on_request(self, req) -> None:
        try:
            post_data = req.post_data
        except Exception:
            post_data = None
        rec = {
            "method": req.method,
            "url": req.url,
            "path": urlparse(req.url).path,
            "ts": time.perf_counter(),
            "post_data": short(post_data, 2000),
            "status": None,
        }
        self.requests.append(rec)
        self._pending.setdefault((req.method, req.url), []).append(rec)

    def on_response(self, resp) -> None:
        try:
            rec = {
                "method": resp.request.method,
                "url": resp.url,
                "path": urlparse(resp.url).path,
                "status": resp.status,
                "ts": time.perf_counter(),
            }
        except Exception:
            return
        self.responses.append(rec)
        pending = self._pending.get((rec["method"], rec["url"]))
        if pending:
            req_rec = pending.pop(0)
            if req_rec.get("status") is None:
                req_rec["status"] = resp.status

    def on_requestfailed(self, req) -> None:
        self.failures.append(
            {
                "method": req.method,
                "url": req.url,
                "failure": short(getattr(req, "failure", "") or "", 300),
                "ts": time.perf_counter(),
            }
        )
        pending = self._pending.get((req.method, req.url))
        if pending and pending[0].get("status") is None:
            pending[0]["status"] = "failed"

    def count_paths(self, needles: list[str]) -> dict:
        return {needle: sum(1 for rec in self.requests if needle in rec["path"]) for needle in needles}

    def since(self, marker: float, needles: list[str] | None = None) -> list[dict]:
        out = []
        for rec in self.requests:
            if rec["ts"] < marker:
                continue
            if needles and not any(needle in rec["path"] for needle in needles):
                continue
            out.append(
                {
                    "method": rec["method"],
                    "path": rec["path"],
                    "status": rec["status"],
                    "post_data": rec["post_data"],
                }
            )
        return out

    def responses_for(self, needle: str) -> list[dict]:
        return [{"path": rec["path"], "status": rec["status"]} for rec in self.responses if needle in rec["url"]]


def attach_diagnostics(page, diag: Diagnostics, net: NetSink) -> None:
    def on_pageerror(err):
        diag.add("pageerror", err)

    def on_console(msg):
        if msg.type in ("error", "warning"):
            diag.add("console-" + msg.type, msg.text)

    page.on("pageerror", on_pageerror)
    page.on("console", on_console)
    page.on("request", net.on_request)
    page.on("response", net.on_response)
    page.on("requestfailed", net.on_requestfailed)


# ---------------------------------------------------------------------------
# Playwright helpers
# ---------------------------------------------------------------------------
def new_lang_context(browser, lang: str):
    context = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    context.set_default_timeout(10000)
    context.set_default_navigation_timeout(10000)
    script = 'try { localStorage.setItem("smartstudy_lang", %s); } catch (e) {}' % json.dumps(lang)
    context.add_init_script(script=script)
    return context


def open_page(context, lang: str):
    diag = Diagnostics(lang)
    net = NetSink()
    page = context.new_page()
    attach_diagnostics(page, diag, net)
    return page, diag, net


def is_visible(page, selector: str) -> bool:
    try:
        return bool(page.evaluate(JS_VISIBLE, selector))
    except Exception:
        return False


def wait_visible_any(page, selectors: list[str], timeout_ms: int = 5000) -> str | None:
    deadline = time.perf_counter() + timeout_ms / 1000
    while time.perf_counter() < deadline:
        try:
            found = page.evaluate(JS_VISIBLE_ANY, selectors)
        except Exception:
            found = None
        if found:
            return found
        try:
            page.wait_for_timeout(100)
        except Exception:
            return None
    return None


def wait_visible(page, selector: str, timeout_ms: int = 5000) -> bool:
    return wait_visible_any(page, [selector], timeout_ms) is not None


def try_click(page, selectors: list[str], timeout_ms: int = 3000) -> str | None:
    for selector in selectors:
        try:
            locator = page.locator(selector).first
            if not locator.is_visible(timeout=400):
                continue
            locator.click(timeout=timeout_ms)
            return selector
        except Exception:
            continue
    return None


def fill_first(page, selectors: list[str], value: str) -> str | None:
    for selector in selectors:
        try:
            locator = page.locator(selector).first
            if not locator.is_visible(timeout=400):
                continue
            locator.fill(value, timeout=3000)
            return selector
        except Exception:
            continue
    return None


def goto_app(page, base: str, diag: Diagnostics) -> None:
    diag.view = "portal"
    try:
        page.goto(base, wait_until="domcontentloaded", timeout=10000)
    except Exception as exc:  # noqa: BLE001
        diag.add("navigation-error", exc)
    found = wait_visible_any(
        page,
        ["#portal-landing", "#portal-demo-accounts", "#portal-auth-nav-btn", "#app-shell"],
        8000,
    )
    if not found:
        diag.add("portal-missing", "expected portal selectors never became visible")
    try:
        page.wait_for_timeout(700)
    except Exception:
        pass


def ensure_language(page, lang: str, diag: Diagnostics) -> None:
    try:
        applied = page.evaluate("() => { try { return localStorage.getItem('smartstudy_lang'); } catch (e) { return null; } }")
    except Exception:
        applied = None
    if applied != lang:
        diag.add("language-mismatch", f"expected {lang!r}, localStorage says {applied!r}; forcing + reload")
        try:
            page.evaluate("(lang) => { try { localStorage.setItem('smartstudy_lang', lang); } catch (e) {} }", lang)
            page.reload(wait_until="domcontentloaded", timeout=10000)
            page.wait_for_timeout(600)
        except Exception as exc:  # noqa: BLE001
            diag.add("language-force-failed", exc)


def ensure_view(page, name: str, diag: Diagnostics, timeout_ms: int = 5000) -> dict:
    tried = None
    for selector in (f'.nav-tab-item[data-view="{name}"]', f'[data-view="{name}"]', f'a[href="#{name}"]'):
        try:
            locator = page.locator(selector).first
            if locator.is_visible(timeout=400):
                locator.click(timeout=timeout_ms)
                tried = selector
                break
        except Exception:
            continue
    visible = wait_visible(page, f"#view-{name}", timeout_ms)
    if not visible:
        diag.add("view-not-visible", f"#view-{name} not visible (clicked={tried})")
    return {"clicked": tried, "visible": visible}


def take_shot(page, outdir: Path, name: str, full_page: bool = True) -> str | None:
    path = outdir / name
    try:
        page.screenshot(path=str(path), full_page=full_page, timeout=10000)
        return name
    except Exception:
        try:
            page.screenshot(path=str(path), full_page=False, timeout=5000)
            return name
        except Exception:
            return None


def build_samples(chunks: list[dict], attrs: list[dict], limit: int = 12) -> list[dict]:
    samples: list[dict] = []
    seen: set[str] = set()
    for chunk in chunks or []:
        text = (chunk.get("text") or "").strip()
        if not text or not has_cjk(text) or text in seen:
            continue
        seen.add(text)
        samples.append({"text": short(text, 200), "selector": chunk.get("selector", ""), "kind": "text"})
        if len(samples) >= limit:
            return samples
    for attr in attrs or []:
        text = (attr.get("text") or "").strip()
        if not text or not has_cjk(text) or text in seen:
            continue
        seen.add(text)
        samples.append(
            {"text": short(text, 200), "selector": attr.get("selector", ""), "kind": "attr:" + (attr.get("attr") or "?")}
        )
        if len(samples) >= limit:
            break
    return samples


def capture_view(page, lang: str, view: str, tag: str, outdir: Path, diag: Diagnostics, wait_ms: int = 250) -> dict:
    diag.view = view
    record: dict = {
        "view": view,
        "captured_at": now_iso(),
        "cjk_count": 0,
        "cjk_text": 0,
        "cjk_attr": 0,
        "cjk_ideographs": 0,
        "cjk_kana": 0,
        "cjk_punct": 0,
        "text_chars": 0,
        "text_sha1": "",
        "samples": [],
        "screenshot": None,
        "text_file": None,
        "html_lang": None,
        "title": None,
        "warnings": [],
    }
    try:
        page.wait_for_timeout(wait_ms)
    except Exception:
        pass
    data: dict = {}
    try:
        data = page.evaluate(EXTRACT_JS)
    except Exception as exc:  # noqa: BLE001
        record["warnings"].append("extract failed: " + short(exc, 300))
    text = data.get("text") or ""
    chunks = data.get("chunks") or []
    attrs = data.get("attrs") or []
    text_counts = count_cjk(text)
    attr_counts = count_cjk(" ".join((a.get("text") or "") for a in attrs))
    record.update(
        {
            "cjk_text": text_counts["total"],
            "cjk_attr": attr_counts["total"],
            "cjk_count": text_counts["total"] + attr_counts["total"],
            "cjk_ideographs": text_counts["ideographs"] + attr_counts["ideographs"],
            "cjk_kana": text_counts["kana"] + attr_counts["kana"],
            "cjk_punct": text_counts["punct"] + attr_counts["punct"],
            "text_chars": len(text),
            "text_sha1": sha1_text(text),
            "samples": build_samples(chunks, attrs),
            "html_lang": data.get("htmlLang"),
            "title": short(data.get("title") or "", 200),
            "url": data.get("url") or "",
        }
    )
    shot_name = f"{lang}-{view}.png"
    if take_shot(page, outdir, shot_name):
        record["screenshot"] = f"{tag}/{shot_name}"
    else:
        record["warnings"].append("screenshot failed")
    text_dir = outdir / "text"
    try:
        text_dir.mkdir(parents=True, exist_ok=True)
        text_path = text_dir / f"{lang}-{view}.txt"
        text_path.write_text(text, encoding="utf-8")
        record["text_file"] = f"{tag}/text/{text_path.name}"
    except Exception as exc:  # noqa: BLE001
        record["warnings"].append("text write failed: " + short(exc, 200))
    if not text.strip():
        record["warnings"].append("empty visible text")
    if record["warnings"]:
        diag.add("capture-warnings", "; ".join(record["warnings"]), view=view)
    return record


# ---------------------------------------------------------------------------
# flow probe
# ---------------------------------------------------------------------------
def read_account(page) -> dict:
    try:
        return page.evaluate(ACCOUNT_JS) or {}
    except Exception as exc:  # noqa: BLE001
        return {"error": short(exc, 300)}


def account_matches(account: dict) -> bool:
    haystack = " ".join(
        str(account.get(key) or "") for key in ("name", "role", "storedName", "storedId")
    )
    return any(token.lower() in haystack.lower() for token in DEMO_NAME_TOKENS)


def flow_state(page) -> dict | None:
    try:
        return page.evaluate(FLOW_STATE_JS) or {}
    except Exception:
        return None


def poll_flow(page, outdir: Path, prefix: str, timeout_ms: int = 8000) -> dict:
    result = {
        "shell": False,
        "shell_ms": None,
        "shell_display": None,
        "transition_seen": False,
        "transition_ms": None,
        "transition_exists": False,
        "transition_text": "",
        "toast_seen": False,
        "toast_ms": None,
        "toast_text": "",
        "toast_exists": False,
        "overlay_shot": None,
        "modal_after": None,
        "portal_after": None,
        "banner": "",
        "overlay_cjk": 0,
    }
    t0 = time.perf_counter()
    deadline = t0 + timeout_ms / 1000
    while time.perf_counter() < deadline:
        state = flow_state(page)
        if state is None:
            break
        elapsed = round((time.perf_counter() - t0) * 1000)
        result["shell_display"] = state.get("shellDisplay")
        result["transition_exists"] = result["transition_exists"] or bool(state.get("transitionExists"))
        result["toast_exists"] = result["toast_exists"] or bool(state.get("toastExists"))
        result["modal_after"] = bool(state.get("modal"))
        result["portal_after"] = bool(state.get("portal"))
        if state.get("banner"):
            result["banner"] = short(state.get("banner"), 300)
        if state.get("shell") and not result["shell"]:
            result["shell"] = True
            result["shell_ms"] = elapsed
        if state.get("transition") and not result["transition_seen"]:
            result["transition_seen"] = True
            result["transition_ms"] = elapsed
            result["transition_text"] = short(state.get("transitionText") or "", 300)
            if result["overlay_shot"] is None:
                result["overlay_shot"] = take_shot(page, outdir, prefix + "-overlay.png", full_page=False)
        if state.get("toast") and not result["toast_seen"]:
            result["toast_seen"] = True
            result["toast_ms"] = elapsed
            result["toast_text"] = short(state.get("toastText") or "", 300)
            if result["overlay_shot"] is None:
                result["overlay_shot"] = take_shot(page, outdir, prefix + "-overlay.png", full_page=False)
        result["overlay_cjk"] = count_cjk((result["transition_text"] or "") + " " + (result["toast_text"] or ""))["total"]
        if state.get("shell") and elapsed > 800:
            break
        try:
            page.wait_for_timeout(100)
        except Exception:
            break
    return result


def run_flow(browser, base: str, lang: str, path: str, tag: str, outdir: Path) -> dict:
    context = new_lang_context(browser, lang)
    page, diag, net = open_page(context, lang)
    diag.view = "flow-" + path
    prefix = f"flow-{path}-{lang}"
    result: dict = {
        "path": path,
        "lang": lang,
        "started_at": now_iso(),
        "warnings": [],
        "shots": {},
        "modal_opened": False,
        "shell": False,
        "transition_seen": False,
        "toast_seen": False,
        "login_responses": [],
        "requests": [],
    }
    try:
        goto_app(page, base, diag)
        ensure_language(page, lang, diag)
        result["modal_opened"] = bool(try_click(page, ["#portal-auth-nav-btn"], timeout_ms=3000))
        wait_visible_any(
            page,
            ["#submit-auth-btn", "#auth-username-input", "#demo-accounts-list .demo-user-card", "#login-modal"],
            6000,
        )
        try:
            page.wait_for_timeout(500)
        except Exception:
            pass
        result["login_modal_visible"] = is_visible(page, "#login-modal")
        result["demo_cards"] = safe_evaluate(page, DEMO_CARDS_JS, [])
        result["register_tab_visible"] = is_visible(page, "#tab-register-btn")

        if path == "credential":
            result["username_filled"] = fill_first(
                page,
                ["#auth-username-input", "#auth-student-id", "input[name='student_id']", "#login-modal input[type='text']"],
                DEMO_STUDENT_ID,
            )
            result["password_filled"] = "left blank (demo account is password-free)"
            t0 = time.perf_counter()
            result["submitted"] = bool(try_click(page, ["#submit-auth-btn", "#auth-submit-btn"], timeout_ms=4000))
            try:
                page.wait_for_timeout(250)
            except Exception:
                pass
            result["shots"]["after_submit"] = take_shot(page, outdir, prefix + "-after-submit.png", full_page=False)
        else:
            clicked = try_click(
                page,
                [
                    f"#demo-accounts-list .demo-user-card[data-student-id='{DEMO_STUDENT_ID}']",
                    "#demo-accounts-list .demo-user-card",
                    f"#portal-demo-accounts .demo-user-card[data-student-id='{DEMO_STUDENT_ID}']",
                ],
                timeout_ms=4000,
            )
            result["demo_card_clicked"] = clicked
            t0 = time.perf_counter()
            try:
                page.wait_for_timeout(250)
            except Exception:
                pass
            result["shots"]["after_submit"] = take_shot(page, outdir, prefix + "-after-card.png", full_page=False)

        result.update(poll_flow(page, outdir, prefix, timeout_ms=8000))
        try:
            page.wait_for_timeout(1200)
        except Exception:
            pass
        result["final_state"] = flow_state(page) or {}
        result["shots"]["after_transition"] = take_shot(page, outdir, prefix + "-after-transition.png", full_page=False)
        result["account"] = read_account(page)
        result["matched"] = account_matches(result.get("account") or {})
        result["login_responses"] = net.responses_for("/api/auth/login")
        result["requests"] = net.since(0)[:40]

        if not result.get("shell"):
            fallback = try_click(page, ["#portal-fast-enter-btn"], timeout_ms=3000)
            fallback_ok = wait_visible(page, "#app-shell", 8000) if fallback else False
            result["fallback_fast_enter"] = {"clicked": bool(fallback), "shell_visible": bool(fallback_ok)}
            if fallback_ok:
                try:
                    page.wait_for_timeout(1000)
                except Exception:
                    pass
                result["shots"]["after_fast_enter"] = take_shot(
                    page, outdir, prefix + "-fast-enter.png", full_page=False
                )
                result["account_after_fallback"] = read_account(page)
    except Exception as exc:  # noqa: BLE001
        result["warnings"].append(short(traceback.format_exc(), 1500))
        diag.add("flow-exception", exc)
    finally:
        result["diagnostics"] = diag.events
        result["finished_at"] = now_iso()
        try:
            context.close()
        except Exception:
            pass
    return result


def safe_evaluate(page, script: str, default):
    try:
        value = page.evaluate(script)
        return value if value is not None else default
    except Exception:
        return default


# ---------------------------------------------------------------------------
# language audit (views + probes)
# ---------------------------------------------------------------------------
def enter_workspace(page, base: str, diag: Diagnostics) -> dict:
    result: dict = {
        "mechanism": None,
        "shell_visible": False,
        "shell_ms": None,
        "warnings": [],
        "demo_cards": safe_evaluate(page, DEMO_CARDS_JS, []),
        "account": {},
        "matched": False,
    }
    t0 = time.perf_counter()
    clicked = None
    for selector in (
        f"#portal-demo-accounts .demo-user-card[data-student-id='{DEMO_STUDENT_ID}']",
        "#portal-demo-accounts .demo-user-card",
        "#portal-fast-enter-btn",
        f"#demo-accounts-list .demo-user-card[data-student-id='{DEMO_STUDENT_ID}']",
    ):
        try:
            locator = page.locator(selector).first
            if not locator.is_visible(timeout=500):
                continue
            locator.click(timeout=4000)
            clicked = selector
            break
        except Exception:
            continue
    if clicked is None:
        # last resort: open the auth modal, demo cards live there too on some builds
        try_click(page, ["#portal-auth-nav-btn"], timeout_ms=3000)
        clicked = try_click(page, ["#demo-accounts-list .demo-user-card", "#portal-demo-accounts .demo-user-card"], timeout_ms=4000)
    result["mechanism"] = clicked or "none"
    visible = wait_visible(page, "#app-shell", 10000)
    result["shell_visible"] = bool(visible)
    if visible:
        result["shell_ms"] = round((time.perf_counter() - t0) * 1000)
        try:
            page.wait_for_timeout(1500)
        except Exception:
            pass
        result["account"] = read_account(page)
        result["matched"] = account_matches(result["account"])
        diag.view = "workspace"
    else:
        diag.add("workspace-entry-failed", "clicked=" + (clicked or "none"))
        result["warnings"].append("workspace entry failed: #app-shell never became visible")
    return result


def probe_report(page, net: NetSink, marker: float, report_record: dict) -> dict:
    data = safe_evaluate(page, REPORT_JS, {"present": False})
    text = data.get("text") or ""
    fixture_tokens = ("18", "14", "77.8")
    fixtures: dict = {}
    for token in fixture_tokens:
        pattern = re.compile(r"(?<![\d.])" + re.escape(token) + r"(?![\d.])")
        matches = list(pattern.finditer(text))
        fixtures[token] = {
            "count": len(matches),
            "contexts": [
                re.sub(r"\s+", " ", text[max(0, m.start() - 45) : m.end() + 45]) for m in matches[:5]
            ],
        }
    lowered = text.lower()
    wording = {
        token: (token in lowered)
        for token in (
            "seed",
            "seed_baseline",
            "telemetry",
            "fixture",
            "not linked",
            "no linked",
            "fabricated",
            "demo panel",
            "account",
            "dashboard",
            "personal records",
        )
    }
    requests_after = net.since(
        marker, ["/api/reports/summary", "/api/reports/trend", "/api/reports/attempts"]
    )
    return {
        "present": bool(data.get("present")),
        "active": bool(data.get("active")),
        "text_chars": data.get("textLen") or len(text),
        "text_file": report_record.get("text_file"),
        "text_preview": short(data.get("textPreview") or text, 2500),
        "fixture_matches": fixtures,
        "fixture_like": any(entry["count"] > 0 for entry in fixtures.values()),
        "wording": wording,
        "seed_telemetry_wording": bool(
            wording.get("seed")
            or wording.get("seed_baseline")
            or wording.get("telemetry")
            or wording.get("fixture")
        ),
        "account_refs": data.get("accountRefs", 0),
        "charts": data.get("charts", 0),
        "tables": data.get("tables", 0),
        "report_nodes": data.get("reportNodes", 0),
        "ids": data.get("ids", []),
        "requests_after_click": requests_after,
        "report_endpoint_counts_session": net.count_paths(
            ["/api/reports/summary", "/api/reports/trend", "/api/reports/attempts"]
        ),
    }


def probe_attempts(page, net: NetSink) -> dict:
    clicked = None
    marker = time.perf_counter()  # set BEFORE the click: the request may fire during the click call
    for selector in (
        ".quiz-option-card",
        "#options-container .quiz-option-card",
        ".option-card",
        "#options-container button",
        "#options-container li",
    ):
        try:
            locator = page.locator(selector).first
            if not locator.is_visible(timeout=600):
                continue
            locator.click(timeout=4000)
            clicked = selector
            break
        except Exception:
            continue
    q_stem = ""
    try:
        q_stem = page.evaluate("() => { const el = document.querySelector('#q-stem'); return el ? (el.innerText || '').trim().slice(0, 300) : ''; }")
    except Exception:
        pass
    try:
        page.wait_for_timeout(2200)
    except Exception:
        pass
    attempts = [rec for rec in net.requests if rec["ts"] >= marker and "/api/reports/attempts" in rec["path"]]
    posts = [
        {"method": rec["method"], "path": rec["path"], "status": rec["status"], "post_data": rec["post_data"]}
        for rec in net.requests
        if rec["ts"] >= marker and rec["method"] == "POST"
    ]
    return {
        "clicked": clicked,
        "q_stem": q_stem,
        "wait_ms": 2200,
        "fired": bool(attempts),
        "count": len(attempts),
        "status": (attempts[0].get("status") if attempts else 0),
        "attempt_requests": [
            {"method": rec["method"], "path": rec["path"], "status": rec["status"], "post_data": rec["post_data"]}
            for rec in attempts
        ],
        "post_requests_after_click": posts[:15],
    }


def probe_workspace_tabs(page, lang: str, tag: str, outdir: Path, diag: Diagnostics, public_profiles: list[dict]) -> dict:
    diag.view = "workspace-tabs"
    info = safe_evaluate(page, TABS_JS, {"exists": False, "tabs": []})
    result: dict = {
        "available": bool(info.get("active") and info.get("tabs")),
        "reason": None,
        "tabs": info.get("tabs") or [],
        "views": {},
        "personal_section": {
            "exists": info.get("exists"),
            "active": info.get("active"),
            "visible": info.get("visible"),
            "courses": info.get("courses"),
        },
        "public_attempt": None,
    }
    if result["available"]:
        for tab in result["tabs"]:
            tab_id = tab.get("id") or ""
            if not tab_id:
                continue
            try:
                page.locator(f'.pw-tabs [data-pw="tab"][data-id="{tab_id}"]').first.click(timeout=4000)
            except Exception:
                continue
            result["views"][tab_id] = capture_view(page, lang, "ws-" + tab_id, tag, outdir, diag, wait_ms=600)
        return result

    # Personal workspace is inactive for the demo account.  Try a read-only
    # public profile (if any exist) to still exercise the tabs DOM.
    if public_profiles:
        for profile in public_profiles[:1]:
            public_id = profile.get("public_id") or profile.get("id")
            if not public_id:
                continue
            attempt: dict = {"public_id": public_id, "opened": False, "courses": 0, "tabs": []}
            try:
                page.goto(f"{outdir_base()}/?public={quote(str(public_id))}", wait_until="domcontentloaded", timeout=10000)
                attempt["opened"] = wait_visible(page, "#view-personal", 8000)
                if attempt["opened"]:
                    try:
                        page.wait_for_timeout(1200)
                    except Exception:
                        pass
                    info = safe_evaluate(page, TABS_JS, {"tabs": []})
                    attempt["courses"] = info.get("courses", 0)
                    if not info.get("tabs") and info.get("courses"):
                        try:
                            page.locator('#view-personal [data-pw="course"], #view-personal .pw-course-card').first.click(timeout=4000)
                            page.wait_for_timeout(1200)
                        except Exception:
                            pass
                        info = safe_evaluate(page, TABS_JS, {"tabs": []})
                    attempt["tabs"] = info.get("tabs") or []
                    if attempt["tabs"]:
                        result["available"] = True
                        result["tabs"] = attempt["tabs"]
                        result["reason"] = "captured through read-only public profile (demo account has no personal workspace)"
                        result["public_attempt"] = attempt
                        for tab in attempt["tabs"]:
                            tab_id = tab.get("id") or ""
                            if not tab_id:
                                continue
                            try:
                                page.locator(f'.pw-tabs [data-pw="tab"][data-id="{tab_id}"]').first.click(timeout=4000)
                            except Exception:
                                continue
                            result["views"][tab_id] = capture_view(page, lang, "ws-" + tab_id, tag, outdir, diag, wait_ms=600)
                        return result
            except Exception as exc:  # noqa: BLE001
                attempt["error"] = short(exc, 300)
            result["public_attempt"] = attempt
            break

    result["reason"] = (
        "personal workspace tabs are not reachable with the demo account: "
        "#view-personal is inactive (demo profiles are not personal profiles) and no open course exists; "
        "tabs render only inside coursePage() for personal/public profiles with a course"
    )
    result["views"]["unavailable"] = capture_view(
        page, lang, "workspace-tabs-unavailable", tag, outdir, diag, wait_ms=300
    )
    return result


def outdir_base() -> str:
    return BASEURL_REF[0] if BASEURL_REF else DEFAULT_BASE


BASEURL_REF: list[str] = []


def run_lang_audit(browser, base: str, lang: str, tag: str, outdir: Path, public_profiles: list[dict]) -> dict:
    context = new_lang_context(browser, lang)
    page, diag, net = open_page(context, lang)
    result: dict = {
        "lang": lang,
        "views": {},
        "warnings": [],
        "workspace_entry": None,
        "report_probe": None,
        "attempts_probe": None,
        "tabs_probe": None,
        "network_summary": None,
        "started_at": now_iso(),
    }
    views = result["views"]
    try:
        goto_app(page, base, diag)
        ensure_language(page, lang, diag)

        views["portal"] = capture_view(page, lang, "portal", tag, outdir, diag, wait_ms=400)

        # auth modal: login tab
        result["auth_open_clicked"] = try_click(page, ["#portal-auth-nav-btn"], timeout_ms=3000)
        wait_visible_any(page, ["#submit-auth-btn", "#auth-username-input", "#login-modal"], 6000)
        try:
            page.wait_for_timeout(500)
        except Exception:
            pass
        views["auth-login"] = capture_view(page, lang, "auth-login", tag, outdir, diag, wait_ms=300)

        # auth modal: register tab
        result["register_clicked"] = try_click(page, ["#tab-register-btn", "#auth-tab-register", "[data-auth-mode='register']"], timeout_ms=3000)
        try:
            page.wait_for_timeout(500)
        except Exception:
            pass
        views["auth-register"] = capture_view(page, lang, "auth-register", tag, outdir, diag, wait_ms=300)

        # back to a clean portal, then enter the demo workspace
        goto_app(page, base, diag)
        entry = enter_workspace(page, base, diag)
        result["workspace_entry"] = entry
        if not entry["shell_visible"]:
            views["workspace-entry-failed"] = capture_view(
                page, lang, "workspace-entry-failed", tag, outdir, diag, wait_ms=300
            )
            result["warnings"].append("skipped workspace views: demo workspace entry failed")
        else:
            views["home"] = capture_view(page, lang, "home", tag, outdir, diag, wait_ms=1200)
            for name in ("quiz", "tutor", "graph"):
                nav = ensure_view(page, name, diag)
                if name == "quiz":
                    try:
                        page.wait_for_timeout(1200)
                    except Exception:
                        pass
                elif name == "graph":
                    try:
                        page.wait_for_timeout(2000)
                    except Exception:
                        pass
                else:
                    try:
                        page.wait_for_timeout(1000)
                    except Exception:
                        pass
                views[name] = capture_view(page, lang, name, tag, outdir, diag, wait_ms=200)
                views[name]["nav"] = nav

            # report view: marker BEFORE the click so network traffic is attributable
            report_marker = time.perf_counter()
            nav = ensure_view(page, "report", diag)
            try:
                page.wait_for_timeout(1200)
            except Exception:
                pass
            views["report"] = capture_view(page, lang, "report", tag, outdir, diag, wait_ms=200)
            views["report"]["nav"] = nav
            result["report_probe"] = probe_report(page, net, report_marker, views["report"])

            # quiz attempt persistence probe (before any navigation away)
            ensure_view(page, "quiz", diag)
            try:
                page.wait_for_timeout(1200)
            except Exception:
                pass
            result["attempts_probe"] = probe_attempts(page, net)

            # personal workspace tabs (best effort; may navigate for public profile)
            result["tabs_probe"] = probe_workspace_tabs(page, lang, tag, outdir, diag, public_profiles)
    except Exception:  # noqa: BLE001
        result["warnings"].append(short(traceback.format_exc(), 2500))
        diag.add("audit-exception", "see warnings")
    finally:
        result["network_summary"] = {
            "total_requests": len(net.requests),
            "report_endpoints": net.count_paths(
                ["/api/reports/summary", "/api/reports/trend", "/api/reports/attempts"]
            ),
            "all_api_requests": sorted({rec["path"] for rec in net.requests if rec["path"].startswith("/api/")})[:60],
            "failed_requests": net.failures[:10],
            "login_responses": net.responses_for("/api/auth/login"),
        }
        result["diagnostics"] = diag.events
        result["finished_at"] = now_iso()
        try:
            context.close()
        except Exception:
            pass
    return result


# ---------------------------------------------------------------------------
# HTTP API probes
# ---------------------------------------------------------------------------
def api_probes(base: str) -> dict:
    probes: dict = {}

    def call(name: str, method: str, path: str, payload=None) -> None:
        url = base + path
        try:
            if method == "GET":
                resp = requests.get(url, timeout=6)
            else:
                resp = requests.post(url, json=payload, timeout=6)
            try:
                data = resp.json()
                body_excerpt = None
            except Exception:
                data = None
                body_excerpt = resp.text[:800]
            probes[name] = {
                "method": method,
                "path": path,
                "status": resp.status_code,
                "json": data,
                "body_excerpt": body_excerpt,
            }
        except Exception as exc:  # noqa: BLE001
            probes[name] = {"method": method, "path": path, "status": None, "error": short(exc, 600)}

    call("health", "GET", "/api/health")
    call("summary_no_account", "GET", "/api/reports/summary")
    call("summary_account_all", "GET", f"/api/reports/summary?account_id={DEMO_STUDENT_ID}&range=all")
    call("trend_no_account", "GET", "/api/reports/trend")
    call("trend_account_all", "GET", f"/api/reports/trend?account_id={DEMO_STUDENT_ID}&range=all")
    call("attempts_post", "POST", "/api/reports/attempts", ATTEMPTS_PAYLOAD)
    call("workspace_public_profiles", "GET", "/api/workspace/public/profiles")

    summary = probes.get("summary_no_account", {}).get("json") or {}
    summary_account = probes.get("summary_account_all", {}).get("json") or {}
    opportunities = {
        "summary_data_source": summary.get("data_source"),
        "summary_attempt_count": summary.get("attempt_count"),
        "summary_accuracy_rate": summary.get("accuracy_rate"),
        "summary_keys": sorted(summary.keys())[:30] if isinstance(summary, dict) else [],
        "account_summary_data_source": summary_account.get("data_source"),
        "account_summary_ignores_params": bool(summary) and summary == summary_account,
        "attempts_status": probes.get("attempts_post", {}).get("status"),
        "attempts_expected_baseline": 404,
        "trend_data_source": (probes.get("trend_no_account", {}).get("json") or {}).get("data_source"),
    }
    public_profiles = probes.get("workspace_public_profiles", {}).get("json") or []
    if isinstance(public_profiles, dict):
        public_profiles = public_profiles.get("profiles") or public_profiles.get("items") or []
    return {"base_url": base, "probes": probes, "derived": opportunities, "public_profiles": public_profiles}


# ---------------------------------------------------------------------------
# summary markdown
# ---------------------------------------------------------------------------
def md_table(headers: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def write_summary(tag: str, outdir: Path, audit: dict) -> Path:
    meta = audit.get("_meta") or {}
    langs = [lang for lang in audit.keys() if not lang.startswith("_")]
    flows = audit.get("_flows") or {}
    api = (audit.get("_probes") or {}).get("api") or {}
    diagnostics = audit.get("_diagnostics") or []

    lines: list[str] = []
    lines.append(f"# StudyGraph UI/EN audit — `{tag}`")
    lines.append("")
    lines.append(f"- Run: {meta.get('started_at')} → {meta.get('finished_at')} ({meta.get('duration_seconds')}s)")
    lines.append(f"- Base URL: {meta.get('base_url')} (server: {meta.get('server', {}).get('mode', '?')})")
    lines.append(f"- Git HEAD: `{meta.get('git_head')}` · dirty entries at start: {meta.get('git_dirty_count')}")
    lines.append(f"- Harness: `scripts/ui_en_audit.py` (write scope: `qa/{tag}/` only)")
    front = meta.get("frontend_snapshot") or {}
    if front.get("frontend/app.js"):
        lines.append(
            f"- Frontend snapshot: app.js {front['frontend/app.js']['size']} B @ {front['frontend/app.js']['mtime']}, "
            f"index.html {front.get('frontend/index.html', {}).get('size')} B"
        )
    changed = meta.get("frontend_changed_during_run") or []
    if changed:
        lines.append(f"- **Files changed while the audit was running (concurrent edits):** {', '.join(changed)}")
    if meta.get("fatal"):
        lines.append("")
        lines.append(f"## FATAL: {meta['fatal']}")
    lines.append("")
    lines.append("## How to re-run")
    lines.append("")
    lines.append("```powershell")
    lines.append(f"python scripts/ui_en_audit.py --tag {tag}")
    lines.append("# the harness starts its own uvicorn on 8320 (or reuses a healthy external one),")
    lines.append("# captures qa/<tag>/, writes qa/<tag>/audit.json + SUMMARY.md, then kills its server")
    lines.append("```")
    lines.append("")

    # 1. EN CJK
    en_views = (audit.get("en") or {})
    lines.append("## 1. Chinese/Japanese text remaining in EN mode")
    lines.append("")
    if en_views:
        rows = []
        for view, rec in en_views.items():
            samples = rec.get("samples") or []
            preview = " · ".join(short(s.get("text", ""), 60) for s in samples[:3]) or "—"
            rows.append([view, rec.get("cjk_count"), rec.get("cjk_ideographs"), preview, rec.get("screenshot")])
        lines.append(md_table(["view", "CJK chars", "ideographs", "sample text", "screenshot"], rows))
    lines.append("")
    total_en = sum(rec.get("cjk_count", 0) for rec in en_views.values())
    offending = [view for view, rec in en_views.items() if rec.get("cjk_count", 0) > 0]
    lines.append(
        f"- EN total CJK: **{total_en}** across {len(en_views)} views; views with CJK: "
        f"{', '.join(offending) if offending else 'none'}"
    )
    lines.append("")

    # 2. ZH sanity
    zh_views = audit.get("zh") or {}
    if zh_views:
        lines.append("## 2. ZH-mode CJK counts (reference / sanity: should be non-zero)")
        lines.append("")
        rows = [[view, rec.get("cjk_count")] for view, rec in zh_views.items()]
        lines.append(md_table(["view", "CJK chars"], rows))
        lines.append("")

    # 3. flows
    lines.append("## 3. Login → workspace transition")
    lines.append("")
    flow_headers = [
        "lang",
        "path",
        "#app-shell",
        "shell ms",
        "#workspace-transition",
        "#app-toast",
        "toast text",
        "account matched",
        "login API",
    ]
    rows = []
    for path in ("credential", "demo_card"):
        for lang in langs:
            flow = (flows.get(path) or {}).get(lang)
            if not flow:
                continue
            rows.append(
                [
                    lang,
                    path,
                    flow.get("shell"),
                    flow.get("shell_ms"),
                    flow.get("transition_seen"),
                    flow.get("toast_seen"),
                    short(flow.get("toast_text", ""), 50) or "—",
                    flow.get("matched"),
                    ", ".join(f"{r.get('path')}={r.get('status')}" for r in (flow.get("login_responses") or [])) or "—",
                ]
            )
    lines.append(md_table(flow_headers, rows) if rows else "_no flow data_")
    lines.append("")
    for path in ("credential", "demo_card"):
        for lang in langs:
            flow = (flows.get(path) or {}).get(lang)
            if not flow:
                continue
            lines.append(
                f"- `{path}`/{lang}: modal={flow.get('login_modal_visible')} "
                f"submitted={flow.get('submitted')} demoCardClicked={flow.get('demo_card_clicked')} "
                f"after-submit portal={flow.get('portal_after')} shell={flow.get('shell')} "
                f"transitionExists={flow.get('transition_exists')} toastExists={flow.get('toast_exists')} "
                f"banner={short(flow.get('banner', ''), 80) or '—'} "
                f"fallbackFastEnter={flow.get('fallback_fast_enter')}"
            )
    lines.append("")
    rows = []
    for lang in langs:
        entry = ((flows.get(lang) or {}).get("workspace_entry")) or {}
        rows.append(
            [
                lang,
                entry.get("mechanism"),
                entry.get("shell_visible"),
                entry.get("shell_ms"),
                entry.get("matched"),
                short((entry.get("account") or {}).get("name", ""), 40) or "—",
            ]
        )
    lines.append("### Workspace entry (portal demo card / fast enter)")
    lines.append("")
    lines.append(md_table(["lang", "mechanism", "#app-shell", "ms", "account matched", "shown name"], rows) if rows else "_no entry data_")
    lines.append("")

    # 4. report
    lines.append("## 4. Report module provenance")
    lines.append("")
    rows = []
    for lang in langs:
        report = ((flows.get(lang) or {}).get("report")) or {}
        fixtures = report.get("fixture_matches") or {}
        fixture_text = ", ".join(f"{token}×{entry.get('count')}" for token, entry in fixtures.items())
        counts = report.get("report_endpoint_counts_session") or {}
        rows.append(
            [
                lang,
                report.get("present"),
                report.get("active"),
                report.get("fixture_like"),
                fixture_text or "none",
                report.get("seed_telemetry_wording"),
                report.get("account_refs"),
                report.get("charts"),
                ", ".join(f"{key.split('/')[-1]}={value}" for key, value in counts.items()),
            ]
        )
    lines.append(
        md_table(
            [
                "lang",
                "view present",
                "active",
                "fixture numbers",
                "18/14/77.8",
                "seed/telemetry wording",
                "account id refs",
                "charts",
                "report API reqs (session)",
            ],
            rows,
        )
        if rows
        else "_no report data_"
    )
    lines.append("")
    for lang in langs:
        report = ((flows.get(lang) or {}).get("report")) or {}
        if report.get("text_preview"):
            lines.append(f"- {lang} report text preview: `{short(report['text_preview'], 260)}`")
    lines.append("")

    # 5. attempts
    lines.append("## 5. Quiz attempt persistence")
    lines.append("")
    rows = []
    for lang in langs:
        attempts = ((flows.get(lang) or {}).get("attempts")) or {}
        rows.append(
            [
                lang,
                attempts.get("clicked"),
                attempts.get("fired"),
                attempts.get("count"),
                attempts.get("status"),
                short(str((attempts.get("attempt_requests") or [{}])[0].get("post_data", "")), 120) or "—",
            ]
        )
    lines.append(md_table(["lang", "option clicked", "POST fired", "count", "status", "payload"], rows) if rows else "_no attempt data_")
    lines.append("")

    # 6. API probes
    lines.append("## 6. Backend API probes")
    lines.append("")
    rows = []
    for name, probe in (api.get("probes") or {}).items():
        data = probe.get("json")
        note = ""
        if isinstance(data, dict) and "data_source" in data:
            note = f"data_source={data.get('data_source')} attempt_count={data.get('attempt_count')}"
        elif isinstance(data, dict):
            note = "keys=" + ",".join(sorted(data.keys())[:8])
        elif data is not None:
            note = short(str(data), 100)
        else:
            note = short(probe.get("body_excerpt") or probe.get("error") or "", 100)
        rows.append([name, f"{probe.get('method')} {probe.get('path')}", probe.get("status"), note])
    lines.append(md_table(["probe", "request", "status", "result"], rows) if rows else "_no API data_")
    lines.append("")
    derived = api.get("derived") or {}
    lines.append(
        "- summary(no account): data_source=`%s`, attempt_count=`%s`, accuracy=`%s`"
        % (derived.get("summary_data_source"), derived.get("summary_attempt_count"), derived.get("summary_accuracy_rate"))
    )
    lines.append(
        "- summary(account_id=50106070&range=all): data_source=`%s`, identical_to_fixture=`%s`"
        % (derived.get("account_summary_data_source"), derived.get("account_summary_ignores_params"))
    )
    lines.append(f"- POST /api/reports/attempts: status=`{derived.get('attempts_status')}` (baseline expects 404, after expects 201)")
    lines.append("")

    # 7. tabs
    lines.append("## 7. Personal workspace tabs (materials/outline/plan/practice/ask)")
    lines.append("")
    for lang in langs:
        tabs = ((flows.get(lang) or {}).get("workspace_tabs")) or {}
        lines.append(
            f"- {lang}: available={tabs.get('available')} tabs={[t.get('id') or t.get('text') for t in (tabs.get('tabs') or [])]}"
            + (f" reason: {tabs.get('reason')}" if tabs.get("reason") else "")
        )
        if tabs.get("views"):
            lines.append("  - screenshots: " + ", ".join(f"`{view}`" for view in tabs["views"].keys()))
    lines.append("")

    # 8. diagnostics
    lines.append("## 8. Console / page errors")
    lines.append("")
    if diagnostics:
        rows = []
        for event in diagnostics[:30]:
            rows.append([event.get("lang"), event.get("view"), event.get("kind"), short(event.get("text", ""), 140)])
        lines.append(md_table(["lang", "view", "kind", "text"], rows))
    else:
        lines.append("_none captured_")
    lines.append("")

    # verdict + checklist
    lines.append("## 9. Verdict and expected state after fixes")
    lines.append("")
    lines.append(f"- EN-mode Chinese chrome: **{'CLEAN' if total_en == 0 else 'FOUND ' + str(total_en) + ' CJK chars'}**"
                 f" ({len(offending)} views affected)")
    cred_broken = []
    for lang in langs:
        flow = (flows.get("credential") or {}).get(lang) or {}
        if not flow.get("shell"):
            cred_broken.append(lang)
    lines.append(
        f"- Credential login → workspace: **{'WORKS' if not cred_broken else 'NO SHELL for ' + ', '.join(cred_broken)}**"
    )
    report_verdicts = []
    for lang in langs:
        rep = ((flows.get(lang) or {}).get("report")) or {}
        if not rep:
            report_verdicts.append(f"{lang}: no report flow")
            continue
        preview_l = (rep.get("text_preview") or "").lower()
        markers = [m for m in ("practice attempts", "accuracy", "study days", "current streak",
                               "daily practice trend", "guest account", "all time", "subject filter")
                   if m in preview_l]
        counts = {k: (v or {}).get("count") for k, v in (rep.get("fixture_matches") or {}).items()}
        if markers:
            kind = "account dashboard present (markers: " + ", ".join(markers[:5]) + ")"
            if "guest account" in preview_l:
                kind += "; shown as GUEST account, not the signed-in demo account"
        elif rep.get("fixture_like"):
            kind = "fixture/seed numbers rendered"
        elif rep.get("seed_telemetry_wording"):
            kind = "seed/telemetry placeholder wording"
        else:
            kind = "static placeholder / other"
        report_verdicts.append(
            f"{lang}: {kind}; fixture counts={counts}; report API reqs="
            + str(rep.get("report_endpoint_counts_session"))
        )
    lines.append("- Report provenance: " + " | ".join(report_verdicts))
    lines.append(
        f"- Attempt POST from quiz click: **{'FIRED' if any(((flows.get(l) or {}).get('attempts') or {}).get('fired') for l in langs) else 'NOT FIRED'}**"
    )
    lines.append("")
    lines.append("Expected after fixes (acceptance checklist):")
    lines.append("")
    lines.append("- [ ] EN mode shows **zero** CJK characters in portal, auth modal (login + register), quiz, tutor, graph, report, workspace.")
    lines.append("- [ ] Credential login with demo id `50106070` shows `#app-shell` without a second click (≈≤2 s) and a visible `#workspace-transition` overlay and/or `#app-toast`.")
    lines.append("- [ ] Demo-account card path shows the same transition into `#app-shell`.")
    lines.append("- [ ] Report view is account-scoped: no fixture numbers `18`/`14`/`77.8`, no `seed_baseline`/telemetry wording, real (possibly empty) account data.")
    lines.append("- [ ] `GET /api/reports/summary?account_id=…&range=all` reflects the account (not byte-identical to the fixture payload).")
    lines.append("- [ ] Clicking a quiz option fires `POST /api/reports/attempts` → 201, and the recorded attempt appears in the report/summary.")
    lines.append("- [ ] ZH toggle still renders Chinese correctly (ZH counts stay non-zero) and the page has no console/page errors.")
    lines.append("")
    lines.append("## Artifacts")
    lines.append("")
    lines.append(f"- `qa/{tag}/audit.json` — machine-readable audit (per-lang views, flows, probes, diagnostics)")
    lines.append(f"- `qa/{tag}/*.png` — full-page screenshots (`<lang>-<view>.png`, `flow-*`)")
    lines.append(f"- `qa/{tag}/text/*.txt` — visible text dumps used for the CJK counts")
    lines.append(f"- `qa/{tag}/server.log` — uvicorn output" if meta.get("server", {}).get("mode") == "managed" else "- server: external (no log)")
    lines.append("")
    summary_path = outdir / "SUMMARY.md"
    summary_path.write_text("\n".join(lines), encoding="utf-8")
    return summary_path


# ---------------------------------------------------------------------------
# environment snapshot
# ---------------------------------------------------------------------------
def run_git(args: list[str]) -> str | None:
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=15,
            encoding="utf-8",
            errors="replace",
        )
        return result.stdout.strip()
    except Exception:
        return None


def frontend_snapshot() -> dict:
    rels = [
        "frontend/app.js",
        "frontend/index.html",
        "frontend/i18n.js",
        "frontend/workspace.js",
        "frontend/style.css",
        "backend/app/routers/reports.py",
        "backend/app/services/report_service.py",
    ]
    out: dict = {}
    for rel in rels:
        path = ROOT / rel
        try:
            stat = path.stat()
            out[rel] = {
                "size": stat.st_size,
                "mtime": datetime.fromtimestamp(stat.st_mtime).astimezone().isoformat(timespec="seconds"),
            }
        except Exception:
            continue
    return out


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Independent UI/EN audit harness for StudyGraph")
    parser.add_argument("--base-url", default=DEFAULT_BASE, help="app base URL (default %(default)s)")
    parser.add_argument("--tag", default=DEFAULT_TAG, help="artifact folder under qa/ (default %(default)s)")
    parser.add_argument(
        "--headless",
        nargs="?",
        const=True,
        default=True,
        type=lambda value: str(value).lower() not in ("0", "false", "no", "off"),
        help="run Chromium headless (default true; pass --headless false for headed)",
    )
    parser.add_argument("--no-server", action="store_true", help="never start uvicorn; require an external healthy server")
    parser.add_argument("--langs", default="en,zh", help="comma-separated languages to audit (default en,zh)")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    tag = args.tag
    outdir = QA_ROOT / tag
    outdir.mkdir(parents=True, exist_ok=True)
    langs = [part.strip() for part in args.langs.split(",") if part.strip()]
    started = datetime.now().astimezone()
    started_perf = time.perf_counter()

    audit: dict = {
        "_meta": {
            "tag": tag,
            "started_at": started.isoformat(timespec="seconds"),
            "base_url": args.base_url,
            "headless": bool(args.headless),
            "langs": langs,
            "python": sys.version.split()[0],
            "git_head": run_git(["rev-parse", "--short", "HEAD"]),
            "git_dirty_count": len([line for line in (run_git(["status", "--porcelain"]) or "").splitlines() if line.strip()]),
            "frontend_snapshot": frontend_snapshot(),
            "server": {},
            "fatal": None,
        },
        "_flows": {},
        "_probes": {},
        "_diagnostics": [],
    }
    for lang in langs:
        audit[lang] = {}

    server_handle: ServerHandle | None = None
    browser = None
    exit_code = 0
    base = args.base_url
    try:
        base, server_handle, server_meta = ensure_server(args.base_url, tag, outdir, args.no_server)
        audit["_meta"]["base_url"] = base
        audit["_meta"]["server"] = server_meta
        BASEURL_REF.clear()
        BASEURL_REF.append(base)

        api = api_probes(base)
        audit["_probes"]["api"] = api
        public_profiles = api.get("public_profiles") or []
        audit["_meta"]["public_profiles_count"] = len(public_profiles)

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                headless=bool(args.headless),
                args=["--disable-dev-shm-usage", "--no-first-run", "--disable-background-networking"],
            )
            try:
                for lang in langs:
                    print(f"[ui-audit] capturing views for lang={lang} ...", flush=True)
                    result = run_lang_audit(browser, base, lang, tag, outdir, public_profiles)
                    audit[lang] = result.pop("views")
                    audit["_flows"][lang] = {
                        "workspace_entry": result.get("workspace_entry"),
                        "report": result.get("report_probe"),
                        "attempts": result.get("attempts_probe"),
                        "workspace_tabs": result.get("tabs_probe"),
                        "network": result.get("network_summary"),
                        "warnings": result.get("warnings"),
                    }
                    audit["_diagnostics"].extend(result.get("diagnostics") or [])
                for path in ("credential", "demo_card"):
                    audit["_flows"].setdefault(path, {})
                    for lang in langs:
                        print(f"[ui-audit] login flow probe path={path} lang={lang} ...", flush=True)
                        flow = run_flow(browser, base, lang, path, tag, outdir)
                        audit["_flows"][path][lang] = flow
                        audit["_diagnostics"].extend(flow.get("diagnostics") or [])
            finally:
                try:
                    browser.close()
                except Exception:
                    pass
                browser = None
    except Exception:  # noqa: BLE001
        exit_code = 2
        audit["_meta"]["fatal"] = short(traceback.format_exc(), 6000)
        print("[ui-audit] FATAL:", audit["_meta"]["fatal"], file=sys.stderr, flush=True)
    finally:
        stop_server(server_handle)
        finished = datetime.now().astimezone()
        audit["_meta"]["finished_at"] = finished.isoformat(timespec="seconds")
        audit["_meta"]["duration_seconds"] = round(time.perf_counter() - started_perf, 1)
        after = frontend_snapshot()
        audit["_meta"]["frontend_snapshot_after"] = after
        audit["_meta"]["frontend_changed_during_run"] = [
            rel
            for rel, info in after.items()
            if (audit["_meta"]["frontend_snapshot"].get(rel) or {}).get("size") != info.get("size")
            or (audit["_meta"]["frontend_snapshot"].get(rel) or {}).get("mtime") != info.get("mtime")
        ]
        audit["_meta"]["server_stopped"] = server_handle is None or port_free(server_handle.port)
        try:
            (outdir / "audit.json").write_text(
                json.dumps(audit, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
            )
        except Exception as exc:  # noqa: BLE001
            print("[ui-audit] failed to write audit.json:", exc, file=sys.stderr)
        try:
            summary_path = write_summary(tag, outdir, audit)
        except Exception as exc:  # noqa: BLE001
            print("[ui-audit] failed to write SUMMARY.md:", exc, file=sys.stderr)
            summary_path = None
        if summary_path:
            print("", flush=True)
            print("[ui-audit] artifacts:", outdir, flush=True)
            print(f"SUMMARY: {summary_path}", flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
