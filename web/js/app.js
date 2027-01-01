import { html, render, useState, useEffect } from "./lib.js";
import { api } from "./api.js";
import { AuthProvider, useAuth } from "./context/auth.js";
import { Layout } from "./components/Layout.js";
import { Login } from "./pages/Login.js";
import { Feed } from "./pages/Feed.js";
import { Spaces } from "./pages/Spaces.js";
function App() {
  const { user } = useAuth(), [page, setPage] = useState("Feed"), [spaces, setSpaces] = useState(null);
  const reload = async () => setSpaces(await api("/spaces"));
  useEffect(() => { user ? reload() : setSpaces(null); }, [user?.id]);
  if (!user) return html`<${Login} />`;
  return html`<${Layout} page=${page} setPage=${setPage}>${spaces && (page === "Feed"
    ? html`<${Feed} spaces=${spaces} />` : html`<${Spaces} spaces=${spaces} reload=${reload} />`)}<//>`;
}
render(html`<${AuthProvider}><${App} /><//>`, document.getElementById("root"));
