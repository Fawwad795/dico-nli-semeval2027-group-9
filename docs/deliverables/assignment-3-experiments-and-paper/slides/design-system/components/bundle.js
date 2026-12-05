/* @ds-bundle: {"format":4,"namespace":"DicoSlides","components":[{"name":"Slide"},{"name":"Pictogram"},{"name":"BigNumber"},{"name":"CompareBars"},{"name":"StoryPath"},{"name":"Callout"},{"name":"LabelChip"},{"name":"PhrasePair"},{"name":"MetricReadout"},{"name":"ResultTable"},{"name":"VerdictTag"},{"name":"FigurePanel"},{"name":"SourceNote"},{"name":"DemoReadout"}]} */
(function () {
  var React = window.React;
  var h = React.createElement;

  // Canonical label order, as in dico_nli.data.LABELS and the paper figures.
  var ORDER = ["EQUIVALENCE", "FORWARD_ENTAILMENT", "BACKWARD_ENTAILMENT", "NEGATIVE_OTHER"];
  var LABELS = {
    EQUIVALENCE: { code: "EQ", name: "Equivalence", key: "equivalence" },
    FORWARD_ENTAILMENT: { code: "FWD", name: "Forward entailment", key: "forward" },
    BACKWARD_ENTAILMENT: { code: "BWD", name: "Backward entailment", key: "backward" },
    NEGATIVE_OTHER: { code: "NEG", name: "Negative / other", key: "negative" }
  };
  // The reversal rule. NEGATIVE_OTHER maps to itself: the project's assumption, not the organizers'.
  var REV = {
    EQUIVALENCE: "EQUIVALENCE",
    FORWARD_ENTAILMENT: "BACKWARD_ENTAILMENT",
    BACKWARD_ENTAILMENT: "FORWARD_ENTAILMENT",
    NEGATIVE_OTHER: "NEGATIVE_OTHER"
  };
  // Training label shares (per cent), the title slide's four discs.
  var SHARES = { equivalence: 26.4, forward: 29.0, backward: 29.0, negative: 15.7 };

  function cx() {
    return Array.prototype.filter.call(arguments, Boolean).join(" ");
  }
  function fmt(x, digits) {
    if (x === null || x === undefined || x === "") return "";
    return typeof x === "number" ? x.toFixed(digits === undefined ? 3 : digits) : String(x);
  }
  function argmax(p) {
    var best = 0;
    for (var i = 1; i < p.length; i++) if (p[i] > p[best]) best = i;
    return ORDER[best];
  }
  function permute(p) {
    return [p[0], p[2], p[1], p[3]];
  }
  function clamp01(x) {
    return Math.max(0, Math.min(1, x));
  }

  // ---------- Pictograms: hand-drawn line icons on a 48-unit grid, 3-unit round strokes ----------
  var PICTOS = {
    pair: ["M12 8h12a6 6 0 0 1 6 6v4a6 6 0 0 1-6 6h-8l-6 5v-5.4A6 6 0 0 1 6 18v-4a6 6 0 0 1 6-6z",
           "M36 22H30a6 6 0 0 0-6 6v4a6 6 0 0 0 6 6h4l6 5v-5.4a6 6 0 0 0 2-4.6v-5a6 6 0 0 0-6-6z"],
    flip: ["M37 19a14 14 0 0 0-25-4", "M11 8v8h8", "M11 29a14 14 0 0 0 25 4", "M37 40v-8h-8"],
    swap: ["M10 17h27", "M31 11l6 6-6 6", "M38 31H11", "M17 25l-6 6 6 6"],
    check: ["M12 25l8 8 16-18"],
    cross: ["M15 15l18 18", "M33 15L15 33"],
    question: ["M18 18a6 6 0 1 1 9 5.2c-2 1.2-3 2.6-3 4.8v1", { dot: [24, 36] }],
    scale: ["M24 9v31", "M15 40h18", "M10 14h28", "M10 14L5 26h10z", "M38 14l-5 12h10z"],
    model: [{ rect: [12, 12, 24, 24, 6] }, "M19 6v6M29 6v6M19 36v6M29 36v6M6 19h6M6 29h6M36 19h6M36 29h6", { circle: [24, 24, 4] }],
    data: [{ rect: [8, 9, 26, 18, 5] }, { rect: [14, 21, 26, 18, 5] }],
    target: [{ circle: [24, 24, 16] }, { circle: [24, 24, 9] }, { dot: [24, 24] }],
    spark: ["M24 6a12 12 0 0 1 7 21.7V32H17v-4.3A12 12 0 0 1 24 6z", "M18 38h12", "M20 43h8"],
    chart: ["M9 40h30", "M16 34V25", "M24 34V14", "M32 34V21"],
    ruler: [{ rect: [5, 17, 38, 14, 4] }, "M12 17v5M18 17v7M24 17v5M30 17v7M36 17v5"],
    book: ["M8 11c6-3 12-3 16 1v26c-4-4-10-4-16-1z", "M40 11c-6-3-12-3-16 1v26c4-4 10-4 16-1z"],
    people: [{ circle: [18, 16, 6] }, "M6 40c0-7 5-12 12-12s12 5 12 12", { circle: [33, 19, 5] }, "M31 29c6 0 11 4 11 11"]
  };

  function Pictogram(props) {
    var size = props.size || 112;
    var parts = PICTOS[props.name] || PICTOS.question;
    var s = Math.round(size * 0.56);
    var kids = parts.map(function (p, i) {
      if (typeof p === "string") return h("path", { d: p, key: i });
      if (p.rect) return h("rect", { x: p.rect[0], y: p.rect[1], width: p.rect[2], height: p.rect[3], rx: p.rect[4], key: i });
      if (p.circle) return h("circle", { cx: p.circle[0], cy: p.circle[1], r: p.circle[2], key: i });
      if (p.dot) return h("circle", { cx: p.dot[0], cy: p.dot[1], r: 2.2, fill: "currentColor", stroke: "none", key: i });
      return null;
    });
    return h("span", {
      className: cx("dc-picto", "dc-picto--" + (props.tone || "neutral"), props.className),
      style: { width: size, height: size },
      role: props.title ? "img" : null, "aria-label": props.title || null, "aria-hidden": props.title ? null : "true"
    }, h("svg", {
      viewBox: "0 0 48 48", width: s, height: s, fill: "none", stroke: "currentColor",
      strokeWidth: 3, strokeLinecap: "round", strokeLinejoin: "round"
    }, kids));
  }

  function LabelChip(props) {
    var info = LABELS[props.label];
    if (!info) return null;
    return h("span", { className: cx("dc-chip", "dc-chip--" + info.key, props.className), title: info.name },
      h("span", { className: "dc-chip__swatch", "aria-hidden": "true" }),
      h("span", { className: "dc-chip__code" }, info.code),
      props.variant === "code" ? null : h("span", { className: "dc-chip__name" }, info.name)
    );
  }

  function SourceNote(props) {
    var parts = [];
    if (props.seeds) parts.push("seeds " + props.seeds);
    if (props.dataCommit) parts.push("data " + props.dataCommit);
    if (props.note) parts.push(props.note);
    return h("p", { className: cx("dc-source", props.className) },
      props.path ? h("span", { className: "dc-source__path" }, props.path) : null,
      props.path && parts.length ? " · " : null,
      parts.join(" · ")
    );
  }

  function TitleBubbles() {
    // Four discs whose AREAS are the training label shares; a solid dot in each label's mark colour.
    var maxR = 170, place = { forward: [430, 250], backward: [250, 560], equivalence: [580, 680], negative: [330, 900] };
    return h("div", { className: "dc-slide__bubbles", "aria-hidden": "true" },
      ["forward", "backward", "equivalence", "negative"].map(function (k) {
        var r = Math.round(maxR * Math.sqrt(SHARES[k] / 29.0)), c = place[k];
        return h(React.Fragment, { key: k },
          h("span", { style: { left: c[0] - r, top: c[1] - r, width: 2 * r, height: 2 * r, background: "var(--" + k + "-soft)" } }),
          h("span", { style: { left: c[0] - 18, top: c[1] - 18, width: 36, height: 36, background: "var(--" + k + ")" } }));
      }));
  }

  function Slide(props) {
    var variant = props.variant || "content";
    var foot = (props.source || props.number || props.footer)
      ? h("footer", { className: "dc-slide__foot" },
          h("div", null, props.source || null),
          (props.footer || props.number) ? h("div", { className: "dc-slide__page dc-num" },
            props.footer ? props.footer + (props.number ? " · " : "") : null, props.number || null) : null)
      : null;
    if (variant === "title") {
      return h("section", { className: cx("dc-slide", "dc-slide--title", props.className), "aria-label": props.title },
        h(TitleBubbles),
        props.kicker ? h("p", { className: "dc-slide__kicker" }, props.kicker) : null,
        h("h1", { className: "dc-slide__title" }, props.title),
        props.lead ? h("p", { className: "dc-slide__lead" }, props.lead) : null,
        props.people ? h("p", { className: "dc-slide__people" }, props.people) : null,
        props.children || null
      );
    }
    if (variant === "section") {
      return h("section", { className: cx("dc-slide", "dc-slide--section", props.className), "aria-label": props.title },
        props.part !== undefined ? h("span", { className: "dc-slide__part dc-num" }, props.part) : null,
        h("h1", { className: "dc-slide__title" }, props.title),
        props.lead ? h("p", { className: "dc-slide__lead" }, props.lead) : null,
        props.icon ? h("div", { style: { position: "absolute", right: 160, top: "50%", transform: "translateY(-50%)" } },
          h(Pictogram, { name: props.icon, size: 360, tone: props.tone || "highlight" })) : null,
        props.children || null
      );
    }
    return h("section", { className: cx("dc-slide", props.className), "aria-label": props.title },
      h("header", { className: "dc-slide__head" },
        props.kicker ? h("p", { className: "dc-slide__kicker" }, props.kicker) : null,
        h("h1", { className: "dc-slide__title" }, props.title),
        props.lead ? h("p", { className: "dc-slide__lead" }, props.lead) : null),
      h("div", { className: "dc-slide__body" }, props.children),
      foot
    );
  }

  function PhrasePair(props) {
    function row(a, b, label, roles) {
      return h("div", { className: "dc-pair__row" },
        h("div", { className: "dc-pair__phrase" }, h("span", { className: "dc-pair__role" }, roles[0]), a),
        h("div", { className: "dc-pair__rel" }, h(LabelChip, { label: label, variant: "code" }),
          h("svg", { className: "dc-pair__arrow", viewBox: "0 0 120 24", width: 120, height: 24, fill: "none", stroke: "currentColor", strokeWidth: 4, strokeLinecap: "round", strokeLinejoin: "round", "aria-hidden": "true" },
            h("path", { d: "M6 12h104" }), h("path", { d: "M98 4l12 8-12 8" }))),
        h("div", { className: "dc-pair__phrase" }, h("span", { className: "dc-pair__role" }, roles[1]), b)
      );
    }
    return h("figure", { className: cx("dc-pair", props.className) },
      row(props.text1, props.text2, props.label, ["Phrase 1", "Phrase 2"]),
      props.showReverse ? h("div", { className: "dc-pair__flip" }, h(Pictogram, { name: "flip", size: 56, tone: "bare" }), "Flipped") : null,
      props.showReverse ? row(props.text2, props.text1, REV[props.label], ["Phrase 1", "Phrase 2"]) : null,
      props.note ? h("p", { className: "dc-pair__note" }, props.note) : null
    );
  }

  function BigNumber(props) {
    var size = props.size || 440, stroke = 26;
    var r = (size - stroke) / 2, c = 2 * Math.PI * r;
    var ring = props.ring !== false && typeof props.value === "number" && props.value >= 0 && props.value <= 1;
    return h("figure", { className: cx("dc-big", props.className), style: { margin: 0 } },
      h("div", { className: "dc-big__ring", style: { width: size, height: size } },
        ring ? h("svg", { width: size, height: size, viewBox: "0 0 " + size + " " + size, fill: "none", strokeWidth: stroke, strokeLinecap: "round", "aria-hidden": "true" },
          h("circle", { className: "dc-big__track", cx: size / 2, cy: size / 2, r: r }),
          h("circle", { className: cx("dc-big__arc", props.tone ? "dc-big__arc--" + props.tone : null), cx: size / 2, cy: size / 2, r: r,
            strokeDasharray: (clamp01(props.value) * c) + " " + c, transform: "rotate(-90 " + size / 2 + " " + size / 2 + ")" })) : null,
        h("span", { className: "dc-big__value" }, fmt(props.value, props.digits))),
      props.label ? h("p", { className: "dc-big__label" }, props.label) : null,
      props.gloss ? h("p", { className: "dc-big__gloss" }, props.gloss) : null
    );
  }

  function CompareBars(props) {
    var items = props.items || [];
    var max = props.max || 1;
    var labels = items.map(function (it) { return fmt(it.value, props.digits); });
    // data-pcv-chart lets the presentation validator check the drawing: zero-based, every value labelled.
    return h("div", { className: cx("dc-bars", props.className), role: "img", "aria-label": props.ariaLabel || null,
      "data-pcv-chart": JSON.stringify({ type: "bar", yMin: 0, valueLabels: labels }) },
      items.map(function (it, i) {
        return h("div", { className: cx("dc-bars__row", it.highlight ? "is-highlight" : null), key: i },
          h("span", { className: "dc-bars__label" }, it.label),
          h("span", { className: "dc-bars__track" },
            h("span", { className: cx("dc-bars__fill", it.tone ? "dc-bars__fill--" + it.tone : null), style: { width: clamp01(it.value / max) * 100 + "%" } })),
          h("span", { className: "dc-bars__value", "data-pcv-label": "" }, labels[i]));
      }));
  }

  function StoryPath(props) {
    var steps = props.steps || [];
    var size = props.size || 200, n = steps.length || 1;
    return h("div", { className: cx("dc-story", props.className) },
      h("div", { className: "dc-story__line", style: { top: size / 2 }, "aria-hidden": "true" },
        h("svg", { width: "100%", height: 8, style: { top: -4 } },
          h("line", { className: "dc-story__dash", x1: (50 / n) + "%", x2: (100 - 50 / n) + "%", y1: 4, y2: 4,
            strokeWidth: 8, strokeLinecap: "round", strokeDasharray: "1 22" }))),
      steps.map(function (s, i) {
        return h("div", { className: cx("dc-story__step", props.current === i ? "is-current" : null), key: i },
          h(Pictogram, { name: s.icon, size: size, tone: s.tone || "neutral" }),
          props.numbered === false ? null : h("span", { className: "dc-story__badge dc-num" }, i + 1),
          h("p", { className: "dc-story__title" }, s.title),
          s.note ? h("p", { className: "dc-story__note" }, s.note) : null);
      }));
  }

  function Callout(props) {
    return h("div", { className: cx("dc-callout", props.tone && props.tone !== "highlight" ? "dc-callout--" + props.tone : null, props.className) },
      props.icon ? h(Pictogram, { name: props.icon, size: 120, tone: "bare" }) : null,
      h("p", { className: "dc-callout__text" }, props.children));
  }

  function MetricReadout(props) {
    return h("div", { className: cx("dc-metrics", props.className) },
      (props.metrics || []).map(function (m) {
        return h("div", { className: "dc-metric", key: m.name },
          h("span", { className: "dc-metric__name" }, m.name),
          h("span", { className: "dc-metric__value" }, fmt(m.value)),
          m.sd !== undefined && m.sd !== null ? h("span", { className: "dc-metric__sd" }, "± " + fmt(m.sd)) : null,
          m.note ? h("span", { className: "dc-metric__note" }, m.note) : null
        );
      })
    );
  }

  function cell(v) {
    if (v === null || v === undefined) return "";
    if (typeof v === "number") return fmt(v);
    return h(React.Fragment, null, fmt(v.mean), v.sd !== undefined && v.sd !== null ? h("span", { className: "dc-table__sd" }, " ± " + fmt(v.sd)) : null);
  }

  function ResultTable(props) {
    return h("div", { className: cx("dc-table-wrap", props.className) },
      h("table", { className: "dc-table" },
        h("thead", null, h("tr", null,
          h("th", { scope: "col" }, "System"),
          h("th", { scope: "col" }, "Decoding"),
          (props.columns || []).map(function (c) { return h("th", { scope: "col", key: c }, c); }))),
        h("tbody", null, (props.rows || []).map(function (r, i) {
          return h("tr", { key: i, className: r.highlight ? "is-highlight" : null },
            h("td", null, r.system),
            h("td", { className: "dc-table__decoding" }, r.decoding || ""),
            (r.values || []).map(function (v, j) { return h("td", { key: j }, cell(v)); }));
        }))
      ),
      props.caption ? h("p", { className: "dc-table__caption" }, props.caption) : null
    );
  }

  var VERDICTS = {
    "shown-higher": { glyph: "▲", text: "shown, A higher" },
    "shown-lower": { glyph: "▼", text: "shown, A lower" },
    "mixed": { glyph: "◆", text: "mixed" },
    "not-shown": { glyph: "○", text: "not shown" },
    "non-inferior": { glyph: "≥", text: "non-inferior" },
    "equivalent": { glyph: "≈", text: "equivalent" },
    "single-run": { glyph: "1×", text: "single run" }
  };

  // The marks are drawn as SVG, not as text: the body font has no geometric shapes, and a
  // fallback font would draw them at a different size and weight.
  var MARKS = {
    "shown-higher": function () { return h("path", { d: "M12 4 L21 19 L3 19 Z", fill: "currentColor" }); },
    "shown-lower": function () { return h("path", { d: "M3 5 L21 5 L12 20 Z", fill: "currentColor" }); },
    "mixed": function () { return h("path", { d: "M12 3 L21 12 L12 21 L3 12 Z", fill: "currentColor" }); },
    "not-shown": function () { return h("circle", { cx: 12, cy: 12, r: 7.5, fill: "none", stroke: "currentColor", strokeWidth: 3 }); },
    "non-inferior": function () { return h("path", { d: "M5 4 L19 9.5 L5 15 M5 20 L19 20", fill: "none", stroke: "currentColor", strokeWidth: 3, strokeLinecap: "round", strokeLinejoin: "round" }); },
    "equivalent": function () { return h("path", { d: "M4 9 Q8 5 12 9 T20 9 M4 16 Q8 12 12 16 T20 16", fill: "none", stroke: "currentColor", strokeWidth: 3, strokeLinecap: "round" }); }
  };

  function VerdictTag(props) {
    var key = VERDICTS[props.verdict] ? props.verdict : "not-shown";
    var v = VERDICTS[key];
    var mark = MARKS[key]
      ? h("svg", { className: "dc-verdict__glyph", width: "0.9em", height: "0.9em", viewBox: "0 0 24 24", "aria-hidden": "true" }, MARKS[key]())
      : h("span", { className: "dc-verdict__glyph", "aria-hidden": "true" }, v.glyph);
    return h("span", { className: cx("dc-verdict", "dc-verdict--" + key, props.className) },
      mark,
      props.children || v.text
    );
  }

  function FigurePanel(props) {
    return h("figure", { className: cx("dc-figure", props.className) },
      props.title ? h("p", { className: "dc-figure__title" }, props.title) : null,
      h("div", { className: "dc-figure__paper" }, props.src ? h("img", { src: props.src, alt: props.alt || "" }) : props.children),
      props.source ? h(SourceNote, props.source) : null
    );
  }

  function consistent(a, b) {
    // The official SoftCons rule: NEGATIVE_OTHER on a reversible pair counts as incompatible.
    return a !== "NEGATIVE_OTHER" && b !== "NEGATIVE_OTHER" && REV[a] === b;
  }

  function DemoReadout(props) {
    var fwd = props.forward, rev = props.reverse;
    var single = [argmax(fwd), argmax(rev)];
    var sym = [0, 1, 2, 3].map(function (k) { return 0.5 * (fwd[k] + permute(rev)[k]); });
    var symAb = argmax(sym);
    var symBa = REV[symAb];
    function bars(title, p) {
      return h("div", { className: "dc-demo__order" },
        h("p", { className: "dc-demo__heading" }, title),
        ORDER.map(function (label, k) {
          var info = LABELS[label];
          return h("div", { className: "dc-demo__bar", key: label },
            h("span", { className: cx("dc-demo__code", "dc-text--" + info.key) }, info.code),
            h("span", { className: "dc-demo__track", role: "img", "aria-label": info.name + " " + fmt(p[k]) },
              h("span", { className: cx("dc-demo__fill", "dc-fill--" + info.key), style: { width: clamp01(p[k]) * 100 + "%", display: "block" } })),
            h("span", { className: "dc-demo__p" }, fmt(p[k])));
        }));
    }
    var reversible = props.reversible !== false;
    function verdictText(a, b) {
      var agree = REV[a] === b; // our rule, NEGATIVE_OTHER reversing to itself
      if (!reversible) return agree ? "the two orders agree (not scored: no reversed twin in dev)" : "the two orders disagree (not scored: no reversed twin in dev)";
      if (consistent(a, b)) return "consistent";
      return agree ? "agree, but the official scorer counts NEG on a reversible pair as inconsistent" : "inconsistent";
    }
    function pairLine(pair) {
      return h(React.Fragment, null, h(LabelChip, { label: pair[0], variant: "code" }), " then ", h(LabelChip, { label: pair[1], variant: "code" }),
        " · " + verdictText(pair[0], pair[1]));
    }
    return h("div", { className: cx("dc-demo", props.className) },
      h("div", { className: "dc-demo__orders" },
        bars(props.headings ? props.headings[0] : "(" + props.text1 + ", " + props.text2 + ")", fwd),
        bars(props.headings ? props.headings[1] : "(" + props.text2 + ", " + props.text1 + ")", rev)),
      h("div", { className: "dc-demo__answers" },
        h("span", { className: "dc-demo__label" }, "Single pass"), h("span", null, pairLine(single)),
        h("span", { className: "dc-demo__label" }, "Symmetrized"), h("span", null, pairLine([symAb, symBa])),
        props.gold ? h("span", { className: "dc-demo__label" }, "Gold") : null,
        props.gold ? h("span", null, h(LabelChip, { label: props.gold })) : null),
      props.footnote ? h("p", { className: "dc-demo__foot" }, props.footnote) : null
    );
  }

  window.DicoSlides = Object.assign(window.DicoSlides || {}, {
    Slide: Slide, Pictogram: Pictogram, BigNumber: BigNumber, CompareBars: CompareBars, StoryPath: StoryPath, Callout: Callout,
    LabelChip: LabelChip, PhrasePair: PhrasePair, MetricReadout: MetricReadout,
    ResultTable: ResultTable, VerdictTag: VerdictTag, FigurePanel: FigurePanel,
    SourceNote: SourceNote, DemoReadout: DemoReadout,
    LABELS: LABELS, ORDER: ORDER, REV: REV, PICTOGRAMS: Object.keys(PICTOS)
  });
})();
