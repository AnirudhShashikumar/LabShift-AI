(() => {
  "use strict";
  // The same-origin request, workspace navigation, and audit rendering
  // patterns are adapted from MARTIAN CampusFlow prototype/static/app.js.
  const $ = (selector) => document.querySelector(selector);
  const view = $("#view");
  const reset = $("#reset");
  const notice = $("#error");
  const names = {
    command: "Command center",
    energy: "Energy intelligence",
    scenario: "Scenario lab",
    evidence: "Evidence & audit",
  };
  const statuses = {
    review: "Review advisory",
    hold: "Hold",
    approved: "Advisory approved",
    declined: "Declined",
    invalidated: "Invalidated",
    pending: "Rechecking",
    expired: "Expired",
  };
  const arrow = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M5 12h13m-5-5 5 5-5 5"/></svg>';
  const events = [
    ["cancel", "Cancel class", "Release the booked teaching interval."],
    ["rebook", "Add replacement booking", "Restore class and preparation."],
    ["confirm_vacancy", "Confirm start-of-window vacancy", "Refresh occupancy for approval."],
    ["occupancy", "Inject occupied reading", "Protect the room on new presence."],
    ["stale", "Expire occupancy evidence", "Test the data-quality hold."],
    ["protect", "Add protected workload", "Keep equipment needed for work active."],
    ["meter_gap", "Remove meter mapping", "Hold the measured-energy comparison."],
    ["weather_gap", "Remove weather input", "Use the scored seasonal forecast."],
    ["observe_outcome", "Record simulated meter outcome", "Compare a simulated reading after review."],
  ];
  const ist = new Intl.DateTimeFormat("en-IN", {timeZone: "Asia/Kolkata", hour: "2-digit", minute: "2-digit", hourCycle: "h23"});
  const dateIST = new Intl.DateTimeFormat("en-IN", {timeZone: "Asia/Kolkata", day: "numeric", month: "short", year: "numeric"});
  let section = sectionFromHash();
  let run = null;
  let evidence = null;
  let evidenceFailure = false;
  let evidenceLoading = false;
  let busy = true;

  function h(value) {
    return String(value ?? "").replace(/[&<>"']/g, (c) => ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"})[c]);
  }

  function words(value) {
    return String(value ?? "").replace(/[_-]+/g, " ").replace(/\b[a-z]/g, (c) => c.toUpperCase());
  }

  function val(value) {
    return value == null || value === "" || !Number.isFinite(Number(value)) ? null : Number(value);
  }

  function fmt(value, digits = 1) {
    return val(value) == null ? "—" : Number(value).toFixed(digits);
  }

  function list(value) {
    return Array.isArray(value) ? value : [];
  }

  function time(value) {
    if (!value) return "—";
    if (typeof value === "string" && /^\d{2}:\d{2}(?::\d{2})?$/.test(value)) return value.slice(0, 5);
    const parsed = new Date(value);
    return Number.isFinite(parsed.valueOf()) ? ist.format(parsed) : "—";
  }

  function date(value) {
    const parsed = new Date(value);
    return value && Number.isFinite(parsed.valueOf()) ? dateIST.format(parsed) : "Replay";
  }

  function span(start, end) {
    return start && end ? `${time(start)}–${time(end)}` : "—";
  }

  function sectionFromHash() {
    const match = window.location.hash.slice(1);
    return Object.hasOwn(names, match) ? match : "command";
  }

  function styledStatus(value) {
    return Object.hasOwn(statuses, value) ? value : "pending";
  }

  function badge(label, tone = "") {
    return `<span class="badge ${h(tone)}">${h(label)}</span>`;
  }

  function header(title, qualifier = "", extra = "") {
    return `<header class="panel-head"><div><h2>${h(title)}</h2>${qualifier ? `<p>${h(qualifier)}</p>` : ""}</div>${extra}</header>`;
  }

  function setError(message = "") {
    notice.textContent = message;
    notice.hidden = !message;
  }

  function announce(message) {
    $("#announcement").textContent = message;
  }

  function runFrom(data) {
    const result = data?.run || data?.state || data;
    if (!result || typeof result !== "object" || !result.id) throw new Error("The server returned an incomplete run. Refresh to try again.");
    return result;
  }

  async function api(path, body) {
    const options = {headers: {"Accept": "application/json"}, cache: "no-store"};
    if (body !== undefined) {
      options.method = "POST";
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(body);
    }
    const response = await fetch(path, options);
    let data;
    try {
      data = await response.json();
    } catch {
      data = null;
    }
    if (!response.ok) {
      const detail = data?.detail;
      const explanation = typeof detail === "string"
        ? detail : (detail?.message || detail?.reason || (Array.isArray(detail) && detail[0]?.msg));
      const error = new Error(explanation || `The request returned HTTP ${response.status}.`);
      error.status = response.status;
      throw error;
    }
    return data;
  }

  function projection() {
    return run?.recommendation?.status === "pending" ? {} : (run?.optimization || {});
  }

  function forecastProjection() {
    return run?.recommendation?.status === "pending" ? {} : (run?.forecast || {});
  }

  function groupInScope() {
    const groups = list(run?.groups);
    const scope = list(run?.comparison_groups);
    return groups.find((group) => scope.includes(group.id)) || groups.find((group) => group.controllable) || groups[0];
  }

  function energyMetrics() {
    const result = projection();
    return [
      ["Current plan", result.baseline_kwh, "kWh", "Same equipment and time window"],
      ["Proposed plan", result.optimized_kwh, "kWh", "After service constraints"],
      ["Modeled reduction", result.reduction_percent, "%", "Eligible equipment only"],
      ["Decision version", run?.epoch, "", "Updates with scenario evidence"],
    ];
  }

  function metrics() {
    return `<section class="metric-grid" aria-label="Run metrics">${energyMetrics().map(([label, amount, unit, note], i) => {
      const digits = i === 3 ? 0 : 1;
      return `<article class="metric${i === 1 ? " highlight" : ""}"><div class="metric-label">${h(label)}</div><strong>${fmt(amount, digits)}${unit ? `<span>${h(unit)}</span>` : ""}</strong><div class="metric-note">${h(note)}</div></article>`;
    }).join("")}</section>`;
  }

  function hero() {
    const saving = projection().savings_kwh;
    return `<section class="hero" aria-labelledby="page-title">
      <div>
        <p class="eyebrow">Campus energy operations</p>
        <h1 id="page-title" tabindex="-1">${h(run.scenario || "Teaching Lab A")}</h1>
        <p>Save energy. Never compromise learning.</p>
        <div class="hero-meta"><span><i class="status-dot" aria-hidden="true"></i>${h(date(run.as_of))} · ${h(time(run.as_of))} IST</span><span>${h(span(run.start, run.end))} comparison</span></div>
      </div>
      <div class="hero-data">
        <small>Modeled energy difference</small>
        <strong>${fmt(saving)}<span>kWh</span></strong>
        <small class="hero-unit">Current plan versus proposed plan</small>
      </div>
    </section>`;
  }

  function intro(title, description) {
    return `<header class="page-title"><h1 id="page-title" tabindex="-1">${h(title)}</h1><p>${h(description)}</p></header>`;
  }

  function visibleBooking(group, instant, ending) {
    return list(run.bookings).find((item) => {
      const starts = new Date(item.start).valueOf() - (val(item.prep_minutes) || 0) * 60000;
      const ends = new Date(item.end).valueOf();
      return item.status === "scheduled" && item.room_id === group?.room_id && starts < ending && ends > instant;
    });
  }

  function timeline() {
    const result = projection();
    const group = groupInScope();
    const initial = new Date(run.start).valueOf();
    const final = new Date(run.end).valueOf();
    const step = (val(run.step_minutes) || 15) * 60000;
    const slots = Math.min(96, Math.max(0, Math.ceil((final - initial) / step)));
    const grid = [];
    const row = (label, cells, heading = false) => {
      grid.push(`<div role="row" class="timeline-row"><div class="timeline-cell row-label" role="${heading ? "columnheader" : "rowheader"}">${h(label)}</div>${cells.join("")}</div>`);
    };
    if (!group || !Number.isFinite(initial) || !Number.isFinite(final) || !slots) {
      return `<section class="panel">${header("Schedule comparison")}<p class="description">The comparison is available when a complete run returns.</p></section>`;
    }
    const times = Array.from({length: slots}, (_, index) => initial + index * step);
    const baseline = result.baseline?.[group.id];
    const plan = result.plan?.[group.id];
    row("Slot starts", times.map((item) => `<div class="timeline-cell tick" role="columnheader">${h(time(item))}</div>`), true);
    row("Class service", times.map((item) => {
      const booking = visibleBooking(group, item, item + step);
      if (!booking) return '<div class="timeline-cell empty" role="cell" aria-label="Unbooked slot">—</div>';
      const prep = new Date(booking.start).valueOf() > item;
      return `<div class="timeline-cell protected" role="cell" title="${h(prep ? "Required preparation" : "Scheduled class")}">${prep ? "Prep" : "Class"}</div>`;
    }));
    for (const [label, states] of [["Current", baseline], ["Proposed", plan]]) {
      row(label, times.map((_, index) => {
        const mode = states?.[index];
        const label = mode === "active" ? "Active" : mode === "standby" ? "Standby" : "—";
        const tone = mode === "standby" ? " standby" : (mode === "active" ? "" : " empty");
        return `<div class="timeline-cell${tone}" role="cell">${label}</div>`;
      }));
    }
    const resultBadge = result.status ? badge(result.status, result.status === "OPTIMAL" || result.status === "FEASIBLE" ? "pass" : "") : "";
    const elapsed = val(result.duration_ms);
    const note = `${group.label || group.id} · ${span(run.start, run.end)} IST · ${run.step_minutes || 15} min slots`;
    return `<section class="panel">${header("Schedule comparison", note, resultBadge)}
      <div class="timeline-box" role="region" aria-label="Schedule table" tabindex="0">
        <div class="timeline-grid" role="table" aria-label="Schedule comparison" style="--slots:${slots};--min-width:${94 + 54 * slots}px">${grid.join("")}</div>
      </div>
      <ul class="legend" aria-label="Schedule legend"><li><i></i>Active</li><li><i class="key-standby"></i>Standby</li><li><i class="key-protected"></i>Class or preparation</li></ul>
      <p class="fine-print">${group.controllable ? "Modeled comparison covers this eligible equipment group." : "This equipment group is protected."}${elapsed == null ? "" : ` Solve time ${fmt(elapsed, 1)} ms.`}</p>
    </section>`;
  }

  function decision() {
    const recommendation = run?.recommendation || {};
    const status = styledStatus(recommendation.status);
    const label = statuses[status];
    const evidence = recommendation.reason || (status === "pending" ? "The current revision is being checked." : "Reason unavailable.");
    const review = status === "review" && recommendation.id;
    const eligible = recommendation.can_approve === true;
    const explanatory = review && !eligible ? "Confirm vacancy at the start of the proposed standby window to enable approval." : "Approvals are recorded as advice. Equipment stays under facility control.";
    return `<section class="panel status-panel ${status}" id="operator-decision" tabindex="-1">
      ${header("Operator decision", "Safety and approval state", badge(label, status))}
      <p class="decision-reason">${h(evidence)}</p>
      <dl class="decision-meta"><div><dt>Advisory window</dt><dd>${h(span(recommendation.start, recommendation.end))}</dd></div>
      <div><dt>Expires</dt><dd>${recommendation.expires_at ? `${h(time(recommendation.expires_at))} IST` : "—"}</dd></div></dl>
      ${review ? `<div class="button-row"><button type="button" class="button button-primary" data-decision="approve"${!eligible || busy ? " disabled" : ""}>Approve</button><button type="button" class="button" data-decision="decline"${busy ? " disabled" : ""}>Decline</button></div>` : ""}
      <p class="fine-print">${h(explanatory)}</p>
    </section>`;
  }

  function actions(wide = false) {
    const status = run?.recommendation?.status;
    const allowed = Array.isArray(run?.allowed_events) ? run.allowed_events : null;
    const core = ["cancel", "rebook", "confirm_vacancy"];
    if (status === "approved") core.push("observe_outcome");
    const rows = events.filter(([type]) => wide || core.includes(type)).map(([type, label, description]) => {
      const disabled = busy || status === "pending" || (allowed ? !allowed.includes(type) : type === "observe_outcome" && status !== "approved");
      return `<button type="button" class="event-button${type === "cancel" ? " primary-event" : ""}" data-event="${h(type)}"${disabled ? " disabled" : ""}><span>${h(label)}${wide ? `<small>${h(description)}</small>` : ""}</span>${arrow}</button>`;
    }).join("");
    return `<section class="panel">${header("Replay controls", wide ? "Apply one event to the current simulated run." : "Change the selected lab’s operating conditions.")}<div class="controls${wide ? " event-controls-wide" : ""}">${rows}</div>${wide ? "" : '<div class="button-row"><a class="button button-wide" href="#scenario">All scenario controls</a></div>'}</section>`;
  }

  function ratingControl() {
    const rating = groupInScope()?.active_w;
    return `<section class="panel">${header("Equipment rating test", "Start a separate run to see how a changed active rating affects the comparison.")}
     <form data-new-rating class="rating-form">
       <label><span>Assumed active draw (W)</span><input name="active_w" type="number" min="400" max="20000" step="1" required value="${val(rating) ?? 2400}"${busy ? " disabled" : ""}></label>
       <button class="button" type="submit"${busy ? " disabled" : ""}>Start new run</button>
     </form>
    </section>`;
  }

  function equipment() {
    const result = projection();
    const groups = list(run.groups);
    const timeSlot = Math.max(0, Math.floor(
      (new Date(run.as_of).valueOf() - new Date(run.start).valueOf()) / ((val(run.step_minutes) || 15) * 60000)
    ));
    const roomGroups = groups.map((group) => {
      const occupation = list(run.occupancy).find((entry) => entry.room_id === group.room_id);
      const rawStages = result.plan?.[group.id] || result.baseline?.[group.id];
      const selected = rawStages?.[Math.min(timeSlot, rawStages.length - 1)] || group.initial_state;
      const title = group.label || group.id;
      const displayRoom = group.room_id === "lab-a" ? "Teaching Lab A" : group.room_id;
      return `<article class="equipment-card">
        ${badge(group.controllable ? "Eligible equipment" : "Protected equipment", group.controllable ? "pass" : "hold")}
        <h3>${h(title)}</h3><p>${h(displayRoom)} · ${h(words(occupation?.state) || "Occupancy unknown")}</p>
        <dl class="equipment-meta"><div><dt>Modeled state</dt><dd>${h(words(selected) || "—")}</dd></div>
        <div><dt>Rated load</dt><dd>${fmt(selected === "standby" ? group.standby_w : group.active_w, 0)} W</dd></div></dl>
      </article>`;
    }).join("");
    return `<section class="panel">${header("Room and equipment", "State projected from the current simulation.")}<div class="equipment-grid">${roomGroups || '<p class="description">No equipment data is available.</p>'}</div></section>`;
  }

  function checks() {
    const validation = run.recommendation?.status === "pending" ? {} : (run.validation || {});
    const rows = list(validation.checks).map((item) => `<li><div><strong>${h(words(item.code) || "Service check")}</strong>${item.detail ? `<p>${h(item.detail)}</p>` : ""}</div>${badge(item.passed ? "Passed" : "Blocked", item.passed ? "pass" : "hold")}</li>`).join("");
    const notes = list(validation.reasons).map((reason) => `<li>${h(reason)}</li>`).join("");
    return `<section class="panel">${header("Service validation", "Independent checks for the current proposal.", validation.passed === true ? badge("Passed", "pass") : "")}
      ${rows ? `<ul class="check-list">${rows}</ul>` : '<p class="description">No validation details available.</p>'}
      ${notes && !rows ? `<ul class="description">${notes}</ul>` : ""}
    </section>`;
  }

  function sources() {
    const items = Array.isArray(run.sources)
      ? run.sources : Object.entries(run.sources || {}).map(([kind, item]) => ({kind, ...(typeof item === "object" ? item : {source:item})}));
    const rows = items.map((source) => `<li><div><strong>${h(words(source.kind))}</strong><p>${h([source.source, source.detail].filter(Boolean).join(" · "))}</p></div>${badge(words(source.status) || "Simulated", ["stale","missing","invalid","degraded"].includes(source.status) ? "hold" : "")}</li>`).join("");
    return `<section class="panel">${header("Source quality", "Inputs used by the current decision.")}
      ${rows ? `<ul class="source-list">${rows}</ul>` : '<p class="description">Source quality is unavailable for this run.</p>'}
    </section>`;
  }

  function audit(limit) {
    const items = list(run.audit).slice().reverse();
    const rows = (limit ? items.slice(0, limit) : items).map((item) => `<li>
      <time>${h(time(item.time))}</time>
      <div>${badge(words(item.stage) || "Event")}<strong>${h(item.title || "Run updated")}</strong><p>${h(item.detail)}${item.epoch != null ? ` · Revision ${h(item.epoch)}` : ""}</p></div>
      </li>`).join("");
    return `<section class="panel">${header(limit ? "Latest events" : "Decision history", "Newest event first · IST", limit ? '<a class="button button-muted" href="#evidence">Full audit</a>' : "")}
      ${rows ? `<ol class="audit-list">${rows}</ol>` : '<p class="description">No events are recorded for this run.</p>'}
    </section>`;
  }

  function advisoryHistory() {
    const rows = list(run.recommendation_history).slice().reverse().map((item) => `<li><div><strong>Revision ${h(item.epoch)}</strong><p>${h(item.reason)}</p></div>${badge(statuses[styledStatus(item.status)], styledStatus(item.status))}</li>`).join("");
    return `<section class="panel">${header("Advisory versions", "Retained decisions for the current run.")}${rows ? `<ul class="check-list">${rows}</ul>` : '<p class="description">No advisory versions are recorded yet.</p>'}</section>`;
  }

  function candidates() {
    const rows = list(projection().candidates).map((candidate) => {
      const label = candidate.group_label || candidate.label || candidate.group_id || candidate.room || "Eligible interval";
      const note = [candidate.trigger, candidate.reason, candidate.detail].find((value) => typeof value === "string");
      const interval = span(candidate.start, candidate.end);
      const amount = candidate.potential_kwh ?? candidate.savings_kwh;
      const forecastScope = val(candidate.forecast_room_kwh) == null ? "" : ` · Room forecast ${fmt(candidate.forecast_room_kwh, 2)} kWh`;
      return `<li><div><strong>${h(label)}</strong><p>${h([` ${interval}`, note].filter(Boolean).join(" · "))}${h(forecastScope)}</p></div>${amount == null ? "" : badge(`${fmt(amount)} kWh`, "pass")}</li>`;
    }).join("");
    return `<section class="panel">${header("Avoidable-load candidates", "Estimated opportunities before operator approval.")}
      ${rows ? `<ul class="source-list">${rows}</ul>` : '<p class="description">No eligible opportunities are present in this run.</p>'}
    </section>`;
  }

  function plot(data, config) {
    const points = list(data).filter((point) => val(point.kwh) != null && Number.isFinite(new Date(point.time).valueOf()));
    return {points, ...config};
  }

  function linePath(points, x, y, field = "kwh") {
    let penDown = false;
    return points.map((point, i) => {
      const value = val(point[field]);
      if (value == null) {
        penDown = false;
        return "";
      }
      const segment = `${penDown ? "L":"M"}${x(i).toFixed(2)} ${y(value).toFixed(2)}`;
      penDown = true;
      return segment;
    }).join(" ");
  }

  function chartMaximum(points) {
    const maxPoint = Math.max(...points.flatMap((p) => [Number(p.kwh), val(p.baseline_kwh) || 0, val(p.upper_kwh) || 0, val(p.lightgbm_kwh) || 0]));
    const scale = maxPoint > 0 ? Math.pow(10, Math.floor(Math.log10(maxPoint / 4))) : 0.1;
    return Math.max(0.01, Math.ceil(maxPoint / (4 * scale)) * 4 * scale);
  }

  function chart(config) {
    const {points, title, subtitle, history} = config;
    const spanLength = points.length;
    if (!spanLength) {
      return `<section class="panel">${header(title, subtitle)}<p class="description">No ${history ? "history" : "forecast"} is available for this run.</p></section>`;
    }
    const width = 730;
    const height = 220;
    const left = 46;
    const right = width - 19;
    const top = 15;
    const bottom = height - 28;
    const x = (i) => left + (i / Math.max(1, spanLength - 1)) * (right - left);
    const isVariant = (field) => points.some((p) => val(p[field]) != null && Math.abs(Number(p[field]) - Number(p.kwh)) > .0001);
    const hasBaseline = isVariant("baseline_kwh");
    const hasChallenger = isVariant("lightgbm_kwh");
    const hasBand = points.every((p) => val(p.lower_kwh) != null && val(p.upper_kwh) != null);
    const max = chartMaximum(points);
    const y = (v) => bottom - (Number(v) / max) * (bottom - top);
    const ticks = Array.from({length: 5}, (_, i) => (i / 4) * max);
    const tickDigits = max >= 4 ? 0 : max >= .4 ? 1 : 2;
    const hGrid = ticks.map((tick) => `<line class="chart-gridline" x1="${left}" y1="${y(tick)}" x2="${right}" y2="${y(tick)}"/><text x="${left - 9}" y="${y(tick) + 4}" text-anchor="end">${fmt(tick, tickDigits)}</text>`).join("");
    const tickCount = Math.min(5, spanLength);
    const tickIndexes = Array.from({length: tickCount}, (_, i) => Math.round(i * (spanLength - 1) / Math.max(1, tickCount - 1)));
    const vGrid = tickIndexes.map((i, index) => `<line class="chart-gridline" x1="${x(i)}" y1="${top}" x2="${x(i)}" y2="${bottom}"/><text x="${x(i)}" y="${bottom + 18}" text-anchor="${index === 0 ? "start" : index === tickIndexes.length - 1 ? "end" : "middle"}">${h(time(points[i].time))}</text>`).join("");
    const line = linePath(points, x, y);
    const band = hasBand ? `<polygon class="chart-band" points="${points.map((p, i) => `${x(i)},${y(p.upper_kwh)}`).concat(points.slice().reverse().map((p, i) => `${x(spanLength - 1 - i)},${y(p.lower_kwh)}`)).join(" ")}"/>` : "";
    const fill = !history && !hasBand && spanLength > 1 ? `<path class="chart-fill" d="${line} L${x(spanLength - 1)} ${bottom} L${left} ${bottom} Z"/>` : "";
    const baseline = hasBaseline ? `<path class="chart-baseline" d="${linePath(points, x, y, "baseline_kwh")}"/>` : "";
    const challenger = hasChallenger ? `<path class="chart-challenger" d="${linePath(points, x, y, "lightgbm_kwh")}"/>` : "";
    const series = `<path class="${history ? "chart-history" : "chart-series"}" d="${line}"/>`;
    const single = spanLength === 1 ? `<circle class="sample-dot" cx="${x(0)}" cy="${y(points[0].kwh)}" r="4"/>` : "";
    const tableRows = points.map((p) => `<tr><td>${h(date(p.time))} ${h(time(p.time))}</td><td>${fmt(p.kwh, 3)}</td>${hasBaseline ? `<td>${fmt(p.baseline_kwh, 3)}</td>` : ""}${hasChallenger ? `<td>${fmt(p.lightgbm_kwh, 3)}</td>` : ""}${hasBand ? `<td>${fmt(p.lower_kwh, 3)}–${fmt(p.upper_kwh, 3)}</td>` : ""}</tr>`).join("");
    return `<section class="panel">${header(title, subtitle)}
      <figure class="forecast-figure">
        <div class="forecast-chart" data-chart-id="${history ? "history" : "forecast"}">
          <svg class="chart-svg" viewBox="0 0 ${width} ${height}" role="img" aria-label="${h(title)} per interval in kWh. Detailed values follow in the data table.">
            ${hGrid}${vGrid}${band}${fill}${baseline}${challenger}${series}${single}
            <line class="sample-line" y1="${top}" y2="${bottom}" x1="${left}" x2="${left}" visibility="hidden"/>
            <circle class="sample-dot chart-sample" r="4" visibility="hidden"/>
          </svg>
          <span class="chart-tooltip" hidden></span>
        </div>
        <figcaption><ul class="legend">
          <li><i class="${history ? "key-history" : "key-forecast"}"></i>${history ? "Simulated meter history" : "Served forecast"}</li>
          ${hasBaseline ? '<li><i class="key-baseline"></i>Reference baseline</li>' : ""}
          ${hasChallenger ? '<li><i class="key-challenger"></i>LightGBM comparison</li>' : ""}
          ${hasBand ? '<li><i class="key-band"></i>Forecast interval</li>' : ""}
        </ul></figcaption>
      </figure>
      <details><summary>View interval values</summary><div class="table-scroll constrained"><table>
        <thead><tr><th>Time (IST)</th><th>kWh</th>${hasBaseline ? "<th>Baseline kWh</th>" : ""}${hasChallenger ? "<th>LightGBM kWh</th>" : ""}${hasBand ? "<th>Interval kWh</th>" : ""}</tr></thead><tbody>${tableRows}</tbody>
      </table></div></details>
    </section>`;
  }

  function handleChart(id, data) {
    const container = view.querySelector(`[data-chart-id="${id}"]`);
    const points = list(data).filter((p) => val(p.kwh) != null && Number.isFinite(new Date(p.time).valueOf()));
    if (!container || !points.length) return;
    const svg = container.querySelector("svg");
    const marker = container.querySelector(".chart-sample");
    const line = container.querySelector(".sample-line");
    const tooltip = container.querySelector(".chart-tooltip");
    const max = chartMaximum(points);
    svg.addEventListener("pointermove", (event) => {
      const matrix = svg.getScreenCTM();
      if (!matrix) return;
      const pointer = new DOMPoint(event.clientX, event.clientY).matrixTransform(matrix.inverse());
      const index = Math.max(0, Math.min(points.length - 1, Math.round(((pointer.x - 46) / 665) * (points.length - 1))));
      const point = points[index];
      const x = 46 + (index / Math.max(1, points.length - 1)) * 665;
      const y = 192 - (point.kwh / max) * 177;
      for (const attr of ["x1", "x2"]) line.setAttribute(attr, x);
      marker.setAttribute("cx", x);
      marker.setAttribute("cy", y);
      marker.setAttribute("visibility", "visible");
      line.setAttribute("visibility", "visible");
      const bounds = container.getBoundingClientRect();
      const screen = new DOMPoint(x, y).matrixTransform(matrix);
      tooltip.style.left = `${Math.max(54, Math.min(bounds.width - 54, screen.x - bounds.left))}px`;
      tooltip.style.top = `${Math.max(37, screen.y - bounds.top)}px`;
      tooltip.textContent = `${time(point.time)} · ${fmt(point.kwh, 3)} kWh`;
      tooltip.hidden = false;
    });
    svg.addEventListener("pointerleave", () => {
      marker.setAttribute("visibility", "hidden");
      line.setAttribute("visibility", "hidden");
      tooltip.hidden = true;
    });
  }

  function energy() {
    const prediction = forecastProjection();
    return `${intro("Energy intelligence", "Trace interval estimates from the simulated campus model. Public meter benchmarks are reported separately.")}
      ${prediction.fallback_reason ? `<p class="panel-note">${h(prediction.fallback_reason)}</p>` : ""}
      ${chart(plot(prediction.points, {
        title: "Current-plan forecast",
        subtitle: `${prediction.model || "Forecast engine"} · ${prediction.step_minutes || 15} min intervals · kWh · Issued ${time(prediction.origin)} IST`,
      }))}
      ${chart(plot(prediction.history, {
        title: "Recent demand",
        subtitle: "Simulated meter input · kWh per interval",
        history: true,
      }))}
      ${sources()}`;
  }

  function outcome() {
    const result = run.outcome;
    const accounting = evidence?.accounting;
    const estimated = projection().estimated_inr ?? projection().savings_inr ?? projection().modeled_inr;
    const label = result?.label || "Simulated meter verification";
    const note = result ? "Meter readings in this replay use simulated equipment power and runtime." : "No simulated outcome has been recorded for this run.";
    const measured = result ? `<dl class="decision-meta"><div><dt>Observed in simulation</dt><dd>${fmt(result.observed_kwh, 3)} kWh</dd></div><div><dt>Difference versus baseline</dt><dd>${fmt(result.difference_kwh, 3)} kWh</dd></div></dl>` : "";
    const amount = val(estimated);
    const monetary = amount == null && val(accounting?.tariff_inr_per_kwh) != null && val(projection().savings_kwh) != null
      ? Number(accounting.tariff_inr_per_kwh) * Number(projection().savings_kwh) : amount;
    const tariff = val(monetary) == null ? "" : `<p class="fine-print">Illustrative avoided cost ${h(new Intl.NumberFormat("en-IN", {style:"currency", currency:"INR"}).format(monetary))}. ${h(accounting?.tariff_source || "Assumed rate.")}</p>`;
    return `<section class="panel">${header(label)}<p class="description">${h(note)}</p>${measured}${tariff}</section>`;
  }

  function rowMetrics(entries) {
    if (Array.isArray(entries)) return entries.filter((item) => item && typeof item === "object");
    if (!entries || typeof entries !== "object") return [];
    return Object.entries(entries).filter(([, value]) => value && typeof value === "object" && !Array.isArray(value))
      .map(([model, value]) => ({model, ...value}));
  }

  function bench() {
    if (!evidence) {
      const note = evidenceFailure ? "The evidence endpoint could not be loaded." : "Loading saved evidence…";
      return `<section class="panel">${header("Benchmark evidence")}<p class="description">${note}</p>${evidenceFailure ? '<button class="button retry" type="button" data-refresh-evidence>Retry evidence</button>' : ""}</section>`;
    }
    const forecasts = evidence.forecast_benchmark || {};
    const policies = evidence.policy_benchmark || {};
    const fr = rowMetrics(forecasts.pooled?.test || forecasts.summary || forecasts.rows);
    const forecastRows = fr.map((item) => `<tr><td class="wrap">${h(item.model || item.method || item.meter || "Model")}</td><td>${fmt(item.mae ?? item.mae_kwh, 3)}</td><td>${fmt(item.rmse ?? item.rmse_kwh, 3)}</td><td>${fmt(item.wape_percent ?? item.wape_pct ?? item.wape, 2)}</td></tr>`).join("");
    const policyRows = list(policies.rows).map((item) => `<tr><td class="wrap">${h(item.scenario || "Scenario")}</td><td class="wrap">${h(item.policy || "Policy")}</td><td>${fmt(item.baseline_kwh, 2)}</td><td>${fmt(item.plan_kwh ?? item.optimized_kwh, 2)}</td><td>${fmt(item.savings_kwh, 2)}</td><td>${item.passed != null ? h(item.passed ? "Passed" : "Blocked") : "—"}</td></tr>`).join("");
    const validation = forecasts.chronological_target_windows?.test;
    const forecastScope = validation ? `${validation.origins_per_meter} daily forecast origins per meter · ${list(forecasts.meters).length} meters · native hourly targets` : "Held-out electricity meter benchmark.";
    return `<div class="layout layout-balanced">
      <section class="panel">${header("Public meter forecasting", forecasts.dataset || forecasts.source || forecastScope, forecastRows ? badge("Held-out test", "pass") : "")}
      ${forecastRows ? `<div class="table-scroll"><table><thead><tr><th>Method</th><th>MAE (kWh)</th><th>RMSE (kWh)</th><th>WAPE (%)</th></tr></thead><tbody>${forecastRows}</tbody></table></div><p class="fine-print">${h(forecastScope)}</p>` : '<p class="description">No scored forecast metrics are available.</p>'}</section>
      <section class="panel">${header("Policy comparison", "Modeled energy under simulated operating cases.", policies.status ? badge(words(policies.status)) : "")}
      ${policyRows ? `<div class="table-scroll constrained"><table><thead><tr><th>Scenario</th><th>Policy</th><th>Baseline kWh</th><th>Plan kWh</th><th>Difference kWh</th><th>Validation</th></tr></thead><tbody>${policyRows}</tbody></table></div><p class="fine-print">${h(policies.canonical_tie)}</p>` : '<p class="description">No scored policy comparisons are available.</p>'}</section>
      </div>`;
  }

  function scenario() {
    return `${intro("Scenario lab", "Replay changes to Teaching Lab A’s timetable, occupancy and protected work. Reset creates a separate run.")}
      <div class="layout"><div class="stack">${actions(true)}${timeline()}${equipment()}</div><div class="stack">${decision()}${ratingControl()}${audit(4)}</div></div>`;
  }

  function command() {
    return `${hero()}${metrics()}
      <div class="layout"><div class="stack">${timeline()}${equipment()}${candidates()}</div><div class="stack">${decision()}${actions()}${audit(3)}</div></div>`;
  }

  function evidenceView() {
    return `${intro("Evidence & audit", "Review provenance, constraint checks and the full decision trail.")}
      ${bench()}<div class="layout"><div class="stack">${audit()}${advisoryHistory()}${outcome()}</div><div class="stack">${checks()}${sources()}</div></div>`;
  }

  function render({focusTitle = false} = {}) {
    const active = document.activeElement;
    const event = active?.dataset?.event;
    const choice = active?.dataset?.decision;
    const restore = active?.hasAttribute?.("data-refresh");
    for (const anchor of document.querySelectorAll("[data-view]")) {
      if (anchor.dataset.view === section) anchor.setAttribute("aria-current", "page");
      else anchor.removeAttribute("aria-current");
    }
    $("#breadcrumb").textContent = names[section];
    view.setAttribute("aria-busy", busy ? "true" : "false");
    reset.disabled = busy;
    if (!run) {
      view.innerHTML = `<section class="panel panel-loading"><h1 id="page-title" tabindex="-1">${busy ? "Loading LabShift" : "Open a campus replay"}</h1><p>${busy ? "Reading the latest simulated lab decision." : "Start the backend and refresh to load the workspace."}</p>${busy ? "" : '<button type="button" class="button retry" data-refresh>Refresh workspace</button>'}</section>`;
      return;
    }
    const pending = run.recommendation?.status === "pending" ? `<div class="notice" role="status">Keep the existing equipment state until this revision is checked. <button class="button button-muted" type="button" data-recompute${busy ? " disabled" : ""}>Recompute decision</button> <button class="button button-muted" type="button" data-refresh${busy ? " disabled" : ""}>Refresh status</button></div>` : "";
    const body = {command, energy, scenario, evidence: evidenceView}[section]();
    view.innerHTML = pending + body;
    if (section === "energy") {
      handleChart("history", forecastProjection().history);
      handleChart("forecast", forecastProjection().points);
    }
    if (focusTitle) $("#page-title")?.focus({preventScroll: true});
    else if (!busy && event) view.querySelector(`[data-event="${event}"]:not([disabled])`)?.focus({preventScroll: true});
    else if (!busy && choice) view.querySelector(`[data-decision="${choice}"]:not([disabled])`)?.focus({preventScroll: true});
    else if (!busy && restore) view.querySelector("[data-refresh]:not([disabled])")?.focus({preventScroll: true});
  }

  async function fetchEvidence() {
    if (evidenceLoading) return;
    evidenceFailure = false;
    evidenceLoading = true;
    try {
      evidence = await api("/api/evidence");
    } catch {
      evidenceFailure = true;
    } finally {
      evidenceLoading = false;
      if (section === "evidence") render();
    }
  }

  async function execute(task, {refreshOnConflict = false} = {}) {
    if (busy) return;
    const button = document.activeElement;
    const event = button?.dataset?.event;
    const decision = button?.dataset?.decision;
    const retry = button?.hasAttribute?.("data-refresh");
    busy = true;
    setError();
    render();
    try {
      run = runFrom(await task());
      announce(run.recommendation?.reason || "Run updated.");
    } catch (error) {
      if ((error.status === 409 || error.status >= 500 || error.status == null) && refreshOnConflict) {
        try {
          run = runFrom(await api("/api/runs/current"));
        } catch {
          // Keep the last successful view visible if refreshing fails.
        }
      }
      setError(error.message || "The request could not be completed.");
    } finally {
      busy = false;
      render();
      if (event) view.querySelector(`[data-event="${event}"]:not([disabled])`)?.focus({preventScroll: true});
      else if (decision) (view.querySelector(`[data-decision="${decision}"]:not([disabled])`) || $("#operator-decision"))?.focus({preventScroll: true});
      else if (retry) (view.querySelector("[data-refresh]:not([disabled])") || $("#page-title"))?.focus({preventScroll: true});
    }
  }

  function key() {
    return globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`;
  }

  async function latest() {
    try {
      return await api("/api/runs/current");
    } catch (error) {
      if (error.status !== 404) throw error;
      return api("/api/runs", {});
    }
  }

  reset.addEventListener("click", () => execute(() => api("/api/runs", {})));
  view.addEventListener("submit", (event) => {
    if (!event.target.matches("form[data-new-rating]")) return;
    event.preventDefault();
    if (event.target.reportValidity()) {
      const active_w = Number(new FormData(event.target).get("active_w"));
      execute(() => api("/api/runs", {active_w}));
    }
  });
  view.addEventListener("click", (event) => {
    const button = event.target.closest("button");
    if (!button || button.disabled) return;
    const type = button.dataset.event;
    const stillValid = Boolean(run?.id);
    if (stillValid && type) {
      const body = {type, key: key(), expected_epoch: run.epoch};
      execute(() => api(`/api/runs/${encodeURIComponent(run.id)}/events`, body), {refreshOnConflict: true});
    } else if (stillValid && button.dataset.decision) {
      const body = {decision: button.dataset.decision, recommendation_id: run.recommendation.id, expected_epoch: run.epoch, key: key()};
      execute(() => api(`/api/runs/${encodeURIComponent(run.id)}/decisions`, body), {refreshOnConflict: true});
    } else if (stillValid && button.hasAttribute("data-recompute")) {
      execute(() => api(`/api/runs/${encodeURIComponent(run.id)}/recompute`, {}), {refreshOnConflict: true});
    } else if (button.hasAttribute("data-refresh")) {
      execute(latest);
    } else if (button.hasAttribute("data-refresh-evidence")) {
      fetchEvidence();
    }
  });

  window.addEventListener("hashchange", () => {
    const destination = window.location.hash.slice(1);
    if (!Object.hasOwn(names, destination)) return;
    section = destination;
    window.scrollTo(0, 0);
    render({focusTitle: true});
    if (section === "evidence" && !evidence) fetchEvidence();
  });

  busy = false;
  execute(latest);
  if (section === "evidence") fetchEvidence();
})();
