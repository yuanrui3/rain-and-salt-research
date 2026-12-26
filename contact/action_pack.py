"""Dense fixed-width labels. Size and number of records are supplied externally."""


def width(size):
    if type(size) is not int or size<1:
        raise ValueError('Invalid alphabet')
    return (size-1).bit_length()


def pack(size,ranks):
    bits = width(size)
    buffer = used = 0
    out = bytearray()
    for rank in ranks:
        if type(rank) is not int or not 0<=rank<size:
            raise ValueError('Invalid label')
        buffer |= rank<<used
        used += bits
        while used>=8:
            out.append(buffer&255)
            used -= 8
            buffer >>= 8
    if used:
        out.append(buffer)
    return bytes(out)


def unpack(size,count,data):
    bits = width(size)
    if type(count) is not int or count<0 or len(data)!=(bits*count+7)//8:
        raise ValueError('Invalid record count or payload length')
    buffer = used = cursor = 0
    mask = (1<<bits)-1
    for _ in range(count):
        while used<bits:
            buffer |= data[cursor]<<used
            cursor += 1
            used += 8
        rank = buffer&mask
        if rank>=size:
            raise ValueError('Unused label')
        buffer >>= bits
        used -= bits
        yield rank
    if buffer:
        raise ValueError('Nonzero padding')
