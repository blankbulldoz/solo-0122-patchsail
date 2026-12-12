import { $, send, size, url, note, explain } from "./io.js";
let expected, signature;
function edit(item) {
  expected = item?.rev || 0;
  $("caption").textContent = item ? "替换原件" : "装入原件";
  $("filename").value = item?.name || "";
  $("filename").readOnly = !!item;
  $("error").textContent = "";
  $("upload").value = "";
  $("editor").showModal();
}
export function initLibrary(refresh) {
  $("add").onclick = () => edit();
  $("close").onclick = () => $("editor").close();
  $("pattern").onchange = () => {
    const upload = $("pattern").value === "file";
    $("amount").hidden = upload;
    $("blocks").disabled = upload;
    $("filebox").hidden = !upload;
  };
  $("form").onsubmit = async (e) => {
    e.preventDefault();
    $("save").disabled = true;
    try {
      const name = $("filename").value,
        pattern = $("pattern").value,
        blocks = $("blocks").value;
      if (pattern === "file") {
        const file = $("upload").files[0];
        if (!file) throw Error("请选择待上传文件");
        await send("item", { name, expected }, file);
      } else await send("sample", { name, pattern, blocks, expected }, "");
      $("editor").close();
      await refresh();
      note("原件已装入");
    } catch (err) {
      $("error").textContent = explain(err);
    } finally {
      $("save").disabled = false;
    }
  };
  $("seed").onclick = async () => {
    $("seed").disabled = true;
    try {
      for (const [name, pattern] of [
        ["Bay-01", "plain"],
        ["Bay-02", "edit"],
        ["Bay-03", "turn"],
      ])
        await send("sample", { name, pattern, blocks: 4096, expected: 0 }, "");
      note("示例已就绪，可以制作增量包");
    } catch (err) {
      note(explain(err));
    } finally {
      await refresh();
      $("seed").disabled = false;
    }
  };
  $("items").onclick = async (e) => {
    const el = e.target.closest("button");
    if (!el) return;
    const { name, rev } = el.dataset;
    if (el.value === "edit") edit({ name, rev });
    else if (confirm(`撤下 ${name} 第 ${rev} 号原件？`)) {
      try {
        await send("drop", { name, nameRev: rev }, "");
        await refresh();
      } catch (err) {
        note(explain(err));
      }
    }
  };
}
export function library({ items, patterns, process }) {
  const stamp = process.instance + JSON.stringify(items);
  if (stamp === signature) return;
  signature = stamp;
  if (!$("pattern").length) {
    for (const [value, text] of Object.entries({
      ...patterns,
      file: "待上传文件",
    }))
      $("pattern").add(new Option(text, value));
  }
  $("seed").hidden = items.some((i) => /^Bay-0[123]$/.test(i.name));
  $("space").textContent =
    `${items.length} / 24 件 · ${size(items.reduce((n, i) => n + i.size, 0))}`;
  $("items").innerHTML =
    items
      .map(
        (i) =>
          `<div class="item"><strong>${i.name}　<code>#${i.rev}</code></strong><small>${size(i.size)}　·　${i.sha.slice(0, 12)}</small><div class="actions"><a href="${url("item", { name: i.name, nameRev: i.rev })}">下载</a><button data-name="${i.name}" data-rev="${i.rev}" value="edit">替换</button><button data-name="${i.name}" data-rev="${i.rev}">撤下</button></div></div>`,
      )
      .join("") ||
    `<div class="empty"><svg width="114" height="80" viewBox="0 0 114 80" fill="none"><path d="m15 55 41-16 43 16-43 17Z" fill="#dce6ec"/><path d="m15 44 41-16 43 16-43 17Z" stroke="#70909e" fill="#fff"/><path d="m15 31 41-16 43 16-43 17Z" stroke="#145b57" fill="#d1e9e4"/><path d="m45 31 10-4 11 4-10 4Z" fill="#d49c46"/></svg>还没有原件<br>装入待上传文件或载入示例</div>`;
  for (const id of ["base", "target"]) {
    const el = $(id),
      v = el.value;
    el.replaceChildren();
    for (const i of items) {
      const opt = new Option(
        `${i.name}  ·  #${i.rev}  ·  ${size(i.size)}`,
        i.rev,
      );
      opt.dataset.name = i.name;
      el.add(opt);
    }
    if (!items.length) el.add(new Option("请先装入原件", ""));
    el.value = v;
    if (el.selectedIndex < 0)
      el.selectedIndex = id === "target" && items.length > 1 ? 1 : 0;
  }
  $("produce").disabled = !items.length || $("produce").dataset.busy === "1";
}
