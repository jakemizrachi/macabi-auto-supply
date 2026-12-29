"""Local, free text-to-speech.
 1. Kokoro (Apache-2.0) builds a synthetic reference voice for each cast member.
 2. Chatterbox Turbo ONNX (MIT) performs each line in that voice.
 3. wav2vec2 CTC forced alignment gives per-letter timing for captions + lip-sync.
"""
import os, json, re, hashlib, sys
import numpy as np, soundfile as sf
import onnxruntime as ort
M = os.environ.get('MIZ_MODELS', 'models')
SR = 24000
def sess(p, threads=4):
    o = ort.SessionOptions(); o.intra_op_num_threads = threads; o.log_severity_level = 3
    return ort.InferenceSession(p, o, providers=['CPUExecutionProvider'])

class Kokoro:
    def __init__(s):
        s.s = sess(f'{M}/kok/model.onnx')
        s.vocab = json.load(open(f'{M}/kok/tokenizer.json'))['model']['vocab']
        import espeakng_loader
        from phonemizer.backend.espeak.wrapper import EspeakWrapper
        EspeakWrapper.set_library(espeakng_loader.get_library_path()); EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
        from phonemizer import phonemize; s.ph = phonemize
    def say(s, text, voice, speed=1.0):
        p = s.ph(text, 'en-us', 'espeak', preserve_punctuation=True, with_stress=True, strip=True)
        for a, b in (('kʲ','k'),('r','ɹ'),('x','k'),('ɬ','l'),('ɐ','ə'),('ɚ','əɹ'),('ɜː','ɜ'),('oʊ','O'),('eɪ','A'),('aɪ','I'),('aʊ','W'),('ɔɪ','Y'),('dʒ','ʤ'),('tʃ','ʧ'),('ː','')): p = p.replace(a, b)
        t = [s.vocab[c] for c in p if c in s.vocab]
        v = np.zeros((1,256), np.float32)
        if isinstance(voice, str): voice = {voice: 1.0}
        for k, w in voice.items(): v += w*np.fromfile(f'{M}/kok/voices/{k}.bin', np.float32).reshape(-1,1,256)[len(t)]
        o = s.s.run(None, {'input_ids': np.array([[0]+t+[0]], np.int64), 'style': v, 'speed': np.array([speed], np.float32)})
        return o[0].reshape(-1)

class Chatterbox:
    def __init__(s, threads=4):
        from transformers import AutoTokenizer
        d = f'{M}/cbx/onnx'
        s.enc = sess(f'{d}/speech_encoder.onnx', threads); s.emb = sess(f'{d}/embed_tokens.onnx', threads)
        # fp32 LM through OpenVINO with an internal KV cache: ~7x faster than onnxruntime here
        import openvino as ov
        from openvino._offline_transformations import apply_make_stateful_transformation as stateful
        core = ov.Core(); m = core.read_model(f'{d}/language_model.onnx'); ins = [i.get_any_name() for i in m.inputs if 'past_key' in i.get_any_name()]
        m.reshape({**{i: [1,16,-1,64] for i in ins}, 'inputs_embeds': [1,-1,1024], 'attention_mask': [1,-1], 'position_ids': [1,-1]})
        stateful(m, {i: i.replace('past_key_values', 'present') for i in ins})
        s.lm = core.compile_model(m, 'CPU', {'PERFORMANCE_HINT': 'LATENCY'}).create_infer_request(); s.dec = sess(f'{d}/conditional_decoder.onnx', threads)
        s.tok = AutoTokenizer.from_pretrained(f'{M}/cbx'); s.cache = {}
    def ref(s, wav):
        if wav not in s.cache:
            a, sr = sf.read(wav); assert sr == SR
            s.cache[wav] = s.enc.run(None, {'audio_values': a[None].astype(np.float32)})
        return s.cache[wav]
    def say(s, text, refwav, seed=0, temp=0.8, top_p=0.95, top_k=1000, rep=1.2, maxn=500):
        rng = np.random.default_rng(seed)
        cond, ptok, spk, feat = s.ref(refwav)
        ids = s.tok(text, return_tensors='np')['input_ids'].astype(np.int64)
        e = np.concatenate((cond, s.emb.run(None, {'input_ids': ids})[0]), 1)
        s.lm.reset_state()
        n = e.shape[1]; att = np.ones((1,n), np.int64); pos = np.arange(n, dtype=np.int64)[None]
        gen = [6561]
        for _ in range(maxn):
            lg = s.lm.infer(dict(inputs_embeds=e, attention_mask=att, position_ids=pos))[0]
            l = lg[0,-1].astype(np.float64)
            u = np.unique(gen); l[u] = np.where(l[u] < 0, l[u]*rep, l[u]/rep)
            l /= temp
            o = np.argsort(-l)[:top_k]; p = np.exp(l[o]-l[o[0]]); p /= p.sum(); c = np.cumsum(p); k = int(np.searchsorted(c, top_p))+1
            p = p[:k]/p[:k].sum(); t = int(rng.choice(o[:k], p=p)); gen.append(t)
            if t == 6562: break
            att = np.ones((1, att.shape[1]+1), np.int64); pos = pos[:, -1:]+1
            e = s.emb.run(None, {'input_ids': np.array([[t]], np.int64)})[0]
        sp = [t for t in gen[1:] if t < 6561]
        st = np.concatenate([ptok, np.array([sp+[4299]*3], np.int64)], 1)
        return s.dec.run(None, dict(speech_tokens=st, speaker_embeddings=spk, speaker_features=feat))[0].reshape(-1)

