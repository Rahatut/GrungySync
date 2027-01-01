import { html, useState } from "../lib.js";
import { useAuth } from "../context/auth.js";
import { Button, Card, Form } from "../components/ui.js";
export function Login() {
  const { signIn } = useAuth(), [mode, setMode] = useState("login");
  return html`<main class="column"><h1>GrungySync</h1><p>Talk about your hobbies with people who share them.</p>
    <${Card}><${Form} label=${mode === "login" ? "Log in" : "Sign up"} onSubmit=${(d) => signIn(mode, d)}>
      <input name="username" placeholder="Username" required minlength="3" /><input name="password" type="password" placeholder="Password (8+ characters)" required minlength="8" /><//>
    <${Button} kind="ghost" onClick=${() => setMode(mode === "login" ? "signup" : "login")}>${mode === "login" ? "New here? Sign up" : "Have an account? Log in"}<//><//></main>`;
}
