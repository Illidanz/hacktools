import struct

from hacktools import common, nitro


def make_nclr(path, palettes, colornum=0x10, datasize=None, ids=None):
    """Write a synthetic NCLR file: TTLP with the given palettes, optional PMCP with ids."""
    data = b"".join(struct.pack("<H", color) for palette in palettes for color in palette)
    if datasize is None:
        datasize = len(data)
    depth = 4 if colornum == 0x100 else 3
    ttlp = b"TTLP" + struct.pack("<IIIII", 0x18 + len(data), depth, 0, datasize, 0x10) + data
    sections = [ttlp]
    if ids is not None:
        idbytes = b"".join(struct.pack("<H", i) for i in ids)
        sections.append(b"PMCP" + struct.pack("<IHHI", 0x10 + len(idbytes), len(ids), 0xBEEF, 8) + idbytes)
    body = b"".join(sections)
    header = b"RLCN" + struct.pack("<HHIHH", 0xFEFF, 0x0100, 0x10 + len(body), 0x10, len(sections))
    path.write_bytes(header + body)
    return str(path)


def palette(value, colornum=0x10):
    return [value] * colornum


def test_nclr_with_index(tmp_path):
    palettes = [palette(0x0421 * (i + 1)) for i in range(3)]
    nclr = nitro.readNCLR(make_nclr(tmp_path / "a.NCLR", palettes, ids=[0, 2, 5]))
    assert sorted(nclr) == [0, 2, 5]
    assert nclr[5][0] == common.readPalette(0x0421 * 3)


def test_nclr_data_size_smaller_than_section(tmp_path):
    # The TTLP data size says 4 palettes, the section holds 12 and PMCP lists ids 1..12 (#5)
    palettes = [palette(0x0421 * i) for i in range(1, 13)]
    nclr = nitro.readNCLR(make_nclr(tmp_path / "b.NCLR", palettes, datasize=4 * 0x20, ids=list(range(1, 13))))
    assert sorted(nclr) == list(range(13))  # ids 1..12, plus the fallback for index 0
    for i in range(1, 13):
        assert nclr[i][0] == common.readPalette(0x0421 * i)


def test_nclr_without_index(tmp_path):
    palettes = [palette(0x0421 * (i + 1)) for i in range(2)]
    nclr = nitro.readNCLR(make_nclr(tmp_path / "c.NCLR", palettes))
    assert sorted(nclr) == [0, 1]
    assert nclr[1][0] == common.readPalette(0x0421 * 2)
