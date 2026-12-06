/* Run with: node --test tests/frontend_requests.test.cjs (no npm dependencies). */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { test } = require("node:test");

const source = fs.readFileSync(
  process.env.SMARTSTUDY_APP_JS || path.join(__dirname, "../frontend/app.js"), "utf8"
);

class Element {
  constructor() {
    this.style = {};
    this.dataset = {};
    this.attributes = {};
    this.children = [];
    this.textContent = "";
    this.classes = new Set();
    this.classList = {
      add: name => this.classes.add(name),
      remove: name => this.classes.delete(name),
      toggle: (name, enabled) => enabled ? this.classes.add(name) : this.classes.delete(name)
    };
  }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  getAttribute(name) { return name in this.attributes ? this.attributes[name] : null; }
  set innerHTML(value) { this.html = value; this.children = []; }
  get innerHTML() { return this.html || ""; }
  appendChild(child) { this.children.push(child); }
  append(child) { this.children.push(child); }
  prepend(child) { this.children.unshift(child); }
  after() {}
  replaceChildren() { this.children = []; }
  focus() {}
  addEventListener(name, listener) { (this.listeners ||= {})[name] = listener; }
  click() { return this.listeners?.click?.({ target: this }); }
}

function setup(saved = { smartstudy_lang: "zh" }) {
  const elements = new Map();
  const element = id => {
    if (!elements.has(id)) elements.set(id, new Element());
    return elements.get(id);
  };
  const pending = [];
  const storage = new Map(Object.entries(saved));
  const session = new Map();
  const timers = new Map();
  let nextTimer = 0;
  const context = vm.createContext({
    console: { log() {}, warn() {} },
    AbortController, Event,
    sessionStorage: { getItem: key => session.get(key) || null, setItem: (key, value) => session.set(key, value), removeItem: key => session.delete(key) },
    localStorage: { getItem: key => storage.get(key) || null, setItem: (key, value) => storage.set(key, value), removeItem: key => storage.delete(key) },
    window: { location: { origin: "http://localhost", protocol: "http:" }, addEventListener() {} },
    document: {
      documentElement: element("html"),
      addEventListener() {},
      dispatchEvent() {},
      getElementById: element,
      createElement: () => new Element(),
      querySelector: element,
      body: element("body"),
      querySelectorAll: selector => selector === ".quiz-option-card"
        ? element("options-container").children : []
    },
    setTimeout: callback => { timers.set(++nextTimer, callback); return nextTimer; },
    clearTimeout: id => timers.delete(id),
    // Deliberately allow late results after cancellation to exercise the guard too.
    fetch: (url, options = {}) => new Promise((resolve, reject) => {
      pending.push({ url, options, signal: options.signal, resolve, reject });
    })
  });
  const run = code => vm.runInContext(code, context);
  vm.runInContext(fs.readFileSync(path.join(__dirname, "../frontend/i18n.js"), "utf8"), context);
  vm.runInContext(source, context);
  run('state.currentSubject = "se"; loadQuestion();');
  return {
    run, element, pending, timers,
    answer: () => run(`handleSelectOption(
      getCurrentQuestion().options.find(option => option.isCorrect),
      document.getElementById("options-container").children.find(card =>
        card.dataset.key === getCurrentQuestion().options.find(option => option.isCorrect).key),
      getCurrentQuestion())`),
    expire: () => { for (const callback of [...timers.values()]) callback(); }
  };
}

function respond(request, body) {
  request.resolve({ ok: true, json: async () => body });
}

test("a legacy custom name sharing a demo ID opens personal recovery", () => {
  const h = setup();
  h.run(`window.PersonalWorkspace = { profiles: () => [], activate: profile => { window.activated = profile; } };
    applyStudentProfile({ id: "50106070", name: "Henry", role: "BSc BMIS · 学生档案", avatar: "H" });`);
  assert.equal(h.run("state.currentUser.name"), "Henry");
  assert.equal(h.run("window.activated.workspace_type"), "personal");
  assert.equal(h.run("window.activated.needs_reauthentication"), true);
});

test("legacy restoration reuses a saved personal profile instead of a demo ID", () => {
  const h = setup();
  h.run(`window.PersonalWorkspace = {
    profiles: () => [{ id: "STU-personal", name: "Henry", is_demo: false, workspace_type: "personal" }],
    activate: profile => { window.activated = profile; }
  }; applyStudentProfile({ id: "50106070", name: "Henry", avatar: "H" });`);
  assert.equal(h.run("window.activated.id"), "STU-personal");
  assert.equal(h.run("window.activated.needs_reauthentication"), undefined);
});

