(() => {
  "use strict";
  // The same-origin request, workspace navigation, and audit rendering
  // patterns are adapted from MARTIAN CampusFlow prototype/static/app.js.
  const $ = (selector) => document.querySelector(selector);
  const view = $("#view");
  const reset = $("#reset");
  const refresh = $("#refresh");
  const notice = $("#error");
  const navigation = $(".rail-nav");
  const names = {
    command: "Command Center",
    campus: "Campus Operations",
    monitoring: "Live Monitoring",
    twin: "Digital Twin",
    energy: "Energy Intelligence",
    optimization: "Optimization Studio",
    decisions: "Decision Center",
    scenario: "Scenario Lab",
    evidence: "Impact & Evidence",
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
  let opsTab = "timetable";
  let activeRoomId = "";
  let activeBookingId = "";
  let activeGroupId = "";
  let forecastRoomId = "";
  let vision = null;
  let visionLoading = false;
  let operatorRequired = false;
  let operatorKey = "";
  let dirtyForm = false;
  let generation = 0;
  let polling = false;
  const campusUI = window.createLabShiftCampus({h, fmt, time, span, list, val, words, badge, header, intro});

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

  function setFeedback(message = "") {
    const target = $("#feedback");
    target.textContent = message;
    target.hidden = !message;
  }

  function needsOperator() {
    return operatorRequired && !operatorKey;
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
      if (operatorKey) options.headers["X-Operator-Key"] = operatorKey;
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
    return run?.recommendation?.status === "pending" ? {} : (
      (section === "energy" && run?.forecast_by_room?.[forecastRoomId]) || run?.forecast || {}
    );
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
        <p class="eyebrow">Campus energy operations · simulated replay</p>
        <h1 id="page-title" tabindex="-1">${h(run.scenario || "Teaching Lab A")}</h1>
        <div class="hero-meta"><span><i class="status-dot" aria-hidden="true"></i>${h(date(run.as_of))} · ${h(time(run.as_of))} IST</span><span>${h(span(run.start, run.end))} comparison</span></div>
      </div>
      <div class="hero-data">
        <small>Modeled energy difference</small>
        <strong>${fmt(saving)}<span>kWh</span></strong>
        <small class="hero-unit">Current plan versus proposed plan</small>
      </div>
    </section>`;
  }

  function operationsBrief(forecast) {
    const now = Date.parse(run.as_of);
    const rooms = new Set(list(run.groups).filter((group) => list(run.comparison_groups).includes(group.id)).map((group) => group.room_id));
    const bookings = list(run.bookings).filter((item) => item.status === "scheduled" && Date.parse(item.end) > now && rooms.has(item.room_id));
    const next = bookings.slice().sort((a, b) => Date.parse(a.start) - Date.parse(b.start))[0];
    const preparingAt = next ? new Date(Date.parse(next.start) - Number(next.prep_minutes || 0) * 60000) : null;
    const points = list(forecast.points).filter((point) => val(point.kwh) != null);
    const step = val(forecast.step_minutes) || 15;
    const peak = points.reduce((highest, point) => !highest || Number(point.kwh) > Number(highest.kwh) ? point : highest, null);
    const meter = list(forecast.history).filter((point) => val(point.kwh) != null).at(-1);
    const status = styledStatus(run.recommendation?.status);
    const sourceRows = serviceSources();
    const current = sourceRows.filter((source) => source.status === "current").length;
    const nextAt = next && Date.parse(next.start) <= now ? "Class in progress" : next ? `${time(next.start)} IST` : "No upcoming booking";
    return `<section class="operations-brief" aria-label="Campus operating brief">
      <article><h2>Decision</h2>${badge(statuses[status], status)}<p>${h(status === "review" ? "Operator review required" : status === "approved" ? "Recorded operator advice" : "Keep the operating plan")}</p></article>
      <article><h2>Academic service</h2><strong>${h(nextAt)}</strong><p>${next ? h(`${campusUI.roomName(run, next.room_id)} · prep from ${time(preparingAt)} IST`) : "Scheduled service stays protected"}</p></article>
      <article><h2>Room meter demand</h2><strong>${peak ? `${fmt(Number(peak.kwh) * 60 / step, 2)} kW` : "Forecast pending"}</strong><p>${peak ? h(`Forecast peak · ${time(peak.time)} IST`) : "Waiting for interval estimates"}${meter ? h(` · last simulated ${fmt(Number(meter.kwh) * 60 / step, 2)} kW`) : ""}</p></article>
      <article><h2>Data reliability</h2><strong>${sourceRows.length ? `${current} of ${sourceRows.length} current` : "Source check pending"}</strong><p>Simulated campus inputs</p></article>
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

  function timeline(group = groupInScope()) {
    const result = projection();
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
      <p class="fine-print">${group.controllable ? "This timeline shows one equipment group in the modeled comparison." : "This equipment group is protected."}${elapsed == null ? "" : ` Solve time ${fmt(elapsed, 1)} ms.`}</p>
    </section>`;
  }

  function decision() {
    const recommendation = run?.recommendation || {};
    const status = styledStatus(recommendation.status);
    const label = statuses[status];
    const evidence = recommendation.reason || (status === "pending" ? "The current revision is being checked." : "Reason unavailable.");
    const review = status === "review" && recommendation.id;
    const eligible = recommendation.can_approve === true;
    const unableToWrite = busy || needsOperator();
    const explanatory = review && !eligible ? "Confirm vacancy at the start of the proposed standby window to enable approval." : "Approvals are recorded as advice. Equipment stays under facility control.";
    const revisionEvents = list(run.audit).filter((entry) => entry.epoch === run.epoch).reverse();
    const invalidated = revisionEvents.some((entry) => entry.stage === "Invalidate");
    const cause = revisionEvents.find((entry) => entry.stage === "Observe")?.title;
    const reversal = (status === "hold" || status === "pending") && invalidated;
    return `<section class="panel status-panel ${status}" id="operator-decision" tabindex="-1">
      ${header("Operator decision", "Safety and approval state", badge(label, status))}
      ${reversal ? `<p class="decision-reversal"><strong>Previous advisory invalidated</strong><span>${cause ? `${h(cause)} · ` : ""}<a href="#decisions">Decision history</a></span></p>` : ""}
      <p class="decision-reason">${h(evidence)}</p>
      <dl class="decision-meta"><div><dt>Advisory window</dt><dd>${h(span(recommendation.start, recommendation.end))}</dd></div>
      <div><dt>Expires</dt><dd>${recommendation.expires_at ? `${h(time(recommendation.expires_at))} IST` : "—"}</dd></div></dl>
      ${review ? `<div class="button-row"><button type="button" class="button button-primary" data-decision="approve"${!eligible || unableToWrite ? " disabled" : ""}>Approve</button><button type="button" class="button" data-decision="decline"${unableToWrite ? " disabled" : ""}>Decline</button></div>` : ""}
      ${status === "approved" ? '<div class="button-row"><a class="button button-muted" href="#campus" data-ops-link="labs">Open lab requests</a></div>' : ""}
      <p class="fine-print">${h(explanatory)}</p>
    </section>`;
  }

  function actions(wide = false) {
    const status = run?.recommendation?.status;
    const allowed = Array.isArray(run?.allowed_events) ? run.allowed_events : null;
    const core = ["cancel", "rebook", "confirm_vacancy"];
    if (status === "approved") core.push("observe_outcome");
    const rows = events.filter(([type]) => wide || core.includes(type)).map(([type, label, description]) => {
      const disabled = busy || needsOperator() || status === "pending" || (allowed ? !allowed.includes(type) : type === "observe_outcome" && status !== "approved");
      return `<button type="button" class="event-button${type === "cancel" ? " primary-event" : ""}" data-event="${h(type)}"${disabled ? " disabled" : ""}><span>${h(label)}${wide ? `<small>${h(description)}</small>` : ""}</span>${arrow}</button>`;
    }).join("");
    return `<section class="panel">${header("Replay controls", wide ? "Apply one event to the current simulated run." : "Change the selected lab’s operating conditions.")}<div class="controls${wide ? " event-controls-wide" : ""}">${rows}</div>${wide ? "" : '<div class="button-row"><a class="button button-wide" href="#scenario">All scenario controls</a></div>'}</section>`;
  }

  function ratingControl() {
    const rating = groupInScope()?.active_w;
    const disabled = busy || needsOperator() ? " disabled" : "";
    return `<section class="panel">${header("Start a scenario", "A new run keeps the previous scenario history available in the database.")}
     <form data-new-rating class="rating-form">
       <label><span>Scenario scope</span><select name="scenario"${disabled}><option value="standard">Teaching Lab A</option><option value="multi-room">Multi-room campus</option><option value="coordinated-demand">Coordinated demand</option></select></label>
       <label><span>Assumed active draw (W)</span><input name="active_w" type="number" min="400" max="20000" step="1" required value="${val(rating) ?? 2400}"${disabled}></label>
       <button class="button" type="submit"${disabled}>Start new run</button>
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
      const proposed = result.plan?.[group.id];
      const proposedState = proposed?.[Math.min(timeSlot, proposed.length - 1)];
      const title = group.label || group.id;
      const displayRoom = group.room_id === "lab-a" ? "Teaching Lab A" : group.room_id;
      return `<article class="equipment-card">
        ${badge(group.controllable ? "Eligible equipment" : "Protected equipment", group.controllable ? "pass" : "hold")}
        <h3>${h(title)}</h3><p>${h(displayRoom)} · ${h(words(occupation?.state) || "Occupancy unknown")}</p>
        <dl class="equipment-meta"><div><dt>Observed state</dt><dd>${h(words(group.initial_state) || "—")}</dd></div>
        <div><dt>Proposed state</dt><dd>${h(words(proposedState) || "—")}</dd></div>
        <div><dt>Rated observed load</dt><dd>${fmt(group.initial_state === "standby" ? group.standby_w : group.active_w, 0)} W</dd></div>
        <div><dt>Execution</dt><dd>${run.outcome ? "Replay recorded" : "Advisory only"}</dd></div></dl>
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

  function serviceSources() {
    return Array.isArray(run.sources)
      ? run.sources : Object.entries(run.sources || {}).map(([kind, item]) => ({kind, ...(typeof item === "object" ? item : {source:item})}));
  }

  function sources() {
    const rows = serviceSources().map((source) => `<li><div><strong>${h(words(source.kind))}</strong><p>${h([source.source, source.detail].filter(Boolean).join(" · "))}</p></div>${badge(words(source.status) || "Simulated", ["stale","missing","invalid","degraded"].includes(source.status) ? "hold" : "")}</li>`).join("");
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
      const priority = val(candidate.priority) == null ? "" : `#${fmt(candidate.priority, 0)} · `;
      const demand = val(candidate.forecast_peak_kw) == null ? "" : ` · Forecast peak ${fmt(candidate.forecast_peak_kw, 2)} kW`;
      return `<li><div><strong>${h(priority + label)}</strong><p>${h([interval, note].filter(Boolean).join(" · ") + forecastScope + demand)}</p></div>${amount == null ? "" : badge(`${fmt(amount)} kWh`, "pass")}</li>`;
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
    const options = Object.keys(run.forecast_by_room || {}).map((id) => `<option value="${h(id)}"${id === forecastRoomId ? " selected" : ""}>${h(campusUI.roomName(run, id))}</option>`).join("");
    const filter = options ? `<label class="scope-selector"><span>Meter scope</span><select data-forecast-room><option value=""${!forecastRoomId ? " selected" : ""}>Current forecast view</option>${options}</select></label>` : "";
    return `${intro("Energy Intelligence", "Trace interval estimates from the simulated campus model. Public meter benchmarks are reported separately.")}
      ${filter}
      ${forecastMethod(prediction)}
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

  function forecastMethod(prediction) {
    if (!prediction.model) return "";
    const selection = prediction.selection || {};
    const reliability = prediction.reliability || {};
    const coverage = reliability.calibration_coverage_percent;
    return `<section class="panel">${header("Forecast method", "Model selection and interval reliability")}
      <dl class="decision-meta forecast-facts">
        <div><dt>Selected method</dt><dd>${h(prediction.model)}</dd></div>
        <div><dt>Horizon</dt><dd>${list(prediction.points).length} × ${fmt(prediction.step_minutes || 15, 0)} min</dd></div>
        <div><dt>Selection MAE</dt><dd>${val(selection.scored_mae_kwh) == null ? "Unscored" : `${fmt(selection.scored_mae_kwh, 3)} kWh`}</dd></div>
        <div><dt>Calibration coverage</dt><dd>${val(coverage) == null ? "Unavailable" : `${fmt(coverage, 1)}%`}</dd></div>
      </dl>
      <p class="description">${h(selection.rationale || prediction.fallback_reason || "The replay supplies forecast inputs at their recorded issue time.")}</p>
      ${reliability.method ? `<p class="fine-print">${h(reliability.method)}</p>` : ""}
    </section>`;
  }

  function outcome() {
    const result = run.outcome;
    const label = result?.label || "Simulated meter verification";
    const note = result ? (result.coverage ? `Interval source ${result.origin}. Coverage ${result.coverage.received}/${result.coverage.expected}. ${result.status === "complete" ? "The comparison window is complete." : "The difference requires full interval coverage."}` : "Meter readings in this replay use simulated equipment power and runtime.") : "No simulated outcome has been recorded for this run.";
    const measured = result ? `<dl class="decision-meta"><div><dt>Recorded energy</dt><dd>${fmt(result.observed_kwh, 3)} kWh</dd></div><div><dt>Difference versus baseline</dt><dd>${val(result.difference_kwh) == null ? "Awaiting full coverage" : `${fmt(result.difference_kwh, 3)} kWh`}</dd></div></dl>` : "";
    return `<section class="panel">${header(label)}<p class="description">${h(note)}</p>${measured}</section>`;
  }

  function rowMetrics(entries) {
    if (Array.isArray(entries)) return entries.filter((item) => item && typeof item === "object");
    if (!entries || typeof entries !== "object") return [];
    return Object.entries(entries).filter(([, value]) => value && typeof value === "object" && !Array.isArray(value))
      .map(([model, value]) => ({model, ...value}));
  }

  function forecastEvidenceTable(entries) {
    const rows = rowMetrics(entries).map((item) => `<tr><td class="wrap">${h(item.model || item.method || item.meter || "Model")}</td><td>${fmt(item.mae ?? item.mae_kwh, 3)}</td><td>${fmt(item.rmse ?? item.rmse_kwh, 3)}</td><td>${fmt(item.wape_percent ?? item.wape_pct ?? item.wape, 2)}</td></tr>`).join("");
    return rows ? `<div class="table-scroll" role="region" aria-label="Forecast error comparison" tabindex="0"><table><thead><tr><th>Method</th><th>MAE (kWh)</th><th>RMSE (kWh)</th><th>WAPE (%)</th></tr></thead><tbody>${rows}</tbody></table></div>` : "";
  }

  function bench() {
    if (!evidence) {
      const note = evidenceFailure ? "The evidence endpoint could not be loaded." : "Loading saved evidence…";
      return `<section class="panel">${header("Benchmark evidence")}<p class="description">${note}</p>${evidenceFailure ? '<button class="button retry" type="button" data-refresh-evidence>Retry evidence</button>' : ""}</section>`;
    }
    const forecasts = evidence.forecast_benchmark || {};
    const policies = evidence.policy_benchmark || {};
    const forecastTable = forecastEvidenceTable(forecasts.pooled?.test || forecasts.summary || forecasts.rows);
    const policyRows = list(policies.rows).map((item) => `<tr><td class="wrap">${h(item.scenario || "Scenario")}</td><td class="wrap">${h(item.policy || "Policy")}</td><td>${fmt(item.baseline_kwh, 2)}</td><td>${fmt(item.plan_kwh ?? item.optimized_kwh, 2)}</td><td>${fmt(item.savings_kwh, 2)}</td><td>${item.passed != null ? h(item.passed ? "Passed" : "Blocked") : "—"}</td></tr>`).join("");
    const validation = forecasts.chronological_target_windows?.test;
    const forecastScope = validation ? `${validation.origins_per_meter} daily forecast origins per meter · ${list(forecasts.meters).length} meters · native hourly targets` : "Held-out electricity meter benchmark.";
    const review = evidence.forecast_review;
    const reviewTable = forecastEvidenceTable(review?.pooled?.holdout);
    return `<div class="layout layout-balanced">
      <section class="panel">${header("Public meter forecasting", forecasts.dataset || forecasts.source || forecastScope)}
      ${forecastTable || '<p class="description">No scored forecast metrics are available.</p>'}
      ${forecastTable ? `<p class="fine-print">Original held-out test · ${h(forecastScope)}</p>` : ""}
      ${reviewTable ? `<details open><summary>Chronological follow-up · ${h(review.holdout_samples_per_model)} holdout intervals per method</summary>${reviewTable}
        <p class="fine-print">Holdout ${h(review.windows?.holdout?.start)} through ${h(review.windows?.holdout?.end_exclusive)} (exclusive). ${h(review.scope || "")}</p>
        <details><summary>Evaluation protocol</summary><p class="fine-print">${h(review.protocol)}</p></details></details>` : ""}</section>
      <section class="panel">${header("Policy comparison", "Modeled energy under simulated operating cases.", val(policies.scenario_count) != null ? badge(`${policies.scenario_count} scenarios`) : "")}
      ${policyRows ? `<div class="table-scroll constrained"><table><thead><tr><th>Scenario</th><th>Policy</th><th>Baseline kWh</th><th>Plan kWh</th><th>Difference kWh</th><th>Validation</th></tr></thead><tbody>${policyRows}</tbody></table></div><p class="fine-print">${h(policies.canonical_tie)}</p>` : '<p class="description">No scored policy comparisons are available.</p>'}</section>
      </div>`;
  }

  function runtimeEvidence() {
    const benchmark = evidence?.operational_benchmark;
    if (!benchmark || benchmark.status !== "executed") return "";
    const rows = list(benchmark.rows).map((row) => `<tr><td class="wrap">${h(row.case)}</td><td>${fmt(row.samples, 0)}</td><td>${fmt(row.median_ms, 2)}</td><td>${fmt(row.p95_ms, 2)}</td><td>${h(row.result)}</td></tr>`).join("");
    return rows ? `<section class="panel">${header("Operational response times", benchmark.source || "Local workflow benchmark.")}
      <div class="table-scroll constrained"><table><thead><tr><th>Workflow</th><th>Samples</th><th>Median (ms)</th><th>p95 (ms)</th><th>Check</th></tr></thead><tbody>${rows}</tbody></table></div>
      <p class="fine-print">${h(benchmark.scope)}${benchmark.platform ? ` Platform: ${h(benchmark.platform)}.` : ""}</p></section>` : "";
  }

  function releaseEvidence() {
    const result = evidence?.release_tests;
    if (val(result?.total) == null) return "";
    return `<section class="panel">${header("Release regression tests", result.scope)}
      <dl class="decision-meta forecast-facts"><div><dt>Passed</dt><dd>${fmt(result.passed, 0)}</dd></div>
        <div><dt>Failed</dt><dd>${fmt(result.failed, 0)}</dd></div><div><dt>Skipped</dt><dd>${fmt(result.skipped, 0)}</dd></div>
        <div><dt>Duration</dt><dd>${fmt(result.duration_seconds, 2)} s</dd></div></dl>
    </section>`;
  }

  function optimizationEvidence() {
    const experiment = evidence?.optimization_benchmark;
    const rows = list(experiment?.rows).map((item) => `<tr><td class="wrap">${h(item.policy)}</td><td>${fmt(item.plan_kwh, 3)}</td><td>${fmt(item.savings_kwh, 3)}</td><td>${fmt(item.peak_kw, 3)}</td><td>${fmt(item.service_violations, 0)}</td><td>${fmt(item.constraint_violations, 0)}</td><td>${fmt(item.duration_ms, 2)}</td><td>${h(item.status)}</td></tr>`).join("");
    if (!rows) return "";
    const ablation = experiment.ablation;
    const sensitivity = experiment.sensitivity;
    const perturbations = list(sensitivity?.rows).map((item) => `<tr><td>${fmt(item.additional_1545_kw,2)}</td><td>${fmt(item.energy_kwh,3)}</td><td>${fmt(item.equipment_only_peak_kw,3)}</td><td>${fmt(item.forecast_peak_kw,3)}</td><td>${item.validated ? "Passed" : "Blocked"}</td></tr>`).join("");
    return `<section class="panel">${header("Coordinated demand comparison", "Synthetic shared-circuit case. Every policy uses identical service constraints.")}
      <div class="table-scroll" role="region" aria-label="Optimization policy comparison" tabindex="0">
        <table><thead><tr><th>Policy</th><th>Plan kWh</th><th>Saved kWh</th><th>Peak kW</th><th>Service violations</th><th>Other violations</th><th>Runtime (ms)</th><th>Result</th></tr></thead><tbody>${rows}</tbody></table>
      </div>
      ${ablation ? `<div class="panel-note ablation-note"><strong>Forecast ablation</strong><p>${h(ablation.interpretation)}</p>
        <p>Forecast-aware ${fmt(ablation.forecast_plan_kwh,3)} kWh / ${fmt(ablation.forecast_peak_kw,3)} kW peak · Equipment-only ${fmt(ablation.equipment_only_plan_kwh,3)} kWh / ${fmt(ablation.equipment_only_peak_kw,3)} kW peak.</p></div>` : ""}
      ${perturbations ? `<details><summary>Demand sensitivity · ${list(sensitivity.rows).length} simulated levels</summary><p class="fine-print">${h(sensitivity.scope)}</p>
        <div class="table-scroll" role="region" aria-label="Demand sensitivity results" tabindex="0"><table>
          <thead><tr><th>Added load (kW)</th><th>Plan kWh</th><th>Equipment-only peak (kW)</th><th>Forecast-aware peak (kW)</th><th>Validation</th></tr></thead>
          <tbody>${perturbations}</tbody></table></div></details>` : ""}
    </section>`;
  }

  function demandComparison() {
    const result = projection();
    const demand = result.demand;
    if (!demand || !list(demand.baseline_kw).length) return "";
    const peak = Math.max(1, ...list(demand.baseline_kw), ...list(demand.plan_kw));
    const start = Date.parse(run.start);
    const duration = (val(run.step_minutes) || 15) * 60000;
    const rows = demand.baseline_kw.map((baseline, index) => {
      const planned = demand.plan_kw?.[index];
      const bars = [baseline, planned].map((value) => val(value) == null ? "<i></i>" :
        `<i style="--bar-width:${Math.max(0, Math.min(100, Number(value) / peak * 100))}%"></i>`).join("");
      return `<tr><th scope="row">${h(time(new Date(start + index * duration)))}</th><td>${fmt(demand.background_kw?.[index],2)}</td><td>${fmt(baseline,2)}</td><td>${fmt(planned,2)}</td><td class="demand-bars" aria-hidden="true">${bars}</td></tr>`;
    }).join("");
    const proof = [result.energy_optimal === true ? "Energy optimum proved" : "",
      result.peak_optimal === true ? "Peak optimum proved at minimum energy" : ""].filter(Boolean).join(" · ");
    return `<section class="panel">${header("Shared demand by interval", "15-minute average, modeled kW")}
      <dl class="decision-meta"><div><dt>Current peak</dt><dd>${fmt(demand.baseline_peak_kw, 3)} kW</dd></div><div><dt>Proposed peak</dt><dd>${fmt(demand.plan_peak_kw, 3)} kW</dd></div></dl>
      <div class="table-scroll" role="region" aria-label="Shared demand interval comparison" tabindex="0"><table class="demand-table">
      <thead><tr><th>IST</th><th>Background</th><th>Current</th><th>Proposed</th><th aria-hidden="true">Comparison</th></tr></thead><tbody>${rows}</tbody></table></div>
      ${demand.comparison_scope ? `<p class="fine-print">${h(demand.comparison_scope)}</p>` : ""}
      <p class="fine-print">${demand.forecast_used ? "Forecasted background informs the peak-demand objective." : "The demand objective uses equipment load alone."}${proof ? ` ${h(proof)}.` : ""}</p>
    </section>`;
  }

  function impact() {
    const result = projection();
    const assumptions = result.impact || evidence?.impact_assumptions || evidence?.accounting;
    const energy = val(result.savings_kwh);
    if (!assumptions || energy == null) return "";
    const tariff = val(assumptions.tariff_inr_per_kwh);
    const factor = val(assumptions.kg_co2e_per_kwh);
    const cost = val(assumptions.modeled_inr ?? result.modeled_inr) ?? (tariff == null ? null : energy * tariff);
    const carbon = val(assumptions.modeled_kg_co2e) ?? (factor == null ? null : energy * factor);
    const currency = new Intl.NumberFormat("en-IN", {style:"currency", currency:"INR"});
    return `<section class="panel">${header("Modeled impact", "Current comparison window and eligible equipment")}
      <dl class="decision-meta forecast-facts"><div><dt>Energy difference</dt><dd>${fmt(energy, 3)} kWh</dd></div>
        ${cost == null ? "" : `<div><dt>Gross electricity cost</dt><dd>${h(currency.format(cost))}</dd></div>`}
        ${carbon == null ? "" : `<div><dt>Illustrative carbon</dt><dd>${fmt(carbon, 3)} kg CO₂e</dd></div>`}
      </dl>
      <p class="description">${h([tariff == null ? "" : `${currency.format(tariff)} per kWh`, factor == null ? "" : `${fmt(factor, 3)} kg CO₂e per kWh`, assumptions.scope].filter(Boolean).join(" · "))}</p>
      <p class="fine-print">${h(assumptions.provenance || assumptions.tariff_source || "Illustrative assumptions.")} The estimate excludes implementation, maintenance and demand-charge costs.</p>
      <p class="fine-print"><strong>Campus pilot.</strong> Map two to four teaching labs to an agreed meter, confirm equipment and preparation rules with facilities, and compare complete intervals under human review.</p>
    </section>`;
  }

  function scenario() {
    return `${intro("Scenario Lab", "Replay booking changes, occupancy shifts, and data faults. Start a new run to compare a larger room scope.")}
      <div class="layout"><div class="stack">${actions(true)}${timeline()}${equipment()}</div><div class="stack">${decision()}${ratingControl()}${audit(4)}</div></div>`;
  }

  function context() {
    return {run, busy: busy || needsOperator(), tab: opsTab, roomId: activeRoomId, bookingId: activeBookingId,
      audit, sources, equipment, optimization: projection(), vision};
  }

  function command() {
    const forecast = forecastProjection();
    return `${hero()}${operationsBrief(forecast)}${metrics()}
      <div class="command-layout"><div class="stack command-primary">${decision()}${actions()}</div>
      <div class="stack command-analysis">${timeline()}${demandComparison()}${candidates()}
      ${chart(plot(forecast.points, {title:"Next 24 hours", subtitle:`${forecast.model || "Forecast engine"} · kWh per interval`}))}${equipment()}</div>
      <div class="stack command-details">${campusUI.campusSnapshot(run)}${audit(3)}${sources()}</div></div>`;
  }

  function optimizationStudio() {
    const groups = list(run.groups);
    const group = groups.find((item) => item.id === activeGroupId) || groupInScope();
    const options = groups.map((item) => `<option value="${h(item.id)}"${item.id === group?.id ? " selected" : ""}>${h(item.label || item.id)}</option>`).join("");
    const selector = options ? `<label class="scope-selector"><span>Timeline equipment group</span><select data-plan-group>${options}</select></label>` : "";
    return `${intro("Optimization Studio", "Compare the current and proposed schedules under booking, readiness, occupancy, and equipment constraints.")}
      ${metrics()}<div class="layout"><div class="stack"><section class="panel">${header("Optimization scope", span(run.start, run.end) + " IST", badge(projection().status || "Rechecking"))}${selector}
      ${run.max_startups_per_slot != null ? `<p class="fine-print">Shared circuit limit: ${fmt(run.max_startups_per_slot, 0)} equipment startups per slot.</p>` : ""}</section>
      ${timeline(group)}${demandComparison()}${candidates()}</div><div class="stack">${checks()}${decision()}</div></div>`;
  }

  function decisionCenter() {
    return `${intro("Decision Center", "Review the current energy advisory, its evidence, and pending campus approvals.")}
      <div class="layout"><div class="stack">${decision()}${timeline()}${advisoryHistory()}</div>
      <div class="stack">${campusUI.approvalOverview(context())}${checks()}${audit(5)}</div></div>`;
  }

  function evidenceView() {
    return `${intro("Impact & Evidence", "Review forecast accuracy, modeled energy impact, and the decision audit trail.")}
      ${optimizationEvidence()}${bench()}${runtimeEvidence()}<div class="layout"><div class="stack">${impact()}${outcome()}${audit()}${advisoryHistory()}</div><div class="stack">${releaseEvidence()}${checks()}${sources()}</div></div>`;
  }

  function revealActiveNavigation() {
    const current = navigation?.querySelector('[aria-current="page"]');
    if (!current || navigation.scrollWidth <= navigation.clientWidth) return;
    const rail = navigation.getBoundingClientRect();
    const link = current.getBoundingClientRect();
    if (link.left < rail.left) navigation.scrollLeft += link.left - rail.left;
    if (link.right > rail.right) navigation.scrollLeft += link.right - rail.right;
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
    if (focusTitle || !run) revealActiveNavigation();
    $("#breadcrumb").textContent = names[section];
    view.setAttribute("aria-busy", busy ? "true" : "false");
    reset.disabled = busy || needsOperator();
    refresh.disabled = busy;
    $("#operator-access").hidden = !operatorRequired;
    if (!run) {
      view.innerHTML = `<section class="panel panel-loading"><h1 id="page-title" tabindex="-1">${busy ? "Loading LabShift" : "Open a campus replay"}</h1><p>${busy ? "Reading the latest simulated lab decision." : needsOperator() ? "Enter the operator key to create the first run." : "Start the backend and refresh to load the workspace."}</p>${busy ? "" : '<button type="button" class="button retry" data-refresh>Refresh workspace</button>'}</section>`;
      return;
    }
    const pending = run.recommendation?.status === "pending" ? `<div class="notice" role="status">Keep the existing equipment state until this revision is checked. <button class="button button-muted" type="button" data-recompute${busy || needsOperator() ? " disabled" : ""}>Recompute decision</button> <button class="button button-muted" type="button" data-refresh${busy ? " disabled" : ""}>Refresh status</button></div>` : "";
    const body = {
      command, campus: () => campusUI.campus(context()), monitoring: () => campusUI.monitor(context()),
      twin: () => campusUI.twin(context()), energy, optimization: optimizationStudio, decisions: decisionCenter,
      scenario, evidence: evidenceView,
    }[section]();
    view.innerHTML = pending + body;
    if (section === "energy" || section === "command") {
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

  async function fetchVision() {
    if (visionLoading || vision) return;
    visionLoading = true;
    try {
      vision = await api("/api/vision/status");
    } catch {
      vision = {configured: false};
    } finally {
      visionLoading = false;
      if (section === "monitoring" && !dirtyForm &&
          !(view.contains(document.activeElement) && document.activeElement?.matches?.("input, select, textarea, button"))) render();
    }
  }

  function captureForm(form) {
    if (!form) return null;
    return {operation: form.dataset.opForm, payload: form.dataset.opPayload,
      rating: form.hasAttribute("data-new-rating"),
      vision: form.hasAttribute("data-vision-form"),
      fields: Array.from(form.elements).filter((item) => item.name)
        .map((item) => ({name: item.name, value: item.value, checked: item.checked}))};
  }

  function findDraftForm(draft) {
    if (!draft) return null;
    if (draft.rating) return view.querySelector("form[data-new-rating]");
    if (draft.vision) return view.querySelector("form[data-vision-form]");
    return [...view.querySelectorAll("form[data-op-form]")].find((item) =>
      item.dataset.opForm === draft.operation && item.dataset.opPayload === draft.payload);
  }

  function restoreForm(draft) {
    const form = findDraftForm(draft);
    if (!form) return;
    for (const field of draft.fields) {
      const input = form.elements.namedItem(field.name);
      if (!input) continue;
      if (input.type === "checkbox") input.checked = field.checked;
      else input.value = field.value;
    }
    form.querySelector("input, select, button")?.focus({preventScroll: true});
  }

  async function execute(task, {refreshOnConflict = false, success = "", form = null, onSaved = null} = {}) {
    if (busy) return;
    const button = document.activeElement;
    const event = button?.dataset?.event;
    const decision = button?.dataset?.decision;
    const retry = button?.hasAttribute?.("data-refresh");
    const draft = captureForm(form);
    let saved = false;
    busy = true;
    generation++;
    setError();
    setFeedback();
    render();
    try {
      run = runFrom(await task());
      saved = true;
      dirtyForm = false;
      if (onSaved) onSaved();
      if (success) setFeedback(success);
      announce(run.recommendation?.reason || "Run updated.");
    } catch (error) {
      if (error.status === 403 && operatorRequired) operatorKey = "";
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
      if (draft && !saved) restoreForm(draft);
      else if (draft && saved) (findDraftForm(draft)?.querySelector("button[type=submit]") || $("#page-title"))?.focus({preventScroll: true});
      else if (event) view.querySelector(`[data-event="${event}"]:not([disabled])`)?.focus({preventScroll: true});
      else if (decision) (view.querySelector(`[data-decision="${decision}"]:not([disabled])`) || $("#operator-decision"))?.focus({preventScroll: true});
      else if (retry) (view.querySelector("[data-refresh]:not([disabled])") || $("#page-title"))?.focus({preventScroll: true});
    }
  }

  function key() {
    return globalThis.crypto?.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`;
  }

  async function loadConfiguration() {
    const config = await api("/api/config");
    operatorRequired = config.operator_required === true;
    $("#session-status").textContent = config.demo_isolated === true
      ? "Isolated browser session · Simulated inputs · Advisory only"
      : "Simulated campus activity · IST · Advisory only";
  }

  async function latest() {
    try {
      return await api("/api/runs/current");
    } catch (error) {
      if (error.status !== 404) throw error;
      if (needsOperator()) throw new Error("Operator access is required to initialize the hosted workspace.");
      return api("/api/runs", {});
    }
  }

  async function refreshWorkspace() {
    await loadConfiguration();
    return latest();
  }

  function runRevision(result) {
    return JSON.stringify([result?.id, result?.change_id ?? list(result?.audit).length,
      result?.epoch, result?.recommendation?.status]);
  }

  function canPoll() {
    return !busy && !dirtyForm && !document.hidden &&
      !(view.contains(document.activeElement) && document.activeElement?.matches?.("input, select, textarea, button, summary, a"));
  }

  async function poll() {
    if (polling || !run || !canPoll()) return;
    const started = generation;
    polling = true;
    try {
      const next = runFrom(await api("/api/runs/current"));
      if (started !== generation || !canPoll() || runRevision(next) === runRevision(run)) return;
      run = next;
      render();
      announce("Campus activity updated.");
    } catch {
      // A failed background request leaves the current run and any user input visible.
    } finally {
      polling = false;
    }
  }

  function updateCampus(action, data, form = null) {
    const body = {action, key: key(), expected_epoch: run.epoch, data};
    const closeEditor = action === "booking_revise" || action === "booking_cancel";
    execute(() => api(`/api/runs/${encodeURIComponent(run.id)}/operations`, body), {
      refreshOnConflict: true, form,
      success: "Campus operation recorded. The current run is up to date.",
      onSaved: closeEditor ? () => { activeBookingId = ""; } : null,
    });
  }

  reset.addEventListener("click", () => execute(() => api("/api/runs", {}), {
    success: "A fresh Teaching Lab A run is ready.", onSaved: () => { activeRoomId = ""; activeGroupId = ""; activeBookingId = ""; },
  }));
  refresh.addEventListener("click", () => {
    if (dirtyForm) {
      setFeedback("Submit this edit or leave the form’s section before refreshing.");
      return;
    }
    execute(refreshWorkspace, {success: "Current run refreshed."});
  });
  $("#operator-access").addEventListener("click", () => {
    $("#operator-key").value = "";
    $("#operator-dialog").showModal();
    $("#operator-key").focus();
  });
  $("#operator-close").addEventListener("click", () => $("#operator-dialog").close());
  $("#operator-form").addEventListener("submit", (event) => {
    event.preventDefault();
    const input = $("#operator-key");
    if (!input.reportValidity()) return;
    operatorKey = input.value;
    input.value = "";
    $("#operator-dialog").close();
    execute(latest, {success: "Operator key loaded for this tab."});
  });
  view.addEventListener("input", (event) => {
    if (event.target.closest("form")) dirtyForm = true;
  });
  view.addEventListener("change", (event) => {
    if (event.target.matches("select[data-plan-group], select[data-forecast-room]")) {
      const query = event.target.hasAttribute("data-plan-group") ? "select[data-plan-group]" : "select[data-forecast-room]";
      if (event.target.hasAttribute("data-plan-group")) activeGroupId = event.target.value;
      else forecastRoomId = event.target.value;
      render();
      view.querySelector(query)?.focus({preventScroll: true});
    }
  });
  view.addEventListener("submit", (event) => {
    const form = event.target;
    if (!form.matches("form[data-new-rating], form[data-op-form], form[data-vision-form]")) return;
    event.preventDefault();
    if (!form.reportValidity() || busy || !run) return;
    if (form.dataset.opForm) {
      updateCampus(form.dataset.opForm, campusUI.dataFromForm(form), form);
    } else if (form.hasAttribute("data-vision-form")) {
      const room_id = new FormData(form).get("room_id");
      const body = {room_id, key: key(), expected_epoch: run.epoch};
      execute(() => api(`/api/runs/${encodeURIComponent(run.id)}/vision`, body), {
        form, refreshOnConflict: true, success: "Local clip analyzed. Aggregate occupancy and applicable constraints updated.",
      });
    } else {
      const values = new FormData(form);
      const active_w = Number(values.get("active_w"));
      const scenario = values.get("scenario");
      execute(() => api("/api/runs", {active_w, scenario}), {
        form, success: "A new scenario run is ready.", onSaved: () => { activeRoomId = ""; activeGroupId = ""; activeBookingId = ""; forecastRoomId = ""; },
      });
    }
  });
  view.addEventListener("click", (event) => {
    const access = event.target.closest("a[data-ops-link]");
    if (access) {
      opsTab = access.dataset.opsLink;
      if (section === "campus") {
        dirtyForm = false;
        render({focusTitle: true});
      }
    }
    const button = event.target.closest("button");
    if (!button || button.disabled) return;
    const type = button.dataset.event;
    const stillValid = Boolean(run?.id);
    if (button.dataset.opsTab) {
      opsTab = button.dataset.opsTab;
      activeBookingId = "";
      dirtyForm = false;
      setError();
      setFeedback();
      render();
      view.querySelector("[data-ops-tab][aria-current]")?.focus({preventScroll: true});
    } else if (button.dataset.selectRoom) {
      activeRoomId = button.dataset.selectRoom;
      dirtyForm = false;
      render();
      view.querySelector("[data-select-room][aria-pressed='true']")?.focus({preventScroll: true});
    } else if (button.hasAttribute("data-edit-booking")) {
      activeBookingId = button.dataset.editBooking;
      dirtyForm = false;
      setError();
      render();
      view.querySelector("form[data-op-form='booking_revise'] input")?.focus();
    } else if (stillValid && button.dataset.opAction) {
      updateCampus(button.dataset.opAction, JSON.parse(button.dataset.opPayload || "{}"));
    } else if (stillValid && type) {
      const body = {type, key: key(), expected_epoch: run.epoch};
      execute(() => api(`/api/runs/${encodeURIComponent(run.id)}/events`, body), {refreshOnConflict: true});
    } else if (stillValid && button.dataset.decision) {
      const body = {decision: button.dataset.decision, recommendation_id: run.recommendation.id, expected_epoch: run.epoch, key: key()};
      execute(() => api(`/api/runs/${encodeURIComponent(run.id)}/decisions`, body), {refreshOnConflict: true});
    } else if (stillValid && button.hasAttribute("data-recompute")) {
      execute(() => api(`/api/runs/${encodeURIComponent(run.id)}/recompute`, {}), {refreshOnConflict: true});
    } else if (button.hasAttribute("data-refresh")) {
      execute(refreshWorkspace);
    } else if (button.hasAttribute("data-refresh-evidence")) {
      fetchEvidence();
    }
  });

  window.addEventListener("hashchange", () => {
    const destination = window.location.hash.slice(1);
    if (!Object.hasOwn(names, destination)) return;
    section = destination;
    dirtyForm = false;
    window.scrollTo(0, 0);
    render({focusTitle: true});
    if (section === "evidence" && !evidence) fetchEvidence();
    if (section === "monitoring" && !vision) fetchVision();
  });

  busy = false;
  execute(refreshWorkspace);
  if (section === "evidence") fetchEvidence();
  if (section === "monitoring") fetchVision();
  window.setInterval(poll, 3000);
})();
