import { $, send, save, size, current, explain } from "./io.js";
export function bindTransfer(refresh) {
  let receiving = false;
  const choose = (value) => {
    receiving = value;
    $("packing").classList.toggle("selected", !value);
    $("receiving").classList.toggle("selected", value);
    $("goal").hidden = value;
    $("incoming").hidden = !value;
    $("produce").textContent = value
      ? "复原并下载目标文件 ↓"
      : "制作并下载增量包 ↓";
    $("outcome").textContent = value
      ? "复原时核对底本与目标的完整摘要。"
      : "按 1 KiB 分块，可复用的内容从底本读取。";
  };
  $("packing").onclick = () => choose(false);
  $("receiving").onclick = () => choose(true);
  async function perform(inspect) {
    const button = $("produce");
    button.dataset.busy = "1";
    for (const id of ["produce", "inspect", "packing", "receiving"])
      $(id).disabled = true;
    const show = (s) => ($("outcome").textContent = s);
    try {
      const file = $("packet").files[0];
      if (receiving && !file) throw Error("请选择增量包");
      show("正在处理，请稍候…");
      if (inspect) {
        const x = await send("inspect", {}, file);
        show(
          `包校验通过 · 底本 ${x.base_sha.slice(0, 12)} · ${x.segments} 段 · 复用 ${size(x.reused)} · 目标 ${size(x.target_size)}`,
        );
        return;
      }
      const res = receiving
        ? await send("restore", current("base"), file)
        : await send("pack", { ...current("base"), ...current("target") }, "");
      const h = (k) => res.headers.get("X-Sail-" + k),
        n = await save(res, receiving ? "restored.bin" : "transfer.ps01");
      show(
        `请求 #${h("ticket")} · ${receiving ? "复原件" : "增量包"} ${size(n)} · 复用 ${size(+h("reused"))} · 目标摘要 ${h("sha").slice(0, 12)}`,
      );
    } catch (e) {
      show(explain(e));
    } finally {
      button.dataset.busy = "0";
      for (const id of ["inspect", "packing", "receiving"])
        $(id).disabled = false;
      button.disabled = !$("base").value;
      await refresh();
    }
  }
  $("produce").onclick = () => perform(false);
  $("inspect").onclick = () => perform(true);
}
