"""Build vertical (1080x1920) base videos for the Shorts: creator on top, the clip being reacted to on the bottom.

Source layout (2560x1440): clip panel x 110-1214, creator panel x 1345-2560 in split shots ('C');
full-frame creator in talking shots ('U'). In 'U' stretches the bottom half keeps playing a chosen
filler range of the clip (muted), so the bottom is never empty.
"""
import json, subprocess, os, sys

ROOT = 'video-projects/<slug>'  # EDIT: the project folder (reference copy from the gym-reaction project)
SRC = f'{ROOT}/raw/gym-reaction.mov'
LAYOUT = json.load(open(f'{ROOT}/work/layout.json'))
KEEP = json.load(open(f'{ROOT}/assets/gym-edl.json'))['keep']

SHORTS = {
    # name: segments (source seconds), filler clip range for U parts, bottom crop y per source range
    's1-pissed': dict(segs=[(20.5, 29.65), (30.8, 36.7), (37.85, 41.0), (41.5, 54.6), (58.2, 61.9)], filler=None, y=[((0, 999), 150)],
                      exact=[('C', 20.4, 29.7), ('U', 29.7, 39.3), ('C', 39.3, 41.0), ('U', 41.0, 62.4)]),
    's2-new-exercise': dict(segs=[(112.0, 165.0)], filler=(146.0, 157.8), y=[((0, 999), 459)]),
    's3-eight-plates': dict(segs=[(301.4, 355.0)], filler=(330.0, 342.0), y=[((0, 999), 260)]),
    's4-ruin-my-day': dict(segs=[(496.4, 499.3), (505.7, 510.85), (483.4, 486.2), (412.2, 440.1)], filler=None,
                           ffill=(443.5, 470.0),
                           y=[((443, 480), 60), ((480, 999), 150), ((0, 443), 60)],
                           exact=[('C', 410.0, 412.6), ('U', 412.6, 417.1), ('F', 417.1, 418.4), ('FC', 418.4, 419.2), ('F', 419.2, 422.5), ('U', 422.5, 443.0),
                                  ('C', 443.0, 508.0), ('U', 508.0, 514.3)]),
}


def layout_at(t, lay=None):
    for k, a, b in (lay or LAYOUT):
        if a <= t < b:
            return k
    return 'U'


def split(a, b, exact=None):
    """Intersect [a,b] with the EDL keep ranges, then split at layout boundaries."""
    lay = exact or LAYOUT
    out = []
    for ka, kb in KEEP:
        s, e = max(a, ka), min(b, kb)
        if e - s < 0.05:
            continue
        cuts = sorted({s, e} | {x for _, x0, x1 in lay for x in (x0, x1) if s < x < e})
        for i in range(len(cuts) - 1):
            out.append((cuts[i], cuts[i + 1], layout_at((cuts[i] + cuts[i + 1]) / 2, lay)))
    return out


def ycrop(spec, t):
    for (a, b), y in spec['y']:
        if a <= t < b:
            return y
    return 200


def build(name):
    spec = SHORTS[name]
    d = f'{ROOT}/shorts/{name}'
    os.makedirs(d, exist_ok=True)
    parts, timeline, filler_ptr, t_out = [], [], (spec['filler'] or (0, 0))[0], 0.0
    ff_ptr = (spec.get('ffill') or (0, 0))[0]
    for a, b in spec['segs']:
        for s, e, k in split(a, b, spec.get('exact')):
            dur = round(e - s, 3)
            o = f'{d}/p{len(parts):03d}.mp4'
            if k == 'C':
                y = ycrop(spec, s)
                fc = (f'[0:v]crop=1215:1080:1345:0,scale=1080:960,setsar=1[top];'
                      f'[0:v]crop=1104:981:110:{y},scale=1080:960,setsar=1[bot];[top][bot]vstack=inputs=2,fps=30[v]')
                inputs = ['-ss', f'{s:.3f}', '-t', f'{dur:.3f}', '-i', SRC]
            elif k in ('F', 'FC'):
                # creator talking about the clip: split anyway, showing the chosen clip below
                # (FC = the source itself is split-screen there, so take the creator from the right-hand panel)
                y = ycrop(spec, ff_ptr)
                topc = 'crop=1215:1080:1345:0' if k == 'FC' else 'crop=1350:1200:480:20'
                fc = (f'[0:v]{topc},scale=1080:960,setsar=1[top];'
                      f'[1:v]crop=1104:981:110:{y},scale=1080:960,setsar=1[bot];[top][bot]vstack=inputs=2,fps=30[v]')
                inputs = ['-ss', f'{s:.3f}', '-t', f'{dur:.3f}', '-i', SRC, '-ss', f'{ff_ptr:.3f}', '-t', f'{dur:.3f}', '-i', SRC]
                ff_ptr += dur
            elif spec['filler'] is None:
                # no clip on screen: the creator fills the whole vertical frame
                fc = '[0:v]crop=810:1440:775:0,scale=1080:1920,setsar=1,fps=30[v]'
                inputs = ['-ss', f'{s:.3f}', '-t', f'{dur:.3f}', '-i', SRC]
            else:
                fa, fb = spec['filler']
                if filler_ptr + dur > fb:
                    filler_ptr = fa
                y = ycrop(spec, filler_ptr)
                fc = (f'[0:v]crop=1350:1200:480:20,scale=1080:960,setsar=1[top];'
                      f'[1:v]crop=1104:981:110:{y},scale=1080:960,setsar=1[bot];[top][bot]vstack=inputs=2,fps=30[v]')
                inputs = ['-ss', f'{s:.3f}', '-t', f'{dur:.3f}', '-i', SRC, '-ss', f'{filler_ptr:.3f}', '-t', f'{dur:.3f}', '-i', SRC]
                filler_ptr += dur
            F = 0.012
            subprocess.run(['ffmpeg', '-v', 'error', *inputs, '-filter_complex', fc, '-map', '[v]', '-map', '0:a',
                            '-af', f'afade=t=in:d={F},afade=t=out:st={max(0, dur - F):.3f}:d={F}',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-g', '30',
                            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-y', o], check=True)
            parts.append(o)
            timeline.append(dict(src=[s, e], out=[round(t_out, 3), round(t_out + dur, 3)], layout=k))
            t_out += dur
    open(f'{d}/list.txt', 'w').write('\n'.join(f"file '{os.path.basename(p)}'" for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{d}/list.txt',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-g', '30', '-keyint_min', '30', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-y', f'{d}/base.mp4'], check=True)
    json.dump(timeline, open(f'{d}/timeline.json', 'w'), indent=1)
    print(name, 'parts', len(parts), 'duration', round(t_out, 2))


if __name__ == '__main__':
    for n in (sys.argv[1:] or SHORTS):
        build(n)