test("the single Wu sample normalizes across both languages", () => {
  const h = setup();
  const profiles = h.run("Object.values(DEMO_STUDENTS_CONFIG).flat().map(resolveStudentProfile)");
  assert.equal(profiles.length, 2);
  assert.equal(profiles.some(profile => profile.needs_reauthentication), false);
});

test("new authenticated profiles keep their identity and workspace flags", () => {
  const h = setup();
  h.run(`window.PersonalWorkspace = { activate: profile => { window.activated = profile; } };
    applyStudentProfile({ id: "STU-personal", name: "Henry", major: "BMIS", role: "BMIS",
      is_demo: false, workspace_type: "personal", avatar: "H" });`);
  assert.equal(h.run("window.activated.id"), "STU-personal");
  assert.equal(h.run("window.activated.major"), "BMIS");
  assert.equal(h.run("window.activated.needs_reauthentication"), undefined);
});

test("legacy custom identity renders recovery with no request for the shared demo ID", () => {
  const h = setup();
  h.run(fs.readFileSync(path.join(__dirname, "../frontend/workspace.js"), "utf8"));
  h.run('applyStudentProfile({id:"50106070",name:"Henry",role:"学生档案",avatar:"H"})');
  assert.equal(h.element("body").classes.has("is-personal"), true);
  assert.match(h.element("view-personal").innerHTML, /Henry，请恢复你的个人档案/);
  assert.match(h.element("view-personal").innerHTML, /登录并恢复个人空间/);
  assert.equal(h.pending.length, 0);
});

test("remembering a login response routes a new profile to the blank personal dashboard", async () => {
  const h = setup();
  h.run(fs.readFileSync(path.join(__dirname, "../frontend/workspace.js"), "utf8"));
  h.run(`window.PersonalWorkspace.remember({session_token:"valid-session",user:{
    id:"STU-new",name:"New Student",role:"Computer Science",major:"Computer Science",
    avatar:"N",is_demo:false,workspace_type:"personal"}});
    applyStudentProfile(window.PersonalWorkspace.profiles()[0]);`);
  assert.equal(h.pending.length, 1);
  assert.equal(h.pending[0].url, "http://localhost/api/workspace");
  respond(h.pending[0], { courses: [] });
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(h.element("body").classes.has("is-personal"), true);
  assert.match(h.element("view-personal").innerHTML, /New Student，从第一门课程开始/);
  assert.match(h.element("view-personal").innerHTML, /添加第一门课程/);
  assert.doesNotMatch(h.element("view-personal").innerHTML, /恢复你的个人档案/);
});

test("switching questions discards a diagnosis that arrives after cancellation", async () => {
  const h = setup();
  const answer = h.answer();
  h.run("state.currentQIndex = 1; loadQuestion();");
  const stem = h.element("q-stem").textContent;
  respond(h.pending[0], { is_correct: true });
  await answer;
  assert.equal(h.pending[0].signal?.aborted, true);
  assert.equal(h.element("q-stem").textContent, stem);
  assert.equal(h.element("diagnostic-drawer").style.display, "none");
  assert.equal(h.element("diagnostic-drawer").innerHTML, "");
});

test("resetting the same question discards an old failed request without fallback", async () => {
  const h = setup();
  const answer = h.answer();
  h.run("loadQuestion();");
  h.pending[0].reject(new Error("old network failure"));
  await answer;
  assert.equal(h.element("diagnostic-drawer").innerHTML, "");
  assert.equal(h.run("state.hasAnswered"), false);
});

test("switching during response body parsing also discards stale diagnosis", async () => {
  const h = setup();
  let release;
  const body = new Promise(resolve => { release = resolve; });
  const answer = h.answer();
  h.pending[0].resolve({ ok: true, json: () => body });
  await Promise.resolve();
  h.run("loadQuestion();");
  release({ is_correct: true });
  await answer;
  assert.equal(h.element("diagnostic-drawer").innerHTML, "");
});

