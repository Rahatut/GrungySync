export async function api(path, body, method = body ? "POST" : "GET") {
  const token = localStorage.getItem("token");
  const res = await fetch("/api" + path, {
    method,
    headers: { "Content-Type": "application/json", ...(token && { Authorization: "Bearer " + token }) },
    body: body && JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (res.status === 401 && token) { localStorage.removeItem("token"); location.reload(); }
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Check the length and format of your input");
  return data;
}
