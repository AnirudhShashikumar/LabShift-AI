(() => {
  "use strict";

  // Connected resource, mobility, and replay views extend the MARTIAN-style workspace.
  window.createLabShiftCampus = ({h, fmt, time, span, list, val, words, badge, header, intro}) => {
    const tabs = {
      timetable: "Timetable",
      labs: "Lab requests",
      library: "Library seats",
      sports: "Sports equipment",
      mobility: "Mobility & parking",
    };
    const parkKinds = ["Car", "Bike"];
    const segments = ["Quiet", "Group"];
    const itemKinds = ["racket", "ball", "kit"];
    const indiaClock = new Intl.DateTimeFormat("sv-SE", {
      timeZone: "Asia/Kolkata", year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", hourCycle: "h23",
    });

    function localDate(value) {
      const instant = new Date(value);
      return Number.isFinite(instant.valueOf()) ? indiaClock.format(instant).replace(" ", "T") : "";
    }

    function rooms(run) {
      const data = list(run?.campus?.rooms);
      if (data.length) return data;
      const ids = [...new Set([...list(run?.groups), ...list(run?.bookings)].map((item) => item.room_id).filter(Boolean))];
      return ids.map((id) => ({id, label: id === "lab-a" ? "Teaching Lab A" : words(id)}));
    }

    function roomName(run, id) {
      return rooms(run).find((room) => room.id === id)?.label || words(id) || "Unassigned";
    }

    function operations(run) {
      const campus = run?.campus || {};
      const state = run?.operations || campus.operations || campus.resources || campus;
      return {...state, mobility: state.mobility || campus.mobility || {}};
    }

    function monitoring(run) {
      const state = run?.campus?.monitoring || run?.monitoring || {};
      if (Array.isArray(state)) return Object.fromEntries(state.map((item) => [item.room_id, item]));
      return Object.keys(state).length ? state : Object.fromEntries(list(run?.occupancy).map((item) => [item.room_id, item]));
    }

    function formatPair(label, value) {
      return `<div><dt>${h(label)}</dt><dd>${h(value ?? "—")}</dd></div>`;
    }

    function table(columns, rows, empty = "Nothing recorded in this run.") {
      if (!rows.length) return `<p class="description">${h(empty)}</p>`;
      return `<div class="table-scroll" role="region" aria-label="${h(columns.slice(0, 2).join(" and "))} table" tabindex="0"><table><thead><tr>${columns.map((name) => `<th scope="col">${h(name)}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table></div>`;
    }

    function row(...content) {
      return `<tr>${content.map((value) => `<td class="wrap">${value}</td>`).join("")}</tr>`;
    }

    function select(name, label, options, chosen, disabled) {
      return `<label><span>${h(label)}</span><select name="${h(name)}" required${disabled || !options.length ? " disabled" : ""}>${options.map((entry) =>
        `<option value="${h(entry.value)}"${entry.value === chosen ? " selected" : ""}>${h(entry.label)}</option>`
      ).join("")}</select></label>`;
    }

    function field(name, label, type, value, extra = "", disabled = false) {
      return `<label><span>${h(label)}</span><input name="${h(name)}" type="${h(type)}" value="${h(value)}" ${extra}${disabled ? " disabled" : ""}></label>`;
    }

    function checkbox(name, label, disabled = false) {
      return `<label class="check-field"><input type="checkbox" name="${h(name)}"${disabled ? " disabled" : ""}><span>${h(label)}</span></label>`;
    }

    function form(action, fields, label, disabled = false, payload = {}) {
      return `<form class="operation-form" data-op-form="${h(action)}" data-op-payload="${h(JSON.stringify(payload))}">
        <div class="form-grid">${fields}</div><button type="submit" class="button button-primary"${disabled ? " disabled" : ""}>${h(label)}</button></form>`;
    }

    function operation(action, payload, label, disabled, primary = false) {
      return `<button type="button" class="button button-muted${primary ? " button-primary" : ""}" data-op-action="${h(action)}" data-op-payload="${h(JSON.stringify(payload))}"${disabled ? " disabled" : ""}>${h(label)}</button>`;
    }

    function compactControls(actions) {
      return `<div class="inline-actions">${actions.filter(Boolean).join("")}</div>`;
    }

    function explicitStatus(status) {
      const value = words(status) || "Pending";
      const tone = /hold|wait|pending|review|damaged|inspect|cancel pending/.test(String(status).toLowerCase()) ? "hold"
        : /expired|reject|declin|cancelled/.test(String(status).toLowerCase()) ? "declined"
        : /approv|allocat|check.?in|park|verified|given|fulfilled|offer/.test(String(status).toLowerCase()) ? "pass" : "";
      return badge(value, tone);
    }

    function bookingsOf(run, roomId = "") {
      return list(run.bookings).filter((item) => !roomId || item.room_id === roomId).slice().sort((a, b) => new Date(a.start) - new Date(b.start));
    }

    function bookingTable(run, busy, roomId = "", edit = true) {
      const rows = bookingsOf(run, roomId).map((item) => {
        const scheduled = item.status === "scheduled" && new Date(item.end) > new Date(run.as_of);
        const canRevise = new Date(item.start) >= new Date(run.as_of);
        const managed = list(operations(run).labs?.requests).some((request) => request.id === item.id);
        const subject = item.title || item.label || (/^lab-[ab]-\d{4}$/.test(item.id || "") ? `${time(item.start)} teaching session` : item.id);
        const controls = scheduled && managed ? '<a class="button button-muted" href="#campus" data-ops-link="labs">Manage request</a>' : scheduled ? compactControls([
          edit && canRevise ? `<button class="button button-muted" type="button" data-edit-booking="${h(item.id)}"${busy ? " disabled" : ""}>Revise</button>` : "",
          operation("booking_cancel", {id: item.id}, "Cancel", busy),
        ]) : "—";
        return row(`<strong>${h(subject)}</strong><small>${h(roomName(run, item.room_id))}</small>`, h(span(item.start, item.end)),
          `${fmt(item.prep_minutes, 0)} min`, explicitStatus(item.status), `v${h(item.revision)}`, controls);
      });
      return table(["Session", "Window (IST)", "Preparation", "Status", "Revision", "Actions"], rows, "No bookings match this room.");
    }

    function bookingEditor({run, busy, bookingId, roomId}) {
      const editing = bookingsOf(run).find((item) => item.id === bookingId && item.status === "scheduled");
      const modeled = new Set(list(run.groups).map((group) => group.room_id));
      const options = rooms(run).filter((room) => modeled.has(room.id)).map((room) => ({value:room.id, label:room.label || room.id}));
      const startAnchor = Math.max(new Date(run.start).valueOf(), new Date(run.as_of).valueOf());
      const firstStart = Math.ceil(startAnchor / 900000) * 900000;
      const start = localDate(editing?.start || firstStart);
      const end = localDate(editing?.end || firstStart + 60 * 60000);
      const controls = form(editing ? "booking_revise" : "booking_create", [
        select("room_id", "Room", options, editing?.room_id || roomId, busy),
        field("start", "Starts (IST)", "datetime-local", start, "required", busy),
        field("end", "Ends (IST)", "datetime-local", end, "required", busy),
        field("prep_minutes", "Preparation (min)", "number", editing?.prep_minutes ?? 30, 'required min="0" max="120" step="1"', busy),
      ].join(""), editing ? "Save revision" : "Create booking", busy || !options.length, editing ? {id:editing.id} : {});
      const abandon = editing ? '<button type="button" class="button button-muted retry" data-edit-booking="">Cancel edit</button>' : "";
      return `<section class="panel">${header(editing ? "Revise booking" : "Create booking", "Changes update the timetable, readiness rules and current advisory.")}${controls}${abandon}</section>`;
    }

    function roomAvailability(run) {
      const current = new Date(run.as_of).valueOf();
      return rooms(run).map((room) => {
        const rows = bookingsOf(run, room.id).filter((item) => item.status === "scheduled");
        const active = rows.find((item) => new Date(item.start).valueOf() <= current && current < new Date(item.end).valueOf());
        const next = rows.find((item) => current < new Date(item.start).valueOf());
        return `<article class="equipment-card">${badge(active ? "In session" : "No current booking", active ? "hold" : "pass")}
          <h3>${h(room.label)}</h3><p>${h(room.building || "Campus")}${room.capacity != null ? ` · ${h(room.capacity)} seats` : ""}</p>
          <p class="fine-print">${h(next ? `Next session at ${time(next.start)} IST` : "No later session scheduled")}</p></article>`;
      }).join("");
    }

    function labRequests({run, busy}) {
      const labs = operations(run).labs || {};
      const options = list(labs.catalog).map((room) => ({value:room.id, label:`${room.label} (${room.capacity} seats)`}));
      const features = ["Any", ...new Set(list(labs.catalog).flatMap((room) => list(room.features)).filter((value) => value !== "Any"))];
      const start = localDate(run.start);
      const end = localDate(new Date(new Date(run.start).valueOf() + 60 * 60000));
      const submit = form("lab_request", [
        select("room_id", "Preferred room", options, undefined, busy),
        field("start", "Starts (IST)", "datetime-local", start, "required", busy),
        field("end", "Ends (IST)", "datetime-local", end, "required", busy),
        field("attendees", "Attendees", "number", 12, 'required min="1" max="100" step="1"', busy),
        select("feature", "Required feature", features.map((value) => ({value, label:value})), "Any", busy),
      ].join(""), "Request a lab", busy || !options.length);
      const requests = list(labs.requests).slice().reverse().map((request) => {
        const status = request.status;
        const id = request.id;
        const version = request.version;
        const approval = /pending|review|requested/.test(String(status));
        const actions = approval
          ? compactControls([
            ...list(request.options).map((option) => {
              const label = option.label || roomName(run, option.room_id);
              const interval = span(option.start, option.end);
              return operation("lab_review", {id, version, option_id:option.id, decision:"approve"},
                `Approve ${label} · ${interval}`, busy, true);
            }),
            ...(!list(request.options).length && /cancel/.test(String(status)) ? [operation("lab_review", {id, version, decision:"approve"}, "Approve cancellation", busy, true)] : []),
            operation("lab_review", {id, version, decision:"decline"}, "Decline", busy),
          ])
          : String(status) === "booked" ? operation("lab_cancel", {id, version}, "Request cancellation", busy) : "";
        return row(`<strong>${h(roomName(run, request.room_id))}</strong><small>${h(request.reason || id)}</small>`,
          h(span(request.start, request.end)), fmt(request.attendees, 0), explicitStatus(status), actions || "—");
      });
      return `<div class="layout"><div class="stack"><section class="panel">${header("Lab requests", "Review lab allocations and their effect on the energy schedule.")}${table(["Request", "Window (IST)", "People", "Status", "Review"], requests)}</section>
        <section class="panel">${header("Room availability")}${`<div class="equipment-grid">${roomAvailability(run)}</div>`}</section></div>
        <section class="panel">${header("Request a laboratory", "The operator reviews availability and teaching requirements.")}${submit}</section></div>`;
    }

    function library({run, busy}) {
      const state = operations(run).library || {};
      const requests = list(state.requests);
      const seats = list(state.seats);
      const submit = form("library_request", select("zone", "Zone", segments.map((value) => ({value, label:value})), "Quiet", busy) +
        checkbox("protected", "Requires accessible seat", busy), "Request a seat", busy || !seats.length);
      const tiles = seats.map((item) => `<article class="equipment-card">${badge(words(item.status), item.status === "available" ? "pass" : "hold")}<h3>${h(item.id)}</h3><p>${h(item.zone)}${item.protected ? " · Accessible" : ""}</p></article>`).join("");
      const rows = requests.slice().reverse().map((item) => {
        const status = String(item.status);
        return row(`<strong>${h(item.requester || item.id)}</strong>`, h(item.zone), h(item.seat_id || "—"),
          item.hold_until ? h(`${time(item.hold_until)} IST`) : "—", explicitStatus(status),
          compactControls([
            status === "held" ? operation("library_check_in", {id:item.id}, "Check in", busy, true) : "",
            !/release|expire|cancel/.test(status) ? operation("library_release", {id:item.id}, "Release", busy) : "",
          ]));
      });
      return `<div class="layout"><div class="stack"><section class="panel">${header("Study seats", "Assignments preserve the accessible-seat policy.")}<div class="seat-grid">${tiles || '<p class="description">No seats loaded.</p>'}</div></section>
        <section class="panel">${header("Reservations & waitlist")}${table(["Requester", "Zone", "Seat", "Hold expires", "Status", "Actions"], rows)}</section></div>
        <div class="stack"><section class="panel">${header("Request a seat", "Synthetic requester IDs are generated for this test.")}${submit}</section>
        <section class="panel">${header("Reservation clock", "Advance the simulation to process expired offers and release waitlist seats.")}<p class="fine-print">Current time ${h(time(operations(run).clock))} IST</p><div class="button-row">${operation("operations_advance", {}, "Advance 10 minutes", busy)}</div></section></div></div>`;
    }

    function sports({run, busy}) {
      const state = operations(run).sports || {};
      const rows = list(state.items).map((item) => row(`<strong>${h(item.label || item.id)}</strong>`, h(words(item.type)), explicitStatus(item.status || item.condition), item.condition === "inspection"
        ? operation("sports_inspect", {item:item.id}, "Clear inspection", busy)
        : "—"));
      const submit = form("sports_request", select("type", "Item type", itemKinds.map((value) => ({value, label:words(value)})), "racket", busy) +
        field("quantity", "Quantity", "number", 1, 'required min="1" max="20" step="1"', busy), "Request equipment", busy || !rows.length);
      const requests = list(state.requests).slice().reverse().map((item) => {
        const status = item.status;
        const returns = item.returns || {};
        const checked = status === "checked_out";
        const returnable = list(item.item_ids).filter((id) => !returns[id]);
        const returned = checked && returnable.length ? form("sports_return", select("item", "Item to return", returnable.map((id) => ({value:id,label:id})), undefined, busy) +
          select("condition", "Return condition", [{value:"good",label:"Good"},{value:"damaged",label:"Damaged"}], "good", busy), "Return item", busy, {id:item.id}) : "";
        return `<article class="operation-card"><h3>${h(words(item.type))} · ${h(item.quantity)} requested</h3>${explicitStatus(status)}<p>${h(list(item.item_ids).join(", ") || item.id)}</p>
          ${["reserved", "queued"].includes(status) ? compactControls([status === "reserved" ? operation("sports_checkout", {id:item.id}, "Check out", busy, true) : "", operation("sports_cancel", {id:item.id}, "Cancel", busy)]) : ""}
          ${returned}</article>`;
      }).join("");
      return `<div class="layout"><div class="stack"><section class="panel">${header("Equipment inventory")}${table(["Item", "Type", "Condition", "Actions"], rows)}</section>
        <section class="panel">${header("Equipment requests")}${requests || '<p class="description">No equipment requested.</p>'}</section></div>
        <section class="panel">${header("Reserve sports equipment")}${submit}</section></div>`;
    }

    function mobility({run, busy}) {
      const state = operations(run).mobility || {};
      const bays = list(state.bays);
      const queue = state.overflow;
      const submit = form("vehicle_entry", select("kind", "Vehicle type", parkKinds.map((value) => ({value,label:value})), "Car", busy) +
        checkbox("accessible", "Accessible bay required", busy), "Record arrival", busy || !bays.length);
      const active = list(state.vehicles).filter((item) => !/exit|left|depart/.test(String(item.status)));
      const lanes = bays.map((item) => `<article class="equipment-card">${badge(item.vehicle_id ? "Assigned" : "Open", item.vehicle_id ? "hold" : "pass")}
        <h3>${h(item.id)}</h3><p>${h(item.kind)} · ${h(item.policy)}${item.vehicle_id ? ` · ${h(item.vehicle_id)}` : ""}</p></article>`).join("");
      const vehicles = active.map((item) => row(`<strong>${h(item.id)}</strong>`, h(item.kind), h(item.bay_id || "—"), explicitStatus(item.status), operation("vehicle_exit", {id:item.id}, "Record departure", busy)));
      const review = queue ? `<p class="description">${h(queue.vehicle_id || "Vehicle")} · ${h(queue.bay_id || "Overflow")}</p>${explicitStatus(queue.status)}
        ${/review|pending|hold/.test(String(queue.status)) ? compactControls([
          operation("overflow_review", {id:queue.id, version:queue.version, decision:"approve"}, "Approve overflow", busy, true),
          operation("overflow_review", {id:queue.id, version:queue.version, decision:"decline"}, "Decline", busy),
        ]) : ""}` : '<p class="description">No overflow review needed.</p>';
      return `<div class="layout"><div class="stack"><section class="panel">${header("Parking occupancy", "Synthetic vehicles and reserved parking rules.")}<div class="seat-grid">${lanes || '<p class="description">No bays loaded.</p>'}</div></section>
        <section class="panel">${header("Vehicles on campus")}${table(["Vehicle", "Type", "Bay", "Status", "Actions"], vehicles)}</section></div>
        <div class="stack"><section class="panel">${header("Parking arrivals")}${submit}</section><section class="panel">${header("Overflow review")}${review}</section></div></div>`;
    }

    function campus(context) {
      const {run, busy, tab, audit} = context;
      const tabNav = `<nav class="section-tabs" aria-label="Campus operational areas">${Object.entries(tabs).map(([id, name]) =>
        `<button type="button" data-ops-tab="${h(id)}"${id === tab ? ' aria-current="page"' : ""}>${h(name)}</button>`
      ).join("")}</nav>`;
      const timetable = () => `<div class="layout"><div class="stack"><section class="panel">${header("Academic timetable", "Bookings and cancellations update the same energy model.")}
        ${bookingTable(run, busy)}</section><section class="panel">${header("Room availability", "Availability is based on the run’s campus clock.")}<div class="equipment-grid">${roomAvailability(run)}</div></section></div>
        <div class="stack">${bookingEditor(context)}${audit(4)}</div></div>`;
      const bodies = {timetable, labs:labRequests, library, sports, mobility};
      return `${intro("Campus Operations", "Coordinate room bookings, resource requests, and parking from the same campus workspace.")}${tabNav}${(bodies[tab] || timetable)(context)}`;
    }

    function occupancyForm({run, busy, roomId}) {
      const options = rooms(run).map((room) => ({value:room.id, label:room.label}));
      const fields = select("room_id", "Room", options, roomId, busy) +
        select("mode", "Input mode", [{value:"simulation", label:"Simulation"}, {value:"replay", label:"Replay trace"}], "simulation", busy) +
        field("count", "People counted", "number", 1, 'required min="0" max="150" step="1"', busy) +
        field("confidence", "Confidence (0–1)", "number", 0.96, 'required min="0" max="1" step="0.01"', busy);
      return `<section class="panel">${header("Record occupancy", "A reported count updates service constraints and the active decision.")}${form("occupancy_sample", fields, "Record sample", busy || !options.length)}
        <p class="fine-print">A zero count becomes vacancy evidence after three qualifying observations spanning at least three seconds.</p></section>`;
    }

  function clipReplay({run, busy, roomId, vision}) {
    const choices = rooms(run).map((room) => ({value:room.id, label:room.label}));
    const message = vision == null ? "Checking replay availability." : vision.configured
      ? "Analyze the authorized recording configured on this server."
      : "There is no authorized recording configured on this server.";
    const control = vision?.configured && choices.length ? `<form data-vision-form class="operation-form"><div class="form-grid">${select("room_id", "Room", choices, roomId, busy)}</div>
      <button type="submit" class="button button-primary"${busy ? " disabled" : ""}>Analyze local clip</button></form>` : "";
    return `<section class="panel">${header("Camera replay", "Local clip inference uses aggregate occupancy counts.")}<p class="description">${h(message)}</p>${control}</section>`;
  }

    function equipmentEditor({run, busy}) {
      const groups = list(run.groups);
      const options = groups.map((group) => ({value:group.id, label:group.label || group.id}));
      return `<section class="panel">${header("Equipment register", "Record observed operating state or protect a workload. Updates apply to the simulation.")}${form("equipment_state",
        select("group_id", "Equipment group", options, undefined, busy) +
        select("state", "Observed state", [{value:"active",label:"Active"},{value:"standby",label:"Standby"}], "active", busy),
        "Record state", busy || !options.length)}
        <hr class="panel-divider">${form("equipment_protect", select("group_id", "Equipment group", options, undefined, busy) +
        select("enabled", "Workload protection", [{value:"true",label:"Protected"},{value:"false",label:"Unprotected"}], "true", busy),
        "Update protection", busy || !options.length)}</section>`;
    }

    function meterEditor({run, busy}) {
      const options = list(run.groups).map((group) => ({value:group.id, label:group.label || group.id}));
      const interval = (val(run.step_minutes) || 15) * 60000;
      // A default completed interval can be recorded without a clock adjustment.
      const anchor = new Date(run.as_of).valueOf();
      const lastBoundary = Math.floor(anchor / interval) * interval;
      return `<section class="panel">${header("Meter readings", "Record an interval observation for the simulated campus.")}${form("meter_reading",
        select("group_id", "Metered equipment", options, undefined, busy) +
        field("start", "Starts (IST)", "datetime-local", localDate(lastBoundary - interval), "required", busy) +
        field("end", "Ends (IST)", "datetime-local", localDate(lastBoundary), "required", busy) +
        field("wh", "Watt-hours", "number", 100, 'required min="0" max="100000" step="0.01"', busy),
        "Record interval", busy || !options.length)}</section>`;
    }

    function latestReadings({run}) {
      const rows = list(run.meter_readings).slice().sort((a, b) => new Date(b.end) - new Date(a.end)).slice(0, 8).map((item) => {
        const group = list(run.groups).find((entry) => entry.id === item.group_id);
        const wattHours = item.wh ?? item.energy_wh ?? item.watt_hours;
        return row(`<strong>${h(group?.label || item.group_id)}</strong>`, h(span(item.start, item.end)), fmt(wattHours, 1), h(words(item.origin || item.source || "Simulated")));
      });
      return `<section class="panel">${header("Latest meter intervals", "Readings available in this run.")}${table(["Equipment", "Window (IST)", "Wh", "Origin"], rows)}</section>`;
    }

    function monitor(context) {
      const {run, sources, audit, equipment} = context;
      const map = monitoring(run);
      const selected = rooms(run).map((room) => {
        const item = map[room.id];
        const state = item?.state;
        return `<article class="equipment-card monitoring-card">
          ${badge(words(state) || "Unobserved", state === "occupied" || !state || state === "unknown" ? "hold" : "pass")}
          <h3>${h(room.label)}</h3><dl class="equipment-meta">
            ${formatPair("People", fmt(item?.count, 0))}${formatPair("Confidence", val(item?.confidence) == null ? "—" : `${fmt(item.confidence * 100, 0)}%`)}
            ${formatPair("Last sample", item?.observed_at ? `${time(item.observed_at)} IST` : "—")}${formatPair("Origin", words(item?.mode) || "Simulated")}
          </dl>${item?.reason ? `<p class="fine-print">${h(item.reason)}</p>` : ""}
          ${item?.detector ? `<p class="fine-print">${h(item.detector)} · ${fmt(item.sample_count, 0)} samples · ${fmt(item.elapsed_ms, 0)} ms</p>` : ""}</article>`;
      }).join("");
      return `${intro("Live Monitoring", "Inspect current simulated room signals, equipment states, and meter inputs.")}
        <div class="notice monitor-boundary"><strong>Hardware boundary</strong><span>Simulation, labeled traces, and authorized local clip inference feed the occupancy safeguard. Equipment actions update the simulation.</span></div>
        <div class="layout"><div class="stack"><section class="panel">${header("Occupancy now", "Aggregate counts update as samples arrive.", badge("Simulated campus"))}<div class="equipment-grid">${selected}</div></section>
        ${equipment()}${latestReadings(context)}${sources()}</div>
        <div class="stack">${occupancyForm(context)}${clipReplay(context)}${equipmentEditor(context)}${meterEditor(context)}${audit(3)}</div></div>`;
    }

    function twin(context) {
      const {run, busy, roomId, audit, optimization} = context;
      const data = rooms(run);
      const chosen = data.find((room) => room.id === roomId) || data[0];
      const activeRooms = new Map();
      const map = monitoring(run);
      for (const room of data) {
        const building = room.building || "Campus";
        const group = activeRooms.get(building) || [];
        group.push(room);
        activeRooms.set(building, group);
      }
      const topology = [...activeRooms.entries()].map(([building, group]) => `<div class="twin-building"><h3>${h(building)}</h3><div class="twin-rooms">${group.map((room) => {
        const item = map[room.id];
        const next = bookingsOf(run, room.id).filter((booking) => booking.status === "scheduled" && new Date(booking.end) > new Date(run.as_of))[0];
        const assets = list(run.groups).filter((entry) => entry.room_id === room.id);
        return `<button type="button" class="twin-room" data-select-room="${h(room.id)}" aria-pressed="${room.id === chosen?.id ? "true" : "false"}">
          <span>${h(room.label)}</span><small>${h(words(item?.state) || "Occupancy unknown")}${val(item?.count) == null ? "" : ` · ${h(item.count)} people`}</small>
          <small>${assets.length} equipment groups${next ? ` · ${h(time(next.start))} booking` : ""}</small></button>`;
      }).join("")}</div></div>`).join("");
      const groups = list(run.groups).filter((group) => group.room_id === chosen?.id);
      const elapsed = Math.floor((Date.parse(run.as_of) - Date.parse(run.start)) / ((val(run.step_minutes) || 15) * 60000));
      const moment = Math.max(0, elapsed);
      const assets = groups.map((group) => row(`<strong>${h(group.label || group.id)}</strong>`,
        h(words(group.initial_state) || "Unknown"), fmt(group.active_w, 0), fmt(group.standby_w, 0),
        words(optimization.plan?.[group.id]?.[moment]) || "—", group.controllable ? "Eligible subject to validation" : "Essential"));
      const state = map[chosen?.id];
      const scoped = groups.some((group) => list(run.comparison_groups).includes(group.id));
      const candidates = list(optimization.candidates).filter((entry) => entry.room_id === chosen?.id);
      const opportunity = candidates.length ? candidates.reduce((sum, entry) => sum + (val(entry.potential_kwh) || 0), 0) : null;
      const changed = list(run.recommendation_history).some((item) => item.status === "invalidated");
      const recommendation = run.recommendation;
      const parking = list(operations(run).mobility?.bays);
      const open = parking.filter((item) => !item.vehicle_id).length;
      return `${intro("Digital Twin", "Select a room to inspect the bookings and equipment connected to energy decisions.")}
        <div class="layout"><div class="stack"><section class="panel twin-panel">${header("Campus topology", "Building and room state from the active run.")}${topology || '<p class="description">No spaces loaded.</p>'}
        ${parking.length ? `<div class="panel-note"><strong>Campus parking</strong> · ${open} open of ${parking.length} modeled bays. <a href="#campus" data-ops-link="mobility">Open mobility</a></div>` : ""}</section>
        ${chosen ? `<section class="panel">${header(`Timetable · ${chosen.label}`, "Cancel a session here to trigger energy re-evaluation.")}${bookingTable(run, busy, chosen.id, false)}</section>` : ""}</div>
        <div class="stack">${chosen ? `<section class="panel">${header(chosen.label, chosen.building || "Campus", badge(words(map[chosen.id]?.state) || "Unknown"))}
        <dl class="equipment-meta">${formatPair("Capacity", chosen.capacity == null ? "—" : `${chosen.capacity} seats`)}
        ${formatPair("Occupancy evidence", state?.observed_at ? `${time(state.observed_at)} IST · ${words(state.mode) || "Simulated"}` : "Awaiting observation")}
        ${formatPair("Eligible opportunity", opportunity == null ? "No scoped opportunity" : `${fmt(opportunity, 2)} kWh modeled`)}
        ${formatPair("Run advisory", scoped ? words(recommendation?.status) || "Rechecking" : "Outside energy comparison")}</dl>
        ${scoped && recommendation?.status === "hold" && changed ? '<p class="decision-reversal"><strong>Previous advisory invalidated</strong><span><a href="#decisions">See the decision history</a></span></p>' : ""}
        <div class="table-scroll twin-equipment">${table(["Equipment", "Observed", "Active W", "Standby W", "Proposed", "Policy"], assets)}</div>
        <div class="button-row"><a class="button" href="#optimization">Inspect schedules</a><a class="button" href="#monitoring">Open monitoring</a></div></section>` : ""}${audit(4)}</div></div>`;
    }

    function approvalOverview({run}) {
      const state = operations(run);
      const openLabs = list(state.labs?.requests).filter((item) => /pending|review|requested/.test(String(item.status)));
      const queue = state.mobility?.overflow;
      const overflow = queue && /pending|review|hold/.test(String(queue.status));
      return `<section class="panel">${header("Campus approval queue", "These approvals keep their own version and share the operational history.")}
        <div class="equipment-grid">
          <article class="equipment-card"><h3>Lab allocations</h3><p>${openLabs.length} awaiting review</p><div class="button-row"><a class="button button-muted" href="#campus" data-ops-link="labs">Open lab requests</a></div></article>
          <article class="equipment-card"><h3>Parking overflow</h3><p>${overflow ? "Attendant decision needed" : "No decisions awaiting review"}</p><div class="button-row"><a class="button button-muted" href="#campus" data-ops-link="mobility">Open parking</a></div></article>
        </div></section>`;
    }

    function campusSnapshot(run) {
      const data = rooms(run);
      const observations = Object.values(monitoring(run));
      const booked = new Set(bookingsOf(run).filter((item) => item.status === "scheduled" && new Date(item.end) > new Date(run.as_of)).map((item) => item.room_id));
      const occupied = observations.filter((item) => item.state === "occupied").length;
      const people = observations.filter((item) => val(item.count) != null && item.state === "occupied").reduce((sum, item) => sum + Number(item.count), 0);
      const sources = list(run.sources);
      const healthy = sources.filter((item) => item.status === "current").length;
      return `<div class="campus-snapshot">
        <span><b>${data.length}</b> modeled rooms</span><span><b>${booked.size}</b> rooms with upcoming bookings</span>
        <span><b>${occupied}</b> rooms reporting occupancy${people > 0 ? ` · ${people} people` : ""}</span>
        ${sources.length ? `<span><b>${healthy}/${sources.length}</b> current sources</span>` : ""}</div>`;
    }

    function dataFromForm(formElement) {
      const numeric = new Set(["prep_minutes", "attendees", "quantity", "count", "confidence", "wh"]);
      const dates = new Set(["start", "end", "observed_at"]);
      const payload = JSON.parse(formElement.dataset.opPayload || "{}");
      for (const [name, value] of new FormData(formElement)) {
        if (value === "") continue;
        payload[name] = numeric.has(name) ? Number(value)
          : dates.has(name) ? `${value}${value.length === 16 ? ":00" : ""}+05:30`
          : name === "enabled" ? value === "true"
          : value;
      }
      for (const name of ["accessible", "protected"]) {
        const target = formElement.elements.namedItem(name);
        if (target) payload[name] = target.checked;
      }
      if (formElement.dataset.opForm === "meter_reading") payload.origin = "simulated";
      return payload;
    }

    return {campus, monitor, twin, campusSnapshot, approvalOverview, dataFromForm, rooms, roomName};
  };
})();
