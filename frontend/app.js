const $ = (sel) => document.querySelector(sel);
const LETTERS = ["A", "B", "C", "D"];
let gameId = null;
let selected = null;
let busy = false;

function show(id) {
  for (const s of document.querySelectorAll(".screen")) s.hidden = s.id !== id;
  window.scrollTo(0, 0);
}

function el(tag, props = {}, children = []) {
  const node = Object.assign(document.createElement(tag), props);
  for (const c of [].concat(children)) node.append(c);
  return node;
}

async function api(path, options = {}) {
  const res = await fetch(`/api${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    const detail = Array.isArray(body.detail) ? "Please check the names." : body.detail;
    throw new Error(detail || `Request failed (${res.status})`);
  }
  return body;
}

function setGame(id) {
  gameId = id;
  history.replaceState(null, "", id ? `#game=${id}` : location.pathname);
}

// ---- Start ----
$("#start-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.target;
  const names = ["p0", "p1", "p2"].map((n) => form.elements[n].value.trim());
  $("#start-error").textContent = "";
  try {
    const { game_id } = await api("/games", { method: "POST", body: JSON.stringify({ names }) });
    setGame(game_id);
    await loadGame();
  } catch (err) {
    $("#start-error").textContent = err.message;
  }
});

// ---- Question ----
function renderQuestion(state) {
  const t = state.turn;
  selected = null;
  $("#lock-in").disabled = true;
  $("#q-number").textContent = `Question ${t.number} of ${t.of}`;
  $("#q-player").textContent = `${t.player}, you're up!`;
  $("#q-text").textContent = t.question;

  const box = $("#q-options");
  box.replaceChildren();
  t.options.forEach((text, i) => {
    const btn = el("button", { className: "option", type: "button" }, [
      el("span", { className: "letter", textContent: LETTERS[i] }),
      el("span", { textContent: text }),
    ]);
    btn.setAttribute("aria-pressed", "false");
    btn.addEventListener("click", () => {
      selected = i;
      for (const b of box.children) b.setAttribute("aria-pressed", String(b === btn));
      $("#lock-in").disabled = false;
    });
    box.append(btn);
  });

  $("#progress").replaceChildren(
    ...state.progress.map((p) =>
      el("li", { className: p.name === t.player ? "active" : "" }, [
        el("span", { className: "pname", textContent: p.name }),
        el("span", { className: "dots", textContent: "●".repeat(p.answered) + "○".repeat(p.total - p.answered) }),
      ]),
    ),
  );
  show("question");
}

$("#lock-in").addEventListener("click", async () => {
  if (selected === null || busy) return;
  busy = true;
  $("#lock-in").disabled = true;
  try {
    const state = await api(`/games/${gameId}/answer`, {
      method: "POST",
      body: JSON.stringify({ option: selected }),
    });
    await route(state);
  } catch (err) {
    alert(err.message);
    $("#lock-in").disabled = false;
  } finally {
    busy = false;
  }
});

// ---- Result ----
async function renderResult() {
  const r = await api(`/games/${gameId}/result`);
  const w = r.winners;
  $("#winner").textContent =
    w.length === 1 ? `🏆 ${w[0]} wins!` : `🏆 It's a tie: ${w.join(" & ")}!`;

  $("#scores").replaceChildren(
    ...r.scores.map((s) =>
      el("li", { className: w.includes(s.name) ? "top" : "" }, [
        el("span", { className: "pname", textContent: s.name }),
        el("span", { className: "pts", textContent: `${s.score} pts` }),
      ]),
    ),
  );

  $("#review").replaceChildren(
    ...r.scores.map((s) =>
      el("details", {}, [
        el("summary", { textContent: `${s.name}'s answers` }),
        el(
          "ul",
          {},
          s.review.map((q) =>
            el("li", { className: q.correct ? "right" : "wrong" }, [
              el("p", { className: "rq", textContent: `${q.correct ? "✓" : "✗"} ${q.question}` }),
              el("p", {
                textContent: q.correct
                  ? `${q.chosen} (+${q.points})`
                  : `Said: ${q.chosen} · Correct: ${q.correct_answer} (worth ${q.worth})`,
              }),
              q.note ? el("p", { className: "note", textContent: q.note }) : "",
            ]),
          ),
        ),
      ]),
    ),
  );
  show("result");
}

$("#new-game").addEventListener("click", () => {
  setGame(null);
  $("#start-form").reset();
  show("start");
});

// ---- Routing ----
async function route(state) {
  if (state.status === "finished") return renderResult();
  renderQuestion(state);
}

async function loadGame() {
  route(await api(`/games/${gameId}`));
}

(async function init() {
  const m = location.hash.match(/game=(\d+)/);
  if (m) {
    setGame(Number(m[1]));
    try {
      await loadGame();
      return;
    } catch {
      setGame(null);
    }
  }
  show("start");
})();
