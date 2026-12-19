function drawCurve(d) {
  const NS = "http://www.w3.org/2000/svg",
    box = document.querySelector("#ddcurve"),
    X = d.exceedance,
    S = [
      ["All history", "--s1", X.all],
      ["Similar starting depth", "--s2", X.similar],
    ].filter((s) => s[2]),
    sv = (tag, a, text) => {
      const n = document.createElementNS(NS, tag);
      for (const k in a) n.setAttribute(k, a[k]);
      if (text != null) n.textContent = text;
      return n;
    },
    p1 = (x) => (x > 0 && x < 0.005 ? "<1%" : pc(x)),
    Dp = X.depths,
    n = Dp.length,
    xmax = Dp[n - 1];
  box.hidden = false;
  box.textContent = "";
  box.append(
    el("h3", "Historical exceedance curve"),
    el(
      "p",
      "Share of past dates after which the deepest close in the window from origin through session 252 was at least this far below the trailing high. Historical frequency, not a forecast.",
    ),
  );
  const lg = el("div", "", "legend");
  for (const s of S) {
    const k = el("span", ""),
      i = el("i", "");
    i.style.cssText = "background:var(" + s[1] + ");width:18px";
    i.className = "plain";
    k.append(i, el("span", s[0]));
    lg.append(k);
  }
  box.append(lg);
  const W = Math.max(280, box.clientWidth - 42),
    L = 44,
    R = 12,
    T = 20,
    PH = W < 480 ? 200 : 260,
    H = T + PH + 30,
    x = (v) => L + ((W - L - R) * v) / xmax,
    y = (v) => T + PH * (1 - v),
    svg = sv("svg", {
      viewBox: "0 0 " + W + " " + H,
      role: "img",
      "aria-label":
        "Curves of the share of past dates whose deepest drawdown within 252 sessions reached at least each depth. Barrier values are in the table below.",
    });
  for (const v of [0, 0.25, 0.5, 0.75, 1])
    svg.append(
      sv("line", { class: "grid", x1: L, x2: W - R, y1: y(v), y2: y(v) }),
      sv(
        "text",
        { x: L - 8, y: y(v) + 4, "text-anchor": "end" },
        Math.round(v * 100) + "%",
      ),
    );
  const xs = W < 480 ? 0.2 : 0.1;
  for (let v = 0; v <= xmax + 1e-9; v += xs)
    svg.append(
      sv("line", { class: "grid", x1: x(v), x2: x(v), y1: T, y2: T + PH }),
      sv(
        "text",
        { x: x(v), y: H - 10, "text-anchor": "middle" },
        (v ? "−" : "") + Math.round(v * 100) + "%",
      ),
    );
  if (d.current_drawdown != null && d.current_drawdown < xmax) {
    const cx = x(d.current_drawdown);
    svg.append(
      sv("line", { class: "proxy", x1: cx, x2: cx, y1: T - 6, y2: T + PH }),
      sv(
        "text",
        { x: cx + 5, y: T - 8 },
        W < 480
          ? "proxy"
          : "proxy: " + (d.current_drawdown * 100).toFixed(1) + "% below high",
      ),
    );
  }
  for (const s of S)
    svg.append(
      sv("path", {
        class: "ln",
        stroke: "var(" + s[1] + ")",
        d: s[2]
          .map(
            (v, i) =>
              (i ? "L" : "M") + x(Dp[i]).toFixed(1) + " " + y(v).toFixed(1),
          )
          .join(""),
      }),
    );
  const cross = sv("line", {
      class: "cross",
      y1: T,
      y2: T + PH,
      visibility: "hidden",
    }),
    dots = S.map((s) =>
      sv("circle", {
        r: 5,
        fill: "var(" + s[1] + ")",
        stroke: "#172a3b",
        "stroke-width": 2,
        visibility: "hidden",
      }),
    ),
    hit = sv("rect", {
      x: L,
      y: T,
      width: W - L - R,
      height: PH,
      fill: "transparent",
      tabindex: 0,
      style: "outline:none",
    }),
    tip = el("div", "", "tip");
  tip.hidden = true;
  svg.append(cross, ...dots, hit);
  let cur = Math.round(n / 3);
  const show = (i) => {
      cur = i = Math.max(0, Math.min(n - 1, i));
      const cx = x(Dp[i]);
      cross.setAttribute("x1", cx);
      cross.setAttribute("x2", cx);
      cross.setAttribute("visibility", "visible");
      S.forEach((s, j) => {
        dots[j].setAttribute("cx", cx);
        dots[j].setAttribute("cy", y(s[2][i]));
        dots[j].setAttribute("visibility", "visible");
      });
      tip.textContent = "";
      tip.append(
        el(
          "b",
          i ? "At least −" + Math.round(Dp[i] * 100) + "%" : "Any drawdown",
        ),
      );
      for (const s of S) {
        const row = el("div", ""),
          k = el("i", "");
        k.style.background = "var(" + s[1] + ")";
        row.append(k, el("b", p1(s[2][i])), el("span", s[0]));
        tip.append(row);
      }
      tip.hidden = false;
      const bb = box.getBoundingClientRect(),
        sb = svg.getBoundingClientRect(),
        px = sb.left - bb.left + (cx * sb.width) / W + 12;
      tip.style.left =
        Math.max(
          8,
          Math.min(
            px + tip.offsetWidth > bb.width - 8
              ? px - tip.offsetWidth - 24
              : px,
            bb.width - tip.offsetWidth - 8,
          ),
        ) + "px";
      tip.style.top = sb.top - bb.top + T + 8 + "px";
    },
    hide = () => {
      tip.hidden = true;
      cross.setAttribute("visibility", "hidden");
      dots.forEach((c) => c.setAttribute("visibility", "hidden"));
    };
  hit.addEventListener("pointermove", (e) => {
    const sb = svg.getBoundingClientRect();
    show(
      Math.round(
        ((((e.clientX - sb.left) * W) / sb.width - L) / (W - L - R)) * (n - 1),
      ),
    );
  });
  hit.addEventListener("pointerleave", hide);
  hit.addEventListener("focus", () => show(cur));
  hit.addEventListener("blur", hide);
  hit.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
      e.preventDefault();
      show(cur + (e.key === "ArrowLeft" ? -1 : 1));
    }
  });
  box.append(svg, tip);
}
function drawDist(d) {
  const NS = "http://www.w3.org/2000/svg",
    box = document.querySelector("#dddist"),
    D = d.distribution,
    S = [
      ["All history", "--s1", D.all],
      ["Similar starting depth", "--s2", D.similar],
    ].filter((s) => s[2]),
    sv = (tag, a, text) => {
      const n = document.createElementNS(NS, tag);
      for (const k in a) n.setAttribute(k, a[k]);
      if (text != null) n.textContent = text;
      return n;
    },
    p1 = (x) => (x > 0 && x < 0.005 ? "<1%" : pc(x)),
    E = D.edges,
    n = E.length,
    bin = (i) =>
      i < n - 1
        ? Math.round(E[i] * 100) + "–" + Math.round(E[i + 1] * 100) + "%"
        : Math.round(E[i] * 100) + "% or more";
  box.hidden = false;
  box.textContent = "";
  box.append(
    el("h3", "How deep did it get?"),
    el(
      "p",
      "Share of past dates by the deepest close reached in the window from origin through session 252, measured from the trailing high. Historical frequency, not a forecast.",
    ),
  );
  const W = Math.max(280, box.clientWidth - 42),
    L = 40,
    R = 8,
    PH = 110,
    GAP = 34,
    T = 22,
    bw = (W - L - R) / n,
    H = T + S.length * PH + (S.length - 1) * GAP + 30;
  let top = 0.1;
  for (const s of S) top = Math.max(top, ...s[2].shares);
  top = Math.ceil(top * 10) / 10;
  const svg = sv("svg", {
      viewBox: "0 0 " + W + " " + H,
      role: "img",
      "aria-label":
        "Histograms of the deepest drawdown reached within 252 sessions. Values are in the table below the figure.",
    }),
    base = (j) => T + j * (PH + GAP) + PH;
  S.forEach((s, j) => {
    const b = base(j);
    for (const v of [0, top / 2, top]) {
      const y = b - (PH * v) / top;
      svg.append(
        sv("line", { class: "grid", x1: L, x2: W - R, y1: y, y2: y }),
        sv(
          "text",
          { x: L - 8, y: y + 4, "text-anchor": "end" },
          Math.round(v * 100) + "%",
        ),
      );
    }
  });
  const tip = el("div", "", "tip");
  tip.hidden = true;
  for (let i = 0; i < n; i++) {
    const g = sv("g", { class: "col", tabindex: 0 }),
      x0 = L + i * bw;
    g.append(
      sv("rect", {
        class: "hit",
        x: x0,
        y: T - 4,
        width: bw,
        height: H - T - 24,
        rx: 4,
      }),
    );
    S.forEach((s, j) => {
      const h = (PH * s[2].shares[i]) / top,
        b = base(j);
      if (h <= 0) return;
      const w = bw - 2,
        r = Math.min(4, h, w / 2),
        x = x0 + 1,
        y = b - h;
      g.append(
        sv("path", {
          fill: "var(" + s[1] + ")",
          d:
            "M" +
            x +
            " " +
            b +
            "V" +
            (y + r) +
            "Q" +
            x +
            " " +
            y +
            " " +
            (x + r) +
            " " +
            y +
            "H" +
            (x + w - r) +
            "Q" +
            (x + w) +
            " " +
            y +
            " " +
            (x + w) +
            " " +
            (y + r) +
            "V" +
            b +
            "Z",
        }),
      );
    });
    const show = (e) => {
      tip.textContent = "";
      tip.append(el("b", "Deepest drawdown " + bin(i)));
      for (const s of S) {
        const row = el("div", ""),
          k = el("i", "");
        k.style.background = "var(" + s[1] + ")";
        row.append(k, el("b", p1(s[2].shares[i])), el("span", s[0]));
        tip.append(row);
      }
      tip.hidden = false;
      const bb = box.getBoundingClientRect(),
        gb = g.getBoundingClientRect(),
        px =
          e && e.clientX != null
            ? e.clientX - bb.left + 14
            : gb.right - bb.left + 6;
      tip.style.left =
        Math.max(8, Math.min(px, bb.width - tip.offsetWidth - 8)) + "px";
      tip.style.top =
        (e && e.clientY != null
          ? e.clientY - bb.top + 16
          : gb.top - bb.top + 20) + "px";
    };
    g.addEventListener("pointermove", show);
    g.addEventListener("focus", () => show());
    g.addEventListener("pointerleave", () => (tip.hidden = true));
    g.addEventListener("blur", () => (tip.hidden = true));
    svg.append(g);
  }
  S.forEach((s, j) => {
    const y = base(j) - PH - 8,
      tx = sv(
        "text",
        { class: "lab", x: W - R, y, "text-anchor": "end" },
        (W < 480 && j ? "Similar" : s[0]) +
          " · median " +
          (s[2].median * 100).toFixed(0) +
          "%" +
          (W < 480 ? "" : " · " + s[2].count.toLocaleString() + " dates"),
      );
    svg.append(tx);
    requestAnimationFrame(() => {
      try {
        svg.append(
          sv("rect", {
            x: W - R - tx.getComputedTextLength() - 16,
            y: y - 9,
            width: 10,
            height: 10,
            rx: 2,
            fill: "var(" + s[1] + ")",
          }),
        );
      } catch (e) {}
    });
  });
  const every = bw < 44 ? 2 : 1;
  for (let i = 0; i < n; i += every)
    svg.append(
      sv(
        "text",
        { x: L + i * bw, y: H - 10, "text-anchor": "middle" },
        Math.round(E[i] * 100) + "%",
      ),
    );
  if (bw >= 44)
    svg.append(
      sv("text", { x: W - R, y: H - 10, "text-anchor": "end" }, "deeper →"),
    );
  if (d.current_drawdown != null && d.current_drawdown < E[n - 1]) {
    const x = L + (d.current_drawdown / (E[1] - E[0])) * bw;
    svg.append(
      sv("line", { class: "proxy", x1: x, x2: x, y1: T - 6, y2: H - 30 }),
      sv(
        "text",
        { x: x + 5, y: T - 8, "text-anchor": "start" },
        W < 480
          ? "proxy"
          : "proxy: " + (d.current_drawdown * 100).toFixed(1) + "% below high",
      ),
    );
  }
  box.append(svg, tip);
  const dt = el("details", ""),
    tb = el("table", ""),
    hr = el("tr", "");
  dt.append(el("summary", "Show numbers"));
  hr.append(el("th", "Deepest drawdown"));
  for (const s of S) hr.append(el("th", s[0]));
  tb.append(hr);
  for (let i = 0; i < n; i++) {
    const r = el("tr", "");
    r.append(el("td", bin(i)));
    for (const s of S) r.append(el("td", p1(s[2].shares[i])));
    tb.append(r);
  }
  dt.append(tb);
  box.append(dt);
}
function drawChart(d) {
  const NS = "http://www.w3.org/2000/svg",
    box = document.querySelector("#ddchart"),
    S = [
      ["All history", "--s1", "frequency", "interval_90"],
      [
        "Similar starting depth",
        "--s2",
        "conditional_frequency",
        "conditional_interval_90",
      ],
    ],
    sv = (tag, a, text) => {
      const n = document.createElementNS(NS, tag);
      for (const k in a) n.setAttribute(k, a[k]);
      if (text != null) n.textContent = text;
      return n;
    },
    fmt = (x) => (x > 0 && x < 0.005 ? "<1%" : pc(x));
  box.hidden = false;
  box.textContent = "";
  const W = Math.max(280, box.clientWidth - 42);
  const lg = el("div", "", "legend");
  for (const s of S) {
    const k = el("span", "");
    const i = el("i", "");
    i.style.background = "var(" + s[1] + ")";
    k.append(i, el("span", s[0]));
    lg.append(k);
  }
  lg.append(el("span", "Dot: share of past dates · line: 90% interval"));
  box.append(lg);
  let top = 0.2;
  for (const b of d.barriers)
    for (const s of S) {
      const v = b[s[3]] ? b[s[3]][1] : b[s[2]];
      if (v > top) top = v;
    }
  top = Math.min(1, Math.ceil(top * 10) / 10);
  if (W < 480 || top > 0.5) top = Math.min(1, Math.ceil(top * 5) / 5);
  const L = 64,
    R = 20,
    RH = 44,
    T = 8,
    H = T + RH * d.barriers.length + 28,
    x = (v) => L + ((W - L - R) * Math.min(v, top)) / top,
    svg = sv("svg", {
      viewBox: "0 0 " + W + " " + H,
      role: "img",
      "aria-label":
        "Historical share of dates followed by a close at or below each drawdown barrier within 252 sessions, with 90% intervals. Values are in the table below.",
    });
  const step = top > 0.5 ? 0.2 : W < 480 ? 0.2 : 0.1;
  for (let v = 0; v <= top + 1e-9; v += step) {
    svg.append(
      sv("line", { class: "grid", x1: x(v), x2: x(v), y1: T, y2: H - 28 }),
      sv(
        "text",
        { x: x(v), y: H - 10, "text-anchor": "middle" },
        Math.round(v * 100) + "%",
      ),
    );
  }
  const tip = el("div", "", "tip");
  tip.hidden = true;
  d.barriers.forEach((b, r) => {
    const y = T + RH * r,
      g = sv("g", { class: "row", tabindex: 0 });
    g.append(
      sv("rect", {
        class: "hit",
        x: 0,
        y: y + 1,
        width: W,
        height: RH - 2,
        rx: 6,
      }),
      sv(
        "text",
        { class: "lab", x: L - 14, y: y + RH / 2 + 4, "text-anchor": "end" },
        "−" + Math.round(b.threshold * 100) + "%",
      ),
    );
    S.forEach((s, j) => {
      const f = b[s[2]],
        iv = b[s[3]],
        cy = y + RH / 2 + (j ? 8 : -8),
        c = "var(" + s[1] + ")";
      if (f == null) return;
      if (iv)
        g.append(
          sv("line", {
            x1: x(iv[0]),
            x2: x(iv[1]),
            y1: cy,
            y2: cy,
            stroke: c,
            "stroke-width": 2,
            "stroke-linecap": "round",
          }),
        );
      g.append(
        sv("circle", {
          cx: x(f),
          cy,
          r: 5,
          fill: c,
          stroke: "#172a3b",
          "stroke-width": 2,
        }),
      );
    });
    const show = (e) => {
      tip.textContent = "";
      tip.append(el("b", "Barrier −" + Math.round(b.threshold * 100) + "%"));
      for (const s of S) {
        if (b[s[2]] == null) continue;
        const row = el("div", ""),
          i = el("i", "");
        i.style.background = "var(" + s[1] + ")";
        row.append(
          i,
          el("b", fmt(b[s[2]])),
          el(
            "span",
            (b[s[3]]
              ? "(" + pc(b[s[3]][0]) + "–" + pc(b[s[3]][1]) + ") "
              : "") + s[0],
          ),
        );
        tip.append(row);
      }
      tip.hidden = false;
      const bb = box.getBoundingClientRect(),
        gb = g.getBoundingClientRect(),
        px =
          e && e.clientX != null
            ? e.clientX - bb.left + 14
            : gb.left - bb.left + L;
      tip.style.left =
        Math.max(8, Math.min(px, bb.width - tip.offsetWidth - 8)) + "px";
      tip.style.top = gb.bottom - bb.top + 4 + "px";
    };
    g.addEventListener("pointermove", show);
    g.addEventListener("focus", () => show());
    g.addEventListener("pointerleave", () => (tip.hidden = true));
    g.addEventListener("blur", () => (tip.hidden = true));
    svg.append(g);
  });
  box.append(svg, tip);
}
