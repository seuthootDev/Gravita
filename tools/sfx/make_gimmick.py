"""Gimmick effect SFX drafts: one-shots + seamless 2s loops (zone ambience)."""
import sys, os, importlib.util
import numpy as np
from scipy.signal import lfilter
OUT = sys.argv[1]
spec = importlib.util.spec_from_file_location("m", os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_sfx.py"))
sys.argv = [sys.argv[0], OUT]; m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
SR = m.SR; rng = np.random.default_rng(31)
t_, noise, bp, lp, hp, place, exp_env, env, sweep, reverb = m.t_, m.noise, m.bp, m.lp, m.hp, m.place, m.exp_env, m.env_adsr, m.sweep_phase, m.reverb

def reson(x, f, r):
    w = 2*np.pi*f/SR
    return lfilter([1-r], [1, -2*r*np.cos(w), r*r], x)

def loopify(x, xf=0.3):
    k = int(SR*xf)
    y = x.copy()
    y[:k] = x[:k]*np.linspace(0, 1, k) + x[-k:]*np.linspace(1, 0, k)
    return y[:-k]

# ---------- one-shots ----------
def reflect_a():  # 팅: 짧고 단단한 금속
    n = int(SR*0.5); ex = noise(n)*exp_env(n, 0.001)
    y = sum(a*reson(ex, f, 0.9993) for f, a in ((1870, 1), (2690, .7), (4210, .5), (5830, .3)))
    return reverb(y*exp_env(n, 0.12), 0.5, 0.15)
def reflect_b():  # 퐁: 부드럽게 튕김
    ph, _ = sweep(380, 760, int(SR*0.18)); t = np.arange(len(ph))/SR
    return reverb(np.sin(ph)*exp_env(len(ph), 0.05)*np.minimum(1, t/0.002), 0.4, 0.12)
def road_in():  # 슈욱 올라탐
    n = int(SR*0.7); x = m.sweep_bp(noise(n), 400, 4000, q=3)*env(n, 0.05, 0.2, 0.6, 0.3)
    ph, _ = sweep(220, 660, n); x += 0.3*np.sin(ph)*env(n, 0.05, 0.2, 0.5, 0.3)
    return reverb(x, 0.8, 0.2)
def road_out():  # 슈- 내려옴
    n = int(SR*0.6); x = m.sweep_bp(noise(n), 3500, 500, q=3)*env(n, 0.01, 0.2, 0.5, 0.3)
    ph, _ = sweep(600, 250, n); x += 0.25*np.sin(ph)*env(n, 0.01, 0.2, 0.5, 0.3)
    return reverb(x, 0.7, 0.2)
def capsule_grab():  # 철컥 연결 + 낮은 확인음
    n = int(SR*0.05); k = bp(noise(n), 900, 5000)*exp_env(n, 0.006)
    x = np.zeros(int(SR*0.5)); x = place(x, 1.2*k, 0); x = place(x, 0.9*k, 0.06)
    t = t_(0.3); x = place(x, 0.4*np.sin(2*np.pi*523*t)*exp_env(len(t), 0.08), 0.1)
    return reverb(x, 0.4, 0.12)
def jet_push():  # 부웅 밀림
    n = int(SR*0.8); ph, _ = sweep(90, 160, n)
    x = (np.sin(ph) + 0.3*np.sign(np.sin(ph)))*env(n, 0.02, 0.15, 0.6, 0.5)
    x = lp(x, 900) + 0.6*m.sweep_bp(noise(n), 300, 2500, q=2)*env(n, 0.02, 0.2, 0.5, 0.5)
    return reverb(x, 0.8, 0.15)
def frb_hit():  # 둥- 파동
    n = int(SR*0.7); t = t_(0.7)
    x = np.sin(2*np.pi*140*t + 6*np.sin(2*np.pi*9*t)*exp_env(n, 0.15))*exp_env(n, 0.2)
    x += 0.3*bp(noise(n), 2000, 6000)*exp_env(n, 0.03)
    return reverb(x, 1.0, 0.3)
def finale_in():  # 가속 상승
    n = int(SR*1.2); ph, _ = sweep(200, 900, n)
    x = (np.sin(ph) + 0.5*np.sin(1.5*ph))*env(n, 0.3, 0.3, 0.8, 0.4)
    x += 0.5*m.sweep_bp(noise(n), 500, 6000, q=2.5)*env(n, 0.3, 0.3, 0.7, 0.4)
    return reverb(x, 1.2, 0.25)
def deploy_place():  # 쿵 + 설치 웅
    ph, _ = sweep(160, 55, int(SR*0.25)); th = np.sin(ph)*exp_env(len(ph), 0.06)
    n = int(SR*0.6); t = t_(0.6); hum = 0.35*np.sin(2*np.pi*110*t)*env(n, 0.05, 0.1, 0.6, 0.3)
    return reverb(place(hum, 1.3*th, 0), 0.6, 0.15)

# ---------- loops (2 s) ----------
def mag_loop():  # 지지직 전기
    d = 2.3; n = int(SR*d); t = t_(d)
    buzz = np.sign(np.sin(2*np.pi*60*t))*0.15 + 0.1*np.sin(2*np.pi*120*t)
    cr = np.zeros(n)
    for tm in rng.uniform(0, d, 90):
        k = int(SR*rng.uniform(0.002, 0.01)); cr = place(cr, hp(noise(k), 2500)*rng.uniform(.2, 1), tm)
    x = lp(buzz, 1500)*(1 + 0.3*np.sin(2*np.pi*3*t)) + 0.5*cr[:n]
    return loopify(x)
def wind_loop():  # 바람
    d = 2.3; n = int(SR*d); t = t_(d)
    x = bp(noise(n), 300, 1400)*(0.7 + 0.3*np.sin(2*np.pi*0.9*t)) + 0.3*bp(noise(n), 1500, 4000)*(0.5 + 0.5*np.sin(2*np.pi*1.7*t + 1))
    return loopify(x)
def frost_loop():  # 차가운 쉬익
    d = 2.3; n = int(SR*d); t = t_(d)
    x = hp(noise(n), 5000)*0.6*(0.8 + 0.2*np.sin(2*np.pi*1.3*t))
    for tm in rng.uniform(0, d, 40):
        k = int(SR*0.008); x = place(x, 0.3*np.sin(2*np.pi*rng.uniform(4000, 9000)*np.arange(k)/SR)*exp_env(k, 0.002), tm)
    return loopify(x[:n])
def heat_loop():  # 타닥타닥 불
    d = 2.3; n = int(SR*d)
    x = 0.4*lp(noise(n), 600)
    for tm in rng.uniform(0, d, 120):
        k = int(SR*rng.uniform(0.003, 0.012)); x = place(x, bp(noise(k), 1000, 6000)*rng.uniform(.3, 1.2), tm)
    return loopify(x[:n])
def cloud_loop():  # 먹먹한 저음
    d = 2.3; n = int(SR*d); t = t_(d)
    x = lp(noise(n), 250)*1.5 + 0.2*np.sin(2*np.pi*55*t)*(1 + 0.2*np.sin(2*np.pi*0.5*t))
    return loopify(x)
def gun_loop():  # 웅웅 강화
    d = 2.0; n = int(SR*d); t = t_(d)
    x = (np.sin(2*np.pi*82*t) + 0.5*np.sin(2*np.pi*164.5*t))*(0.7 + 0.3*np.sin(2*np.pi*4*t))
    return loopify(lp(x, 800), 0.25)

ALL = dict(reflect_a=reflect_a, reflect_b=reflect_b, road_in=road_in, road_out=road_out, capsule_grab=capsule_grab, jet_push=jet_push,
           frb_hit=frb_hit, finale_in=finale_in, deploy_place=deploy_place, mag_loop=mag_loop, wind_loop=wind_loop,
           frost_loop=frost_loop, heat_loop=heat_loop, cloud_loop=cloud_loop, gun_loop=gun_loop)
from scipy.io import wavfile
for n, fn in ALL.items():
    x = fn()
    if n.endswith("_loop"):  # 반복용: 끝 페이드 없이(이음매 그대로)
        x = x / (np.max(np.abs(x)) + 1e-9) * 10 ** (-3 / 20)
        wavfile.write(os.path.join(OUT, n + ".wav"), SR, (x * 32767).astype(np.int16))
    else:
        m.save(n, x, peak_db=-3.0)
print(len(ALL), "ok")
