"""768x1344 plate -> 1536x2688 line-art upscale (Real-ESRGAN animevideo v3) + Depth-Anything-V2 depth map."""
import sys, os, cv2, numpy as np, onnxruntime as ort
M = os.environ['MIZ_MODELS']; src, dst = sys.argv[1:3]; up = dp = None
def tile(s, im, t=224, o=16):
    h, w = im.shape[:2]; out = None; n = s.get_inputs()[0].name; pad = cv2.copyMakeBorder(im, o, o+t, o, o+t, cv2.BORDER_REFLECT_101)
    for y in range(0, h, t):
        for x in range(0, w, t):
            a = pad[y:y+t+2*o, x:x+t+2*o].astype(np.float32)/255; r = s.run(None, {n: a[..., ::-1].transpose(2,0,1)[None].copy()})[0][0].transpose(1,2,0)[..., ::-1]; k = r.shape[0]//(t+2*o)
            if out is None: out = np.zeros((h*k, w*k, 3), np.float32)
            q = r[o*k:(o+t)*k, o*k:(o+t)*k]; e = out[y*k:(y+t)*k, x*k:(x+t)*k]; e[:] = q[:e.shape[0], :e.shape[1]]
    return (out.clip(0, 1)*255).astype(np.uint8)
for f in sorted(os.listdir(src)):
    n = f[:-4]
    if not f.endswith('.png') or os.path.exists(f'{dst}/{n}_depth.png'): continue
    o = ort.SessionOptions(); o.intra_op_num_threads = 2; o.enable_cpu_mem_arena = False
    up = up or ort.InferenceSession(f'{M}/up/animevideov3.onnx', o); dp = dp or ort.InferenceSession(f'{M}/depth/model.onnx', o)
    im = cv2.imread(f'{src}/{f}'); b = tile(up, im); b = cv2.resize(b, (1536, 2688), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{dst}/{n}.jpg', b, [cv2.IMWRITE_JPEG_QUALITY, 93])
    a = cv2.resize(im, (392, 686))[..., ::-1].astype(np.float32)/255; a = (a-[.485,.456,.406])/[.229,.224,.225]
    d = dp.run(None, {dp.get_inputs()[0].name: a.transpose(2,0,1)[None].astype(np.float32)})[0][0]; d = (d-d.min())/(d.max()-d.min()); d = cv2.GaussianBlur(cv2.dilate(d, np.ones((5,5))), (0,0), 5); cv2.imwrite(f'{dst}/{n}_depth.png', cv2.resize((d*255).astype(np.uint8), (384, 672))); print(n, b.shape, flush=True)
