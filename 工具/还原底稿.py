"""将选中的制作材料补回当前仓库。默认只估算空间。只用 Python 标准库。"""
from pathlib import Path, PurePosixPath
import argparse, csv, hashlib, shutil, stat, sys, os, zipfile
from contextlib import ExitStack

ROOT = Path(__file__).resolve().parents[1]
NAMES = {
    '02': ('02-历史工程与素材.zip', '巨龙的黎明·历史工程与素材'),
    '03': ('03-渲染缓存.zip', '巨龙的黎明·渲染缓存'),
    '04': ('04-分册与原始EPUB.zip', '巨龙的黎明·原著存档')
}

def table(name):
    with (ROOT / '管理' / name).open(encoding='utf-8-sig', newline='') as fp:
        return list(csv.DictReader(fp))

def target(rel):
    p = PurePosixPath(rel)
    if (not p.parts or p.parts[0] not in {'work', '原始合集', 'outputs'} or
        p.is_absolute() or '..' in p.parts or any(x.startswith('.') for x in p.parts) or
        ':' in rel or '\\' in rel or str(p) != rel):
        raise ValueError('意外的归档路径 ' + rel)
    dst = ROOT
    for part in p.parts:
        dst /= part
        if dst.is_symlink():
            raise ValueError('路径经过符号链接 ' + rel)
    if ROOT not in dst.resolve().parents:
        raise ValueError('目标超出仓库 ' + rel)
    return dst

def transfer(src, out=None):
    h = hashlib.sha256()
    for b in iter(lambda: src.read(2**20), b''):
        h.update(b)
        if out is not None:
            out.write(b)
    return h.hexdigest()

def main():
    p = argparse.ArgumentParser(description='将可选 ZIP 放回原来的目录。保留已存在的文件，遇到冲突即停止。')
    p.add_argument('--packages', type=Path, help='存放 ZIP 的目录，默认检查仓库的上一级')
    p.add_argument('--include', choices=sorted(NAMES), nargs='+', default=[], help='选 02 历史、03 缓存、04 原著，可多选')
    p.add_argument('--stage', action='store_true', help='额外为旧脚本复制出 work/stageB 和 work/stage02')
    p.add_argument('--write', action='store_true', help='执行操作，省略时只检查并估算空间')
    a = p.parse_args()
    if not a.include and not a.stage:
        p.error('用 --include 02 03 04 选择归档，或用 --stage 重建暂存目录')
    directory = (a.packages or ROOT.parent).expanduser().resolve()
    archives = table('归档清单.csv')
    jobs = []
    skipped = 0
    with ExitStack() as stack:
        def plan(row, dest, source):
            nonlocal skipped
            dst = target(dest)
            n = int(row['字节数'])
            h = row['SHA256']
            if os.path.lexists(dst):
                if dst.is_file() and dst.stat().st_size == n:
                    with dst.open('rb') as current:
                        if transfer(current) == h:
                            skipped += 1
                            return
                raise ValueError('已有不同版本，未覆盖 ' + dest)
            jobs.append((source, dst, n, h))

        for number in sorted(set(a.include)):
            name, prefix = NAMES[number]
            path = directory / name
            if not a.packages and not path.is_file():
                path = directory / '巨龙的黎明·离线迁移' / name
            if not path.is_file():
                p.error('找不到 ' + name + '，请用 --packages 指定 ZIP 所在的文件夹')
            z = stack.enter_context(zipfile.ZipFile(path))
            records = [r for r in archives if r['压缩包'] == name]
            if len(z.infolist()) != len(records) or not records:
                raise ValueError('文件数不一致 ' + name)
            for row in records:
                rel = row['相对路径']
                member = z.getinfo(prefix + '/' + rel)
                if (member.file_size != int(row['字节数']) or member.is_dir() or
                    stat.S_ISLNK(member.external_attr >> 16)):
                    raise ValueError('文件不匹配 ' + member.filename)
                plan(row, rel, lambda z=z, m=member: z.open(m))
        if a.stage:
            folders = {'outputs/巨龙的黎明·第一集/': 'work/stageB/',
                       'outputs/巨龙的黎明·第二集/': 'work/stage02/'}
            for row in table('项目文件清单.csv'):
                for old, new in folders.items():
                    rel = row['相对路径']
                    if rel.startswith(old):
                        path = target(rel)
                        if not path.is_file():
                            raise ValueError('缺少分集文件 ' + rel)
                        plan(row, new + rel[len(old):], lambda p=path: p.open('rb'))
        if len(set(x[1] for x in jobs)) != len(jobs):
            raise ValueError('清单存在路径冲突')
        total = sum(j[2] for j in jobs)
        free = shutil.disk_usage(ROOT).free
        print('已有 %d 份相同文件，需补 %d 份，约 %.3f GB。当前可用 %.2f GB。' %
              (skipped, len(jobs), total/1e9, free/1e9), flush=True)
        if not a.write:
            print('仅预检。确认后在相同命令末尾加 --write。')
            return
        if free < total + 128 * 1024**2:
            sys.exit('磁盘空间不足。')
        for i, (source, dst, size, h) in enumerate(jobs, 1):
            dst.parent.mkdir(parents=True, exist_ok=True)
            with source() as inp:
                stream = dst.open('xb')
                try:
                    with stream as out:
                        actual = transfer(inp, out)
                    if actual != h or dst.stat().st_size != size:
                        raise ValueError('内容校验失败 ' + dst.name)
                except BaseException:
                    dst.unlink()
                    raise
            if i % 250 == 0 or size > 500000000:
                print('已核对并还原 %d / %d' % (i, len(jobs)), flush=True)
    print('完成。所有本次写入的文件均已核对 SHA-256。')

if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        sys.exit('已停止。' + str(exc))
