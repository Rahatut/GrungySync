import { html, useState } from "../lib.js";
export const Button = ({ kind = "", ...p }) => html`<button class=${"btn " + kind} ...${p} />`;
export const Card = ({ children, kind = "" }) => html`<article class=${"card " + kind}>${children}</article>`;
export function Form({ onSubmit, label, children }) {
  const [error, setError] = useState(""), [busy, setBusy] = useState(false);
  const submit = async (e) => {
    e.preventDefault(); const form = e.target; setBusy(true); setError("");
    try { await onSubmit(Object.fromEntries(new FormData(form)), e); form.reset(); }
    catch (err) { setError(err.message); }
    setBusy(false);
  };
  return html`<form onSubmit=${submit}>${children}<p class="error" role="alert">${error}</p><${Button} disabled=${busy}>${label}<//></form>`;
}
