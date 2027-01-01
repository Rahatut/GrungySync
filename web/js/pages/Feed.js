import { html, useState, useEffect } from "../lib.js";
import { api } from "../api.js";
import { useAuth } from "../context/auth.js";
import { Button, Card, Form } from "../components/ui.js";
import { PostCard } from "../components/PostCard.js";
export function Feed({ spaces }) {
  const [posts, setPosts] = useState(null), [page, setPage] = useState(0), { refresh } = useAuth();
  const load = async () => { setPosts(await api("/feed?page=" + page)); refresh(); };
  useEffect(() => { load(); }, [page]);
  if (!spaces.length) return html`<${Card}>Open Spaces to create one or join with an invite code.<//>`;
  return html`<div>
    <${Card}><${Form} label="Post" onSubmit=${async (d) => { await api("/posts", { ...d, space_id: Number(d.space_id) }); await load(); }}>
      <select name="space_id">${spaces.map((s) => html`<option value=${s.id}>${s.name}</option>`)}</select>
      <input name="title" placeholder="Title (optional)" maxlength="100" /><textarea name="body" rows="3" placeholder="What have you been making, playing or reading?" required minlength="10"></textarea><//><//>
    ${posts?.length === 0 && html`<${Card}>No posts here yet. Start the first talk.<//>`}
    ${posts?.map((p) => html`<${PostCard} key=${p.id} post=${p} reload=${load} />`)}
    ${page > 0 && html`<${Button} onClick=${() => setPage(page - 1)}>Previous<//> `}
    ${posts?.length === 20 && html`<${Button} onClick=${() => setPage(page + 1)}>More posts<//>`}</div>`;
}
