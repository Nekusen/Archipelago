/* gates.js - the "Story gates" panel: one card per story flag with the doors it locks and the
 * requirement that stands for the moment the game opens it (null = open from the start). */
(function (LE) {
'use strict';
const { W, DOC, S, $, h, roomLabel, ensureGate, peekGate, edit, roomNodes } = LE;
const { select, switchRoom, reqEditor, noteField } = LE;

function renderGates() {
  const body = $('#gates-body');
  body.replaceChildren();
  const flags = Array.from(new Set((W.gates || []).map(String).concat(Object.keys(W.gate_edges), Object.keys(DOC.gates))))
    .sort((a, b) => Number(a) - Number(b));
  if (!flags.length) { body.append(h('div', { class: 'dim' }, 'There are no story gates in the data.')); return; }
  body.append(h('div', { class: 'dim', style: 'margin-bottom:8px' },
    'Full rule of an edge = gate ∧ entry of the target room ∧ extra cost. The game opens a gate by itself as the ' +
    'story moves on; its requirement says what the story needs by then. The atom GATE_<flag> reuses it anywhere ' +
    '(shutters inside a room). "Free" gate = null: open from the start.'));
  for (const flag of flags) body.append(gateCard(flag));
  if (S.gatesTarget) { const t = body.querySelector('.gate.target'); if (t) t.scrollIntoView({ block: 'start' }); }
}
function gateCard(flag) {
  const edges = (W.gate_edges[flag] || []).map(n => W.edges.find(e => e.name === n)).filter(Boolean);
  const card = h('div', { class: 'gate' + (S.gatesTarget === flag ? ' target' : '') },
    h('h4', null, 'Gate ' + flag));
  const ed = h('div', { class: 'edges' });
  if (!edges.length) ed.append('no door in the data: it locks a shutter inside a room (use GATE_' + flag + ')');
  for (const e of edges) {
    const go = () => {
      $('#gates-panel').hidden = true; switchRoom(e.src);
      if (roomNodes(e.src).byId[e.name]) select({ type: 'node', id: e.name }, { center: true });
    };
    ed.append(h('a', { class: 'link', onclick: go },
      roomLabel(e.src) + ' → ' + roomLabel(e.dst) + '  (' + e.name + ')'));
  }
  card.append(ed);
  card.append(reqEditor({
    nullable: true, nullLabel: 'Free: open from the start (null)',
    get: () => (DOC.gates[flag] || {}).req || null,
    set: (r) => edit(() => { ensureGate(flag).req = r; }, { keepInspector: true }),
  }));
  card.append(noteField(() => ensureGate(flag), 'note', { peek: () => peekGate(flag) }));
  return card;
}

Object.assign(LE, { renderGates });
})(window.LogicEditor || (window.LogicEditor = {}));
