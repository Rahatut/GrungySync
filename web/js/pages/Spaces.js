import { html, useState } from "../lib.js";
import { api } from "../api.js";
import { Button, Card, Form } from "../components/ui.js";
export function Spaces({ spaces, reload }) {
  const [board, setBoard] = useState({});
  const show = async (id) => setBoard({ id, rows: await api(`/spaces/${id}/leaderboard`) });
  return html`<div>${spaces.map((s) => html`<${Card} key=${s.id}><h2>${s.name}</h2><p class="meta">Invite code <b>${s.code}</b></p>
      <${Button} kind="ghost" onClick=${() => show(s.id)}>Show leaderboard<//>
      ${board.id === s.id && html`<ol>${board.rows.map((r) => html`<li>${r.username}: ${r.points} points</li>`)}</ol>`}<//>`)}
    <${Card}><${Form} label="Join space" onSubmit=${async (d) => { await api("/spaces/join", d); await reload(); }}><input name="code" placeholder="Invite code" required /><//><//>
    <${Card}><${Form} label="Create space" onSubmit=${async (d) => { await api("/spaces", d); await reload(); }}><input name="name" placeholder="Space name, e.g. Film photography" required minlength="2" maxlength="40" /><//><//></div>`;
}