test("normal diagnosis updates once despite duplicate clicks and clears timeout", async () => {
  const h = setup();
  const answer = h.answer();
  await h.answer();
  assert.equal(h.pending.length, 1);
  respond(h.pending[0], { is_correct: true, socratic_guidance: "Normal answer" });
  await answer;
  assert.match(h.element("diagnostic-drawer").innerHTML, /Normal answer/);
  assert.equal(h.run("state.stats"), undefined);
  assert.equal(h.run("state.radar"), undefined);
  assert.equal(h.timers.size, 0);
});

test("diagnosis timeout uses local feedback and reset permits another attempt", async () => {
  const h = setup();
  const answer = h.answer();
  h.pending[0].signal?.addEventListener("abort", () =>
    h.pending[0].reject(new Error("timeout")));
  h.expire();
  assert.equal(h.pending[0].signal?.aborted, true);
  await answer;
  assert.equal(h.element("diagnostic-drawer").className, "diagnostic-drawer success");
  assert.match(h.element("diagnostic-drawer").innerHTML, /离线/);
  h.run("loadQuestion();");
  const retry = h.answer();
  respond(h.pending[1], { is_correct: true });
  await retry;
  assert.equal(h.timers.size, 0);
});

test("report notice does not fetch fixture statistics and survives language changes", () => {
  const h = setup();
  for (const lang of ["zh", "en", "zh"]) {
    h.run(`state.lang = window.SiteI18n.setLanguage("${lang}"); renderReportNotice();`);
    assert.match(h.element("report-provenance-text").textContent,
      lang === "zh" ? /尚未关联个人学习记录/ : /no linked personal learning records/);
    assert.doesNotMatch(h.element("report-provenance-text").textContent, /86\.5|77\.8|18 题/);
  }
  assert.equal(h.pending.length, 0);
});

test("question navigation does not claim an unrecorded daily practice total", () => {
  const h = setup();
  for (const lang of ["zh", "en"]) {
    h.run(`state.lang = "${lang}"; loadQuestion();`);
    assert.doesNotMatch(h.element("q-counter").textContent, /今日已练|Practiced Today/i);
  }
});

test('saved endpoint and model restore independently of an API key', () => {
  const h = setup({ smartstudy_apiurl: 'https://my-provider.example/v1', smartstudy_model: 'my-model' });
  assert.equal(h.run('state.apiConfig.apiKey'), '');
  assert.equal(h.run('state.apiConfig.apiUrl'), 'https://my-provider.example/v1');
  assert.equal(h.run('state.apiConfig.model'), 'my-model');
  const fresh = setup();
  assert.equal(fresh.run('state.apiConfig.apiUrl'), '');
  assert.equal(fresh.run('state.apiConfig.model'), '');
});

test('changing compatible provider preserves the key endpoint and model as one configuration', () => {
  const h = setup({ smartstudy_apikey: 'own-key', smartstudy_apiurl: 'https://gateway.example/v1', smartstudy_model: 'own-model' });
  h.run('initApiModal()');
  for (const provider of ['openai', 'dashscope', 'gemini', 'mock', 'openai']) {
    h.element('api-provider-select').value = provider;
    h.element('api-provider-select').listeners.change();
    assert.equal(h.element('api-key-input').value, 'own-key');
    assert.equal(h.element('api-url-input').value, 'https://gateway.example/v1');
    assert.equal(h.element('api-model-input').value, 'own-model');
  }
  h.element('save-api-btn').click();
  assert.equal(h.run('state.apiConfig.apiUrl'), 'https://gateway.example/v1');
});

test('connection testing refuses incomplete endpoint/model without sending the key', async () => {
  const h = setup({ smartstudy_apikey: 'own-key' });
  h.run('initApiModal()');
  await h.element('test-api-btn').click();
  assert.equal(h.pending.length, 0);
  assert.match(h.element('api-test-feedback').textContent, /HTTPS endpoint and model name/);
});

for (const endpoint of ['https://quanzil.com/v1', 'https://quanzil.com/v1/', ' https://quanzil.com/v1/chat/completions/ ']) {
  test(`compatible connection test handles address ${endpoint}`, async () => {
    const h = setup({ smartstudy_apikey: 'test-key', smartstudy_apiurl: endpoint, smartstudy_model: 'service-model' });
    h.run('initApiModal()');
    const testing = h.element('test-api-btn').click();
    assert.equal(h.pending.length, 1);
    assert.equal(h.pending[0].url, 'https://quanzil.com/v1/chat/completions');
    respond(h.pending[0], { choices: [{ message: { content: 'pong' } }] });
    await testing;
    assert.match(h.element('api-test-feedback').textContent, /Connection successful/);
  });
}

