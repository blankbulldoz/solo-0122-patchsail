# 缀帆

使用 Python 3.11 以上版本和现代浏览器，在受信的隔离环境传送增量文件。仅用标准库，无外部依赖。运行 `python3 serve.py`，访问 `http://127.0.0.1:8762`。进程退出即释放内存中的全部文件。自动化测试延期。

## 第一次传输

点「载入示例文件」得到三件 4 MiB 的文件。底本 Bay-01 是原序，Bay-02 是间改，Bay-03 是轮移。制作并保存增量包后，切到「查包与复原」，选中刚才下载的包，校验后下载复原件。可与目标文件的下载结果逐字节比较。接收端只需相同内容的底本和包。想观察热切时，可在另一个页面保持处理记录可见，切换到速查档，再退回。两页共用同一进程，操作前核对代号。

## 在隔离 Linux 环境运行

本机有 `python:3.12-slim-bookworm` 镜像时可以离线构建。仅把端口映射到本机，勿暴露到公网。容器内用非特权账号运行，无须挂载宿主目录。

```sh
docker build -t patchsail:local .
docker run --rm --cpus 2 --memory 384m -p 127.0.0.1:8762:8762 patchsail:local
```

本机进程可用 `SAIL_PORT`、`SAIL_BIND` 修改监听地址，用 `SAIL_LOG=1` 开启访问记录。原件和统计按进程隔离。Linux 的 `/proc/self/status` 可提供驻留量、峰值和线程数，其他平台若无该文件只显示基础进程信息。

## HTTP 调用约定

接口统一位于 `/sail/` 下。参数都放在查询串，上传正文是原始字节，操作类请求可以使用空正文。列表和回执为 JSON。原件的 `rev` 与策略的 `epoch` 各自递增。失败返回 `error` 与 HTTP 状态。所有时间点以同一进程的单调时钟纳秒表示。

| 方法及路径 | 参数 | 交付 |
| --- | --- | --- |
| GET live | 无 | 当前件、样本名、策略、最近 32 次变更、在途和完成记录、进程信息 |
| POST sample | name, expected, pattern, blocks | 生成 1 至 8192 块的样本，双列要求偶数 |
| POST item | name, expected | 装入正文，和样本共用目录 |
| GET item | name, nameRev | 原件字节 |
| POST drop | name, nameRev | 撤下当前件 |
| POST pack | base, baseRev, target, targetRev | PS01 增量包 |
| POST inspect | 正文为包 | 两端长度和摘要、段数、引用和原文字节数 |
| POST restore | base, baseRev，正文为包 | 完整目标字节 |
| POST switch | epoch, mode | 切换到 compact 或 rapid |
| POST undo | epoch | 上一次档位以新代生效 |

制包、查包与复原的成功响应带 `X-Sail-` 前缀的 `ticket`、`mode`、`epoch`、`ms`、`reused`、`segments`、`sha`。其中 `sha` 是目标摘要。`client.link.Link` 可连接正在运行的服务，调用 `call` 返回结果和去掉前缀的头字段。包格式、边界和样本定义见 [产品规格](PROJECT_SPEC.md)。

## 可复用的负载

每条示例命令在回环地址启动一个临时 HTTP 服务，使用完即关闭。不会触碰当前网页的文件。`python3 -m client.example restore edit 4096` 输出接收摘要与目标摘要。操作名还可以用 `sample`、`upload`、`replace`、`download`、`drop`、`pack`、`inspect`、`switch`、`undo` 或 `live`。

`python3 -m client.load edit 4096 2 16 plain` 连续运行紧凑、切换、速查、退回、退回后五段流量。参数依次为目标样式、块数、并发数、每段请求数、底本样式。建议并发 1 至 4，每段 16 至 24 次。可换成 `plain` 原序、`turn` 轮移、`back` 逆排、`edit` 间改、`slip` 前插、`same` 复写、`twins` 双列、`short` 尾缺或 `other` 异源。输出中每个窗口的 `rows` 按发起序号记录收到的字节数、包摘要、响应头和端到端毫秒数 `wall`。P95 取排序后向上取整的第 95 百分位，`rate` 为每秒完成数。传输耗时不含客户端另外计算摘要的时间。`live.done` 以服务完成顺序记录，与 `rows` 用请求号对照。变更是否真的落在某次请求内部，以该请求的 `start`、`end` 和变更 `at` 判断。短操作可能已经结束，单靠发出变更不能证明重叠。

```sh
docker run --rm --network none --cpus 2 --memory 384m patchsail:local python3 -m client.load edit 4096 2 16 plain
```
