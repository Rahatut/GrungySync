import { html, useState } from "../lib.js";
import { api } from "../api.js";
import { Button, Card, Form } from "./ui.js";
const colors = ["#ff5a47", "#ffd23f", "#00cf35", "#b58cff", "#00b8ff"];
export function PostCard({ post: p, reload }) {
  const [open, setOpen] = useState(false);
  const act = async (path, body = {}) => { await api(path, body); await reload(); };
  return html`<${Card} kind="post">
    <div class="avatar" aria-hidden="true" style=${{ background: colors[p.author_id % 5] }}>${p.author[0].toUpperCase()}</div>
    <div class="meta"><b>${p.author}</b> in ${p.space}<span>${new Date(p.created).toLocaleDateString()}</span>
      ${!p.mine && html`<${Button} kind="ghost" onClick=${() => act(`/users/${p.author_id}/follow`)}>${p.following ? "Following" : "Follow"}<//>`}</div>
    ${p.title && html`<h2>${p.title}</h2>`}<p class="body">${p.body}</p>
    <div class="actions meta">
      <${Button} kind=${"ghost" + (p.liked ? " on" : "")} aria-pressed=${p.liked} onClick=${() => act(`/posts/${p.id}/like`)}>♥ ${p.likes}<//>
      <${Button} kind="ghost" onClick=${() => setOpen(!open)}>${p.comments.length} ${p.comments.length === 1 ? "comment" : "comments"}<//></div>
    ${open && html`<div>${p.comments.map((c) => html`<p key=${c.id}><b>${c.author}</b> ${c.body}</p>`)}
      <${Form} label="Reply" onSubmit=${(d) => act(`/posts/${p.id}/comments`, d)}><input name="body" placeholder="Add to the conversation" required minlength="2" /><//></div>`}
  <//>`;
}