test('connection test rejects a website or non-chat response with HTTP 200', async () => {
  const h = setup({ smartstudy_apikey: 'test-key', smartstudy_apiurl: 'https://quanzil.com/v1/chat/completions', smartstudy_model: 'service-model' });
  h.run('initApiModal()');
  const testing = h.element('test-api-btn').click();
  respond(h.pending[0], { website: 'welcome' });
  await testing;
  assert.match(h.element('api-test-feedback').textContent, /without a standard chat response/);
  assert.equal(h.element('api-test-feedback').className, 'api-status-banner error');
});

test('personal connection test passes full endpoint to local backend unchanged', async () => {
  const h = setup({ smartstudy_apikey: 'test-key', smartstudy_apiurl: 'https://quanzil.com/v1/chat/completions', smartstudy_model: 'service-model' });
  h.run('state.currentUser = {id: "student", is_demo: false}; initApiModal()');
  const testing = h.element('test-api-btn').click();
  assert.equal(h.pending[0].url, 'http://localhost/api/workspace/model/test');
  const payload = JSON.parse(h.pending[0].options.body);
  assert.equal(payload.model_config_override.api_url, 'https://quanzil.com/v1/chat/completions');
  respond(h.pending[0], { connected: true, message: 'The model connection works through the backend. You can generate study notes.' });
  await testing;
  assert.equal(h.element('api-test-feedback').textContent, 'The model connection works through the backend. You can generate study notes.');
});

test("default initial locale without saved storage prefers English and StudyGraph branding", () => {
  const h = setup({});
  assert.equal(h.run("window.SiteI18n.language"), "en");
  assert.equal(h.run("window.SiteI18n.t('site.brand')"), "StudyGraph");
});

test("legacy key migrates to tab session and no persistent key remains", () => {
  const h = setup({ smartstudy_lang: "zh", smartstudy_apikey: 'test-only-key', smartstudy_apiurl: 'https://llm.example/v1', smartstudy_model: 'test' });
  assert.equal(h.run('state.apiConfig.apiKey'), 'test-only-key');
  assert.equal(h.run('sessionStorage.getItem("smartstudy_apikey")'), 'test-only-key');
  assert.equal(h.run('localStorage.getItem("smartstudy_apikey")'), null);
  h.run('initApiModal()');
  h.element('api-key-input').value = 'new-test-only-key';
  h.element('save-api-btn').click();
  assert.equal(h.run('sessionStorage.getItem("smartstudy_apikey")'), 'new-test-only-key');
  assert.equal(h.run('localStorage.getItem("smartstudy_apikey")'), null);
  h.element('cancel-api-btn').click();
  assert.equal(h.element('api-key-input').value, '');
});

test('chat treats pasted HTML and model tags as inert text', () => {
  const h = setup();
  h.run('appendChatMessage("user", "<img src=x onerror=alert(1)>")');
  const user = h.element('chat-msgs-container').children.at(-1);
  assert.match(user.innerHTML, /&lt;img/);
  assert.doesNotMatch(user.innerHTML, /<img/);
  h.run('appendChatMessage("tutor", "Safe explanation", "<script>alert(1)</script>")');
  const tutor = h.element('chat-msgs-container').children.at(-1);
  assert.match(tutor.innerHTML, /&lt;script&gt;/);
  assert.doesNotMatch(tutor.innerHTML, /<script>/);
});

test("comparison feedback is bilingual for every answer without changing the selected mode or answer", () => {
  const h = setup();
  h.element("sandbox-feedback-box").querySelector = () => null;
  for (const mode of ["traditional", "smartstudy"]) {
    for (const answer of ["A", "B", "C"]) {
      h.run(`SANDBOX_STATE.mode = "${mode}"; SANDBOX_STATE.selectedOption = "${answer}";
        window.SiteI18n.setLanguage("en"); renderSandboxFeedback();`);
      const english = h.element("sandbox-feedback-box").innerHTML.replace(/<!--.*?-->/gs, "");
      assert.doesNotMatch(english, /\p{Script=Han}|sandbox\.[ABC]\./u);
      assert.match(english, mode === "smartstudy" ? /Sample feedback steps/ : /Traditional mode/);
      h.run('window.SiteI18n.setLanguage("zh"); renderSandboxFeedback();');
      assert.match(h.element("sandbox-feedback-box").innerHTML, /[\u4e00-\u9fff]/u);
      assert.equal(h.run("SANDBOX_STATE.selectedOption"), answer);
      assert.equal(h.run("SANDBOX_STATE.mode"), mode);
    }
  }
});

