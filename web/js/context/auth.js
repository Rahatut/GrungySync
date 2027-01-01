import { html, createContext, useContext, useState, useEffect } from "../lib.js";
import { api } from "../api.js";
const Ctx = createContext();
export const useAuth = () => useContext(Ctx);
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const refresh = () => localStorage.getItem("token") && api("/me").then(setUser);
  useEffect(() => { refresh(); }, []);
  const signIn = async (mode, creds) => { localStorage.setItem("token", (await api("/" + mode, creds)).token); await refresh(); };
  const signOut = () => { localStorage.removeItem("token"); setUser(null); };
  return html`<${Ctx.Provider} value=${{ user, refresh, signIn, signOut }}>${children}<//>`;
}
