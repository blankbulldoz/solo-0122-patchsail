import { $, send } from "./io.js";
import { library, initLibrary } from "./materials.js";
import { bindPolicy, report } from "./live.js";
import { bindTransfer } from "./transfer.js";
let sequence = 0;
async function refresh() {
  const token = ++sequence;
  try {
    const state = await send("live");
    if (token === sequence) {
      library(state);
      report(state);
    }
  } catch {
    if (token === sequence) {
      $("health").textContent = "连接中断";
      $("health").parentElement.classList.add("offline");
    }
  }
}
initLibrary(refresh);
bindTransfer(refresh);
bindPolicy(refresh);
refresh();
setInterval(refresh, 1000);