test("theme-init.js and app.js default unset theme preference to dark and honour saved light", () => {
  const storage = new Map();
  let attrTheme = null;
  const bootContext = vm.createContext({
    localStorage: {
      getItem: key => (storage.has(key) ? storage.get(key) : null),
      setItem: (key, value) => storage.set(key, String(value))
    },
    document: {
      documentElement: {
        setAttribute: (name, value) => { if (name === "data-theme") attrTheme = String(value); },
        getAttribute: name => (name === "data-theme" ? attrTheme : null)
      }
    }
  });
  vm.runInContext(fs.readFileSync(path.join(__dirname, "../frontend/theme-init.js"), "utf8"), bootContext);
  assert.equal(storage.get("smartstudy_theme"), "dark");
  assert.equal(attrTheme, "dark");

  const defaultApp = setup({ smartstudy_lang: "en" });
  defaultApp.run("initTheme()");
  assert.equal(defaultApp.run("state.theme"), "dark");
  assert.equal(defaultApp.element("html").getAttribute("data-theme"), "dark");
  assert.equal(defaultApp.element("icon-sun").style.display, "block");
  assert.equal(defaultApp.element("icon-moon").style.display, "none");

  const lightApp = setup({ smartstudy_lang: "en", smartstudy_theme: "light" });
  lightApp.run("initTheme()");
  assert.equal(lightApp.run("state.theme"), "light");
  assert.equal(lightApp.element("html").getAttribute("data-theme"), "light");
  assert.equal(lightApp.element("icon-sun").style.display, "none");
  assert.equal(lightApp.element("icon-moon").style.display, "block");
});

test("toggling between dark and light theme updates DOM and storage while preserving quiz state", () => {
  const h = setup({ smartstudy_lang: "en" });
  h.run('state.currentSubject = "law"; state.currentQIndex = 0; loadQuestion(); state.hasAnswered = true; initTheme();');
  const activeStem = h.element("q-stem").textContent;
  assert.ok(activeStem.length > 0);
  assert.equal(h.run("state.theme"), "dark");
  assert.equal(h.element("html").getAttribute("data-theme"), "dark");

  h.element("theme-toggle-btn").click();
  assert.equal(h.run("state.theme"), "light");
  assert.equal(h.element("html").getAttribute("data-theme"), "light");
  assert.equal(h.run('localStorage.getItem("smartstudy_theme")'), "light");
  assert.equal(h.element("icon-sun").style.display, "none");
  assert.equal(h.element("icon-moon").style.display, "block");
  assert.equal(h.run("state.currentSubject"), "law");
  assert.equal(h.run("state.currentQIndex"), 0);
  assert.equal(h.run("state.hasAnswered"), true);
  assert.equal(h.element("q-stem").textContent, activeStem);

  h.element("theme-toggle-btn").click();
  assert.equal(h.run("state.theme"), "dark");
  assert.equal(h.element("html").getAttribute("data-theme"), "dark");
  assert.equal(h.run('localStorage.getItem("smartstudy_theme")'), "dark");
  assert.equal(h.element("icon-sun").style.display, "block");
  assert.equal(h.element("icon-moon").style.display, "none");
  assert.equal(h.run("state.currentSubject"), "law");
  assert.equal(h.run("state.currentQIndex"), 0);
  assert.equal(h.run("state.hasAnswered"), true);
  assert.equal(h.element("q-stem").textContent, activeStem);
});

