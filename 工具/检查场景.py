"""在 Blender 后台逐个打开两集的发布工程。只读。详见 README。"""
import bpy
import json
import hashlib
import math
import sys
from pathlib import Path

if not bpy.app.background:
    raise RuntimeError('请在 Blender 后台运行，避免替换正在编辑的场景。')

ROOT = Path(__file__).resolve().parents[1] / 'outputs'
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
dirs = [Path(v).resolve() for v in args] or [ROOT / f'巨龙的黎明·第{i}集' for i in '一二']
assert len(dirs) == 2
n = 0

def packed(datablock):
    return bool(getattr(datablock, 'packed_file', None) or getattr(datablock, 'packed_files', None))

for directory, expected in zip(dirs, [3, 4]):
    files = sorted(directory.rglob('*.blend'))
    assert len(files) == expected, (directory.name, len(files))
    for path in files:
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
        data = bpy.data
        scene = bpy.context.scene
        pictures = [im for im in data.images if im.source in {'FILE', 'MOVIE', 'TILED', 'SEQUENCE'} and im.filepath]
        dependencies = [*pictures, *data.sounds, *data.libraries, *data.movieclips,
                        *(f for f in data.fonts if f.filepath and f.filepath != '<builtin>')]
        external = [d.name for d in dependencies if not packed(d)]
        refs = {v for v in bpy.utils.blend_paths(absolute=False, packed=False) if v and v != '<builtin>'}
        missing = [v for v in refs if not v.startswith('//') or
                   directory not in (path.parent / v[2:]).resolve().parents or
                   not (path.parent / v[2:]).resolve().is_file()]
        assert not external and not missing, (path.name, external, missing)
        for sound in data.sounds:
            assert sound.filepath.startswith('//') and packed(sound)
            audio_file = Path(bpy.path.abspath(sound.filepath)).resolve()
            assert directory in audio_file.parents and audio_file.is_file()
            assert hashlib.sha256(sound.packed_file.data).digest() == hashlib.sha256(audio_file.read_bytes()).digest(), audio_file.name
        for image in pictures:
            assert packed(image) and image.filepath.startswith('//')
            original = directory.parents[1] / 'work' / 'grove' / 'geo' / image.name
            if original.is_file():
                assert hashlib.sha256(image.packed_file.data).digest() == hashlib.sha256(original.read_bytes()).digest(), image.name
        collections = [c for c in data.collections if c.asset_data]
        actions = [a for a in data.actions if a.asset_data]
        rigs = [o for o in data.objects if o.type == 'ARMATURE']
        assert rigs and len(data.meshes)
        report = {'文件': path.name, '场景': len(data.scenes), '骨架': len(rigs), '图像':len(pictures),
                  '声音':len(data.sounds), '外部缺失':len(missing), '角色集合':len(collections), '动作资产':len(actions)}
        if path.parent == directory:
            r = scene.render
            assert (scene.frame_start, scene.frame_end) == (1,7200)
            assert (r.resolution_x, r.resolution_y, r.fps, r.fps_base)==(3840,2160,24,1.0)
            assert len(scene.timeline_markers) == (60 if expected == 3 else 95)
            strips = list(scene.sequence_editor.strips)
            assert len(strips) == 3 and all(strip.frame_final_duration == 7200 and packed(strip.sound) for strip in strips)
            for f in (1,3600,7200):
                scene.frame_set(f)
                assert scene.camera and all(math.isfinite(v) for row in scene.camera.matrix_world for v in row)
            report.update({'镜头': len(scene.timeline_markers), '总帧':scene.frame_end, '分轨': len(strips)})
        elif path.name in {'龙族角色.blend', '五人角色.blend'}:
            assert (len(collections), len(actions)) == (5, 31 if expected == 3 else 34)
            for c in collections:
                assert any(o.type == 'ARMATURE' for o in c.all_objects)
        elif '对白试演' in path.name:
            assert any(packed(v) for v in data.sounds)
        elif '造型室' in path.name:
            assert scene.frame_end == 480
        print('CHECK', json.dumps(report, ensure_ascii=False), flush=True)
        n += 1
print('共核对 %d 份 Blender 工程。' % n, flush=True)
