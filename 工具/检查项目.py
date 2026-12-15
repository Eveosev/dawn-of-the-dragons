"""核对《巨龙的黎明》迁移基线。只读，可在安装 Blender 前运行。"""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as src:
        for block in iter(lambda: src.read(2**20), b''):
            h.update(block)
    return h.hexdigest()

def main():
    p = argparse.ArgumentParser(description='检查本次迁移的初始快照。后续编辑过的文件会列为不同。')
    p.add_argument('--full', action='store_true', help='逐一计算工作文件的 SHA-256')
    p.add_argument('--git', action='store_true', help='运行 Git 检查，并核对本地 LFS 对象')
    args = p.parse_args()
    bad = []
    lfs = {}
    tracked = set()
    def check_file(path, size, h):
        if path.is_symlink() or not path.is_file() or ROOT not in path.resolve().parents:
            bad.append(('缺失或链接异常', path))
        elif path.stat().st_size != size:
            bad.append(('大小有变化', path))
        elif args.full and sha256(path) != h:
            bad.append(('内容有变化', path))
    index = ROOT / '管理' / '项目文件清单.csv'
    with index.open(encoding='utf-8-sig', newline='') as fp:
        records = list(csv.DictReader(fp))
    for row in records:
        r = row['相对路径']
        n = int(row['字节数'])
        h = row['SHA256']
        check_file(ROOT / r, n, h)
        if row['管理方式'] == 'Git LFS':
            lfs[h] = n
        if row['管理方式'].startswith('Git'):
            tracked.add(r)
    print('核对了 %d 个文件，含 %d 个不同的 LFS 对象。' % (len(records), len(lfs)), flush=True)
    if args.git:
        dot = ROOT / '.git'
        if not (dot / 'HEAD').is_file() or dot.is_symlink():
            bad.append(('缺少 Git 仓库，请完整解压 01 包', dot))
        else:
            for h, size in lfs.items():
                check_file(dot / 'lfs' / 'objects' / h[:2] / h[2:4] / h, size, h)
            if not shutil.which('git'):
                bad.append(('未安装 Git', ROOT))
            else:
                def git(*cmd):
                    proc = subprocess.run(['git', '-C', str(ROOT), *cmd], capture_output=True,
                                          env=dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0'))
                    if proc.returncode:
                        print(proc.stderr.decode('utf-8', errors='replace').strip()[:600])
                        bad.append(('Git 检查失败 ' + ' '.join(cmd), ROOT))
                    return proc.stdout.decode('utf-8', errors='replace').strip('\0\n')
                print('当前提交', git('log', '-1', '--oneline'))
                git('fsck', '--full', '--no-progress')
                found = set(git('ls-files', '-z').split('\0'))
                for name in (tracked | {'管理/项目文件清单.csv'}) - found:
                    bad.append(('Git 索引缺失', ROOT / name))
                version = git('lfs', 'version')
                if version:
                    print(version)
                    status = git('status', '--porcelain=v1')
                    if status:
                        print('Git 工作区有变动。', status[:900], sep='\n')
                        bad.append(('工作区与提交不同', ROOT))
                    else:
                        print('Git 工作区干净。')
    if bad:
        for message, path in bad[:40]:
            print(message, path)
        sys.exit('发现 %d 个差异。若尚未开始编辑，请先核对压缩包，再解压到一个新目录。' % len(bad))
    print('通过。' + ('已核对 SHA-256。' if args.full else '快速检查只核对存在性和大小。'))
if __name__ == '__main__':
    main()
