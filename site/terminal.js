const $ = (selector) => document.querySelector(selector);
function el(tag, text = "", cls = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = cls;
  return node;
}
const pc = (x) => Math.round(x * 100) + "%";
const pct = (x) => (x == null ? "—" : (x * 100).toFixed(1) + "%");
const signed = (x, d = 1) => (x > 0 ? "+" : "") + x.toFixed(d);
function link(title, url) {
  const a = el("a", title);
  a.href = url;
  return a;
}
function field(title, value, cls = "") {
  const box = el("div", "", cls);
  box.append(el("small", title), el("b", value));
  return box;
}
function market(s) {
  const fresh = s.metrics.filter((m) => m.status === "observed").length;
  $("#coverage").textContent =
    fresh + " / " + s.metrics.length + " fresh at build";
  if (fresh < s.metrics.length) $("#coverage").classList.add("warn");
  $("#status").textContent =
    "Collected " +
    s.retrieved_at.slice(0, 16).replace("T", " ") +
    " UTC · Dates below refer to each observation.";
  for (const m of s.metrics) {
    const card = el("article", "", "metric");
    const unit =
      m.unit === "%"
        ? "%"
        : m.unit === "points" || m.unit === "index"
          ? ""
          : " " + m.unit;
    const price =
      m.value == null
        ? "NA"
        : m.series === "WRESBAL"
          ? "$" + (m.value / 1e6).toFixed(3) + "T"
          : m.value.toLocaleString("en-US", { maximumFractionDigits: 3 }) +
            unit;
    card.append(
      el("small", m.name),
      el("div", price, "value"),
      el(
        "small",
        (m.date || "No date") + " · " + m.status,
        m.status === "observed" ? "" : "warn",
      ),
      link(
        m.source || "Reference series",
        m.source_url ||
          "https://fred.stlouisfed.org/series/" + encodeURIComponent(m.series),
      ),
    );
    if (m.rights) card.append(el("small", m.rights, "rights"));
    $("#metrics").append(card);
  }
}
function research(rows) {
  if (!rows?.length) return;
  const filters = $("#filters");
  filters.hidden = false;
  function render(track) {
    for (const b of filters.children)
      b.setAttribute("aria-pressed", String(b.dataset.track === track));
    $("#suppliers").replaceChildren();
    for (const r of rows) {
      if (track !== "all" && track !== r.track) continue;
      const card = el("article", "", "supplier"),
        head = el("div", "", "heading");
      head.append(
        link(r.entity, r.source_url),
        el("small", r.months + "M to " + r.period_end),
      );
      card.append(
        head,
        el(
          "div",
          r.cash.toLocaleString("en-US", { maximumFractionDigits: 1 }) +
            "M USD",
          "value",
        ),
        el(
          "small",
          r.margin.toFixed(1) + "% margin · " + signed(r.change_pp) + " pp YoY",
          r.margin < 0 ? "warn" : "",
        ),
        el("p", r.next_test),
      );
      $("#suppliers").append(card);
    }
  }
  for (const b of filters.children) b.onclick = () => render(b.dataset.track);
  render("all");
}
function scenarios(data, recent) {
  if (!data?.length) return;
  const select = $("#scenario");
  data.forEach((s, i) =>
    select.add(
      new Option((i ? "Scenario · " : "Proxy · ") + pct(s.drawdown), i),
    ),
  );
  function render() {
    const box = $("#scenarioRows");
    box.replaceChildren();
    const group = $("#era").value === "recent" ? recent : data;
    for (const r of group[select.selectedIndex].rows) {
      const line = el("div", "", "riskrow");
      line.append(field("Barrier", "−" + pc(r.threshold)));
      if (r.breached) line.append(el("span", "Already reached", "breach warn"));
      else {
        const matched = field("Similar starts", pct(r.matched), "rate");
        if (r.matched != null) {
          const rail = el("span", "", "rail"),
            bar = el("i");
          bar.style.width = r.matched * 100 + "%";
          rail.append(bar);
          matched.append(rail);
        }
        line.append(
          field("Further loss", pct(r.further_loss)),
          field("All eligible", pct(r.base)),
          matched,
          field("Hits / matches", r.hits + " / " + r.matches, "count"),
        );
      }
      box.append(line);
    }
  }
  if (recent?.length === data.length) {
    $("#eraLabel").hidden = false;
    $("#era").onchange = render;
  }
  select.onchange = render;
  render();
  $("#explorer").hidden = false;
}
function model(results) {
  for (const r of [results?.full, results?.since_2000]) {
    if (!r) continue;
    const line = el("div", "", "score"),
      interval = r.interval_90?.map((v) => signed(v, 5)).join(" to ");
    line.append(
      field(
        r.origins + " origins",
        r.first.slice(0, 4) + "–" + r.last.slice(0, 4),
      ),
      field("V0 floored", r.reference.toFixed(5)),
      field("Rebased", r.rebased.toFixed(5)),
      field(
        "Gap · 90% interval",
        signed(r.gap, 5) + " · " + (interval || "NA"),
      ),
    );
    $("#scores").append(line);
    $("#model").hidden = false;
  }
}
function risk(d) {
  const note = $("#ddnote");
  note.replaceChildren(
    (d.cached ? "Cached · " : "") +
      d.as_of +
      " · " +
      pct(d.current_drawdown) +
      " below the trailing 252-session high. ",
    link("Kenneth French US market proxy", d.source_url),
    " · Total return, published with a lag. Historical frequencies only.",
  );
  $("#sample").textContent =
    "The charts use the proxy’s starting depth regardless of scenario selection. " +
    d.labelled_observations +
    " dates sampled 21 sessions apart, including " +
    d.conditional_sample_count +
    " similar starts. Data span " +
    d.window.join(" to ") +
    ". Each window ends 252 sessions after its start. About " +
    Math.round(d.approx_independent_windows) +
    " non-overlapping windows.";
  $("#historical").hidden = false;
  scenarios(d.scenarios, d.scenarios_since_2000);
  model(d.crps);
  const interval = (x) => (x ? x.map(pct).join("–") : "—");
  for (const b of d.barriers) {
    const row = el("tr");
    for (const v of [
      "−" + pc(b.threshold),
      pct(b.frequency),
      interval(b.interval_90),
      pct(b.conditional_frequency),
      interval(b.conditional_interval_90),
    ])
      row.append(el("td", v));
    $("#barriers").append(row);
  }
  function draw() {
    for (const [fn, key] of [
      [drawChart, "barriers"],
      [drawCurve, "exceedance"],
      [drawDist, "distribution"],
    ])
      if (d[key]) fn(d);
  }
  draw();
  let width = innerWidth;
  addEventListener("resize", () => {
    if (width !== innerWidth) {
      width = innerWidth;
      draw();
    }
  });
}
async function read(name) {
  const res = await fetch(name + ".json", { cache: "no-store" });
  if (!res.ok) throw Error(name + " unavailable");
  return res.json();
}
read("snapshot")
  .then((s) => {
    market(s);
    research(s.suppliers);
  })
  .catch(() => {
    $("#status").textContent =
      "Market snapshot unavailable. Check the publication workflow.";
  });
read("drawdown")
  .then(risk)
  .catch(() => {
    $("#ddnote").textContent =
      "No usable drawdown snapshot. Historical rates are unavailable.";
  });
