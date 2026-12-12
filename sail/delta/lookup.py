from sail.objects.image import BLOCK


def compact(image):
    chunks = tuple(image.blocks())

    def locate(block):
        try:
            return chunks.index(block) * BLOCK
        except ValueError:
            return None

    return locate


def rapid(image):
    positions = {}
    for i, block in enumerate(image.blocks()):
        positions.setdefault(block, i * BLOCK)
    return positions.get


ENGINES = {"compact": compact, "rapid": rapid}
