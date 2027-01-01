import { html } from "../lib.js";
import { useAuth } from "../context/auth.js";
import { Button } from "./ui.js";
export function Layout({ page, setPage, children }) {
  const { user, signOut } = useAuth();
  const tab = (name) => html`<${Button} kind=${"ghost" + (page === name ? " on" : "")} onClick=${() => setPage(name)}>${name}<//>`;
  return html`<div><nav class="nav"><span class="logo">GrungySync</span>${tab("Feed")}${tab("Spaces")}<span class="meta">${user.points} pts</span>
    <${Button} kind="ghost" onClick=${signOut}>Log out<//></nav><main class="column">${children}</main></div>`;
}
