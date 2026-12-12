export const $ = (id) => document.getElementById(id);
export const size = (n) =>
  n >= 1048576
    ? `${+(n / 1048576).toFixed(3)} MiB`
    : n >= 1024
      ? `${+(n / 1024).toFixed(2)} KiB`
      : `${n} B`;
export const url = (op, fields) =>
  "/sail/" + op + "?" + new URLSearchParams(fields);
export async function send(op, fields = {}, body = null) {
  const res = await fetch(
    url(op, fields),
    body === null ? {} : { method: "POST", body },
  );
  if (!res.ok) throw Error((await res.json()).error || "服务暂时不可用");
  return res.headers.get("Content-Type").startsWith("application/json")
    ? res.json()
    : res;
}
export async function save(res, name) {
  const blob = await res.blob(),
    a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
  return blob.size;
}
let timer;
export function note(text) {
  clearTimeout(timer);
  $("notice").textContent = text;
  $("notice").hidden = false;
  timer = setTimeout(() => ($("notice").hidden = true), 4200);
}
export function explain(e) {
  return e instanceof TypeError ? "连接失败，请检查服务" : e.message;
}
export function current(id) {
  const el = $(id);
  return { [id]: el.selectedOptions[0].dataset.name, [id + "Rev"]: el.value };
}