# ───────────── cast: every voice is a blend of synthetic Kokoro voices (nobody real is cloned) ─────────────
VOICES = {
 'main':   ({'am_puck':.65,'am_michael':.35}, 1.04, "So check this out. I told everybody at the party I could bench three hundred pounds, right? And they believed me! Obviously. I mean, look at me. Who wouldn't believe this face?"),
 'friend': ({'am_fenrir':.6,'am_liam':.4}, 1.12, "Bro! Bro, no way! You did not just say that! Oh my god, that is the funniest thing I have ever heard! Wait, wait, wait, tell me again what happened!"),
 'mom':    ({'af_sarah':.6,'af_kore':.4}, .98, "Sweetheart, I'm not mad, I just want to know what happened to the lasagna. Did you eat the whole thing? Honey, it was for the entire family. Look at me."),
 'girl':   ({'af_heart':.7,'af_bella':.3}, 1.02, "Oh my gosh, hi! I was just thinking about you! That's so funny. Do you want to grab a coffee or something? I know this really cute place around the corner."),
 'granny': ({'af_nicole':.15,'bf_emma':.35,'af_kore':.5}, .88, "Oh, goodness gracious me! In my day, we did not have giant people outside the window. I nearly dropped my coffee! What is this neighborhood coming to?"),
 'astro':  ({'am_onyx':.7,'am_adam':.3}, .95, "Yeah, I've been up here for a while now. You get used to it. The view is nice. The food is terrible. Nobody ever visits."),
 'boss':   ({'am_adam':.5,'am_onyx':.5}, .96, "Sit down. We need to talk about your performance this quarter. I have the numbers right here, and frankly, I am not impressed. Not even a little bit."),
 'waiter': ({'bm_fable':.6,'bm_daniel':.4}, .98, "Good evening, sir. Might I recommend the house special? It is, if I may say so, quite exquisite. Although perhaps a little beyond your budget."),
 'mayor':  ({'am_santa':.45,'am_eric':.55}, 1.0, "My fellow citizens! Thank you, thank you all for coming! Together, we are going to make this city the greatest city in the entire world! Believe in me!"),
 'wizard': ({'bm_george':.8,'am_onyx':.2}, .9, "Foolish mortals. You dare to stand before my ancient fountain? For a thousand years I have guarded its secrets. Choose your next words very carefully."),
 'guyblue': ({'am_echo':.7,'am_liam':.3}, 1.05, "Yeah, no, I totally get it. I do that all the time, actually. It's super easy once you know how. Trust me, I'm basically an expert."),
 'guygreen': ({'am_eric':.6,'am_puck':.4}, 1.1, "Hello! Delivery for you! That'll be twenty three fifty. Oh wow, this place is really nice. Have a great night, and enjoy your food!"),
 'girlb':  ({'af_jessica':.6,'af_sky':.4}, 1.08, "Oh my god, I'm literally on my way right now. Like, I'm already in the car. Okay, okay, see you soon! Save me a seat!"),
 'news':   ({'af_bella':.5,'af_nova':.5}, 1.05, "Good evening. Our top story tonight. City officials say there is absolutely no reason to panic. We now go live to our reporter on the scene."),
 'robot':  ({'af_aoede':1.0}, .95, "Welcome. All systems are operating normally. Please state your name and your purpose. Thank you for your cooperation, human."),
 # The Elevator With Infinite Floors
 'lift':   ({'bf_isabella':.65,'bf_emma':.35}, .94, "Welcome to the elevator. Please stand away from the doors. I have been doing this for a very long time, and I am not impressed by any of you. Mind the gap."),
 'kid':    ({'af_sky':.5,'af_jessica':.5}, 1.05, "Mommy, look! Look what I found! They are so tiny and so cute! Can I keep them? Please, please, please? I promise I will feed them every day!"),
 'oldben': ({'am_fenrir':.35,'bm_george':.45,'am_santa':.2}, .9, "I have been waiting here for a very long time, my friends. You would not believe the things that I have seen. Sit down, and I will tell you everything."),
 'zombie': ({'am_onyx':.6,'am_adam':.4}, .85, "Oh. Hello there. It is very nice to meet you. I am just doing my shopping. The line is quite long today. I do not mind waiting."),
 'crowd':  ({'am_echo':.5,'af_nova':.5}, 1.0, "Sorry. We are all so sorry about that. We did not mean to do it. It will never happen again, we promise."),
}
VOICES.update(jay=VOICES['main'], ben=VOICES['friend'], zoe=VOICES['girl'], ejay=VOICES['main'], eben=VOICES['friend'], ezoe=VOICES['girl'])