test("signed-in quiz answers record learning attempts while guest answers stay local", async () => {
  const h = setup({ smartstudy_lang: "en" });
  const guestAnswer = h.answer();
  assert.equal(h.pending.length, 1);
  respond(h.pending[0], { is_correct: true });
  await guestAnswer;
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(h.pending.length, 1);

  h.run(`state.currentUser = { id: "STU-101", name: "Alice", is_demo: false, workspace_type: "personal" };
    localStorage.setItem("smartstudy_personal_sessions", JSON.stringify({ "STU-101": "tok-101" }));
    loadQuestion();`);
  const signedAnswer = h.answer();
  assert.equal(h.pending.length, 2);
  respond(h.pending[1], { is_correct: true });
  await signedAnswer;
  await new Promise(resolve => setImmediate(resolve));

  assert.equal(h.pending.length, 3);
  const req = h.pending[2];
  assert.equal(req.url, "http://localhost/api/reports/attempts");
  assert.equal(req.options.method, "POST");
  assert.equal(req.options.headers.Authorization, "Bearer tok-101");
  const body = JSON.parse(req.options.body);
  assert.equal(body.accountId, "STU-101");
  assert.equal(body.subject, "se");
  assert.equal(body.correct, true);
  assert.equal(body.source, "quiz");
  assert.equal(body.lang, "en");
});

test("switching accounts clears stale report metrics and isolates Learning Status data", async () => {
  const h = setup({ smartstudy_lang: "en" });
  h.run(`state.currentUser = { id: "50106070", name: "Wu Yuxuan", is_demo: true, subject: "se" };
    state.activeTab = "report";
    renderReportDashboard({ force: true });`);
  assert.equal(h.pending.length, 2);
  respond(h.pending[0], {
    data_source: "account_records",
    attempt_count: 5,
    correct_count: 4,
    accuracy_rate: 80.0,
    study_days: 2,
    subjects: [{ subject: "se", attempt_count: 5, correct_count: 4, accuracy_rate: 80.0 }],
    recent_attempts: [{ id: 1, item_id: "se_q1", subject: "se", correct: true, source: "quiz", created_at: "2026-12-06T03:00:00+00:00" }]
  });
  respond(h.pending[1], {
    points: [{ date: new Date().toISOString().slice(0, 10), attempts: 5, correct_count: 4, accuracy_rate: 80.0 }]
  });
  await new Promise(resolve => setImmediate(resolve));

  assert.equal(h.element("report-kpi-attempts").textContent, "5");
  assert.equal(h.element("report-kpi-accuracy").textContent, "80%");
  assert.equal(h.element("report-root").getAttribute("data-report-state"), "ready");

  h.run(`state.activeTab = "home";
    applyStudentProfile({ id: "STU-202", name: "Bob", role: "Computer Science", major: "Computer Science", is_demo: false, workspace_type: "personal" });`);
  assert.equal(h.element("report-kpi-attempts").textContent, "0");
  assert.equal(h.element("report-kpi-accuracy").textContent, "0%");
  assert.equal(h.element("report-account-name").textContent, "Bob");
  assert.equal(h.pending.length, 2);

  h.run(`state.activeTab = "report"; renderReportDashboard({ force: true });`);
  assert.equal(h.pending.length, 4);
  respond(h.pending[2], { data_source: "no_records", attempt_count: 0, correct_count: 0, accuracy_rate: 0.0, study_days: 0, subjects: [], recent_attempts: [] });
  respond(h.pending[3], { points: [] });
  await new Promise(resolve => setImmediate(resolve));

  assert.equal(h.element("report-root").getAttribute("data-report-state"), "empty");
  assert.equal(h.element("report-kpi-attempts").textContent, "0");
});

test("portal sign-in transition reveals workspace shell, overlay and toast cleanly", () => {
  const h = setup({ smartstudy_lang: "en" });
  h.run(`initAuthPortal();
    enterWorkspaceFor({ id: "50106070", name: "Wu Yuxuan", role: "Sample · Group Leader", is_demo: true, subject: "se", portal_sample_login: true }, { toast: true });`);
  assert.equal(h.element("portal-landing").style.display, "none");
  assert.equal(h.element("app-shell").style.display, "flex");
  assert.equal(h.element("workspace-transition").classes.has("is-active"), true);
  assert.equal(h.element("app-toast").classes.has("is-visible"), true);
  assert.match(h.element("app-toast").textContent, /Signed in as Wu Yuxuan/);
  assert.equal(h.element("current-user-name").textContent, "Wu Yuxuan");

  let prevented = false;
  h.element("auth-username-input").value = "";
  h.element("auth-form").listeners.submit({ preventDefault() { prevented = true; } });
  assert.equal(prevented, true);
  assert.equal(h.element("auth-feedback-banner").style.display, "block");
});
