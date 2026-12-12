import { $, send, note, size, explain } from "./io.js";
const modes = { compact: "紧凑档", rapid: "速查档" },
  ops = { pack: "制包", restore: "复原", inspect: "查包" };
let policy;
export function bindPolicy(refresh) {
  for (const [id, path] of [
    ["change", "switch"],
    ["undo", "undo"],
  ])
    $(id).onclick = async () => {
      const fields = { epoch: policy.epoch };
      if (id === "change")
        fields.mode = policy.mode === "compact" ? "rapid" : "compact";
      try {
        const state = await send(path, fields, "");
        note(`第 ${state.epoch} 代已启用${modes[state.mode]}`);
      } catch (e) {
        note(explain(e));
      } finally {
        await refresh();
      }
    };
}
export function report(state) {
  const { process: p, active, done } = state;
  policy = state.policy;
  $("health").parentElement.classList.remove("offline");
  $("health").textContent = "服务在线";
  $("proc").textContent = `进程 ${p.pid} · ${p.instance.slice(0, 8)}`;
  $("strategy").textContent = modes[policy.mode];
  $("epoch").textContent = `第 ${policy.epoch} 代`;
  $("explain").textContent =
    policy.mode === "compact"
      ? "顺序查找底本块，适合临时空间有限的场景。"
      : "建立临时索引，适合块数较多的文件。";
  $("change").disabled = false;
  $("change").textContent =
    "切换到" + modes[policy.mode === "compact" ? "rapid" : "compact"];
  $("undo").disabled = !policy.previous;
  $("seats").textContent = `${active.length} / 4`;
  $("slots").innerHTML = Array.from(
    { length: 4 },
    (_, i) => `<span class="${i < active.length ? "used" : ""}"></span>`,
  ).join("");
  $("memory").textContent = p.VmRSS
    ? `驻留 ${size(p.VmRSS * 1024)} · ${p.Threads} 个线程`
    : `运行 ${Math.floor(p.uptime_ms / 1000)} 秒`;
  $("log").innerHTML =
    [...active, ...done.reverse()]
      .map(
        (r) =>
          `<tr><td>#${r.ticket}</td><td>${ops[r.op]}</td><td>${r.editions.map((i) => i.name + " #" + i.rev).join(" → ") || "外部包"}</td><td>${modes[r.mode]} · ${r.epoch}</td><td>${r.reused?.toLocaleString() ?? "—"}</td><td>${r.ms ?? Math.round((state.now - r.start) / 1e6)} ms</td><td class="${r.status === 200 ? "ok" : r.status ? "bad" : ""}">${!r.status ? "处理中" : r.status === 200 ? "已完成" : "拒绝 " + r.status}</td></tr>`,
      )
      .join("") ||
    '<tr><td colspan="7" class="empty">制作、查验或复原增量包后，可在这里核对结果。</td></tr>';
}
