from sail.http.response import Reply


def transfer(service, req):
    op = req.path.split("/")[-1]
    refs = [] if op == "inspect" else [req.ref("base")]
    if op == "pack":
        refs.append(req.ref("target"))
        raw = None
    else:
        raw = req.body()
    content, record = service.run(op, refs, raw)
    if op == "inspect":
        response = Reply.json(content)
    else:
        name = "transfer.ps01" if op == "pack" else "restored.bin"
        response = Reply.file(content, name)
    return response.marked(record)
