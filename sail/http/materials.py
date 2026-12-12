from sail.errors import number
from sail.http.response import Reply
from sail.objects.image import Image
from sail.objects.samples import make_sample


def materials(service, req):
    catalog = service.catalog
    if req.method == "GET":
        with service.lock:
            item = catalog.get(*req.ref())
        return Reply.file(item.image.body, item.name + ".bin")
    if req.path == "/sail/drop":
        with service.lock:
            return Reply.json(catalog.remove(*req.ref()))
    name = req.text("name")
    expected = number(req.text("expected"))
    if req.path == "/sail/sample":
        image = make_sample(req.text("pattern"), number(req.text("blocks"), 1, 8192))
    else:
        image = Image.read(req.body())
    with service.lock:
        info = catalog.put(name, expected, image)
    return Reply.json(info, 201)
