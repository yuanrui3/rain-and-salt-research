"""Count potential camera calibration records without opening ZIP members."""
import hashlib
import io
import re
import sys
import zipfile

DIGEST = 'c350b7831b86dcad1a5a0f5ec8e8a56b7311ead4cf81d1135427ad9a0637d5b9'


def inventory(data):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
    if len(names) != len(set(names)):
        raise ValueError('duplicate names')
    candidates = [m[1] for name in names
                  if (m := re.fullmatch(r'README/cam-calib-([0-9]{6})/(?:cam-calib/)?cam_07[.]stv',name))]
    return len(names),len(candidates),len(set(candidates)),sum('tvbtf20' in n.lower() for n in names)


def main():
    if sys.argv[1:] == ['--source']:
        data = sys.stdin.buffer.read(1800001)
        if len(data) != 1260407 or hashlib.sha256(data).hexdigest() != DIGEST:
            raise ValueError('unexpected dome specification')
        counts = inventory(data)
        assert counts == (641,13,12,0)
        print('entries, camera 7 paths, calibration labels, rock identifiers',*counts)
    elif not sys.argv[1:]:
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w') as archive:
            for item in ['111111/cam_07.stv','111111/cam-calib/cam_07.stv',
                         '222222/cam_07.stv','333333/cam_08.stv','444444/cam_07.stv.old',
                         'bad/cam_07.stv','000000/tvBTF20.txt']:
                archive.writestr('README/cam-calib-'+item,b'')
        assert inventory(buf.getvalue()) == (7,3,2,1)
        print('PASS synthetic directory check')
    else:
        raise SystemExit('use --source with the original ZIP on standard input')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
