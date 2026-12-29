"""python engine/render.py <ep> [--from s --to s] [--still t1,t2,...] [--out dir] — parallel frame render, sound mix, H.264/AAC mux."""
import sys, os, argparse, subprocess, importlib, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__))+'/../episodes']
import cv2; cv2.setNumThreads(1)
import numpy as np
import stage
FF = os.environ.get('FFMPEG', 'ffmpeg')
def load(n): return importlib.import_module(f'ep{n:02d}').build()
def worker(n, a, b, out):
    ep = load(n); p = subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','1',out], stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(ep.frame(f/30).tobytes())
    p.stdin.close(); assert p.wait() == 0
if __name__ == '__main__':
    q = argparse.ArgumentParser(); q.add_argument('ep', type=int); q.add_argument('--from', dest='a', type=float, default=0); q.add_argument('--to', dest='b', type=float); q.add_argument('--still'); q.add_argument('--out', default='.'); q.add_argument('--work'); q.add_argument('--procs', type=int, default=4); q.add_argument('--name'); q.add_argument('--sheet'); A = q.parse_args()
    if A.work: x = A.work.split(','); worker(A.ep, int(x[0]), int(x[1]), x[2]); sys.exit()
    ep = load(A.ep); os.makedirs(A.out, exist_ok=True); print(f'ep{A.ep}: {ep.end:.2f}s, {len(ep.shots)} shots', flush=True)
    if A.still or A.sheet:
        ts = [float(x) for x in A.still.split(',')] if A.still else list(np.arange(*[float(x) for x in A.sheet.split(',')])); ims = []
        for t in ts: im = cv2.resize(ep.frame(t)[..., :3], (360, 640), interpolation=cv2.INTER_AREA); cv2.putText(im, f'{t:.1f}', (8, 28), 0, .8, (80, 255, 80), 2); ims.append(im)
        k = 5; rows = [np.hstack(ims[i:i+k]+[np.zeros_like(ims[0])]*(k-len(ims[i:i+k]))) for i in range(0, len(ims), k)]; cv2.imwrite(f'{A.out}/sheet{A.ep:02d}.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88]); sys.exit()
    b = A.b or ep.end; fa, fb = round(A.a*30), round(b*30); N = A.procs*3; cuts = [fa+(fb-fa)*i//N for i in range(N+1)]; t0 = time.time(); jobs = []; parts = []
    todo = [(cuts[i], cuts[i+1], f'{A.out}/.part{A.ep:02d}_{i:02d}.mp4') for i in range(N) if cuts[i+1] > cuts[i]]; parts = [x[2] for x in todo]
    while todo or jobs:
        while todo and len(jobs) < A.procs: x = todo.pop(0); jobs.append(subprocess.Popen([sys.executable, __file__, str(A.ep), '--work', f'{x[0]},{x[1]},{x[2]}']))
        for j in jobs[:]:
            if j.poll() is not None: assert j.returncode == 0, 'worker failed'; jobs.remove(j)
        time.sleep(.1)
    print('frames', fb-fa, f'{time.time()-t0:.0f}s', flush=True)
    import audio; wav = f'{A.out}/ep{A.ep:02d}.wav'; audio.mixdown(ep, wav)
    lst = f'{A.out}/.list{A.ep:02d}.txt'; open(lst, 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts)); name = A.name or f'ep{A.ep:02d}'
    subprocess.run([FF,'-v','error','-y','-f','concat','-safe','0','-i',lst,'-ss',str(A.a),'-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-t',f'{(fb-fa)/30:.4f}','-movflags','+faststart',f'{A.out}/{name}.mp4'], check=True)
    [os.remove(p) for p in parts+[lst]]; print('wrote', f'{A.out}/{name}.mp4', flush=True)
