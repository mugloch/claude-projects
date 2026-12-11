// stick_core.h — Echome stick synth: motion -> "orientation plays a scale" -> synthesised instruments.
// Platform-free C++ (no Arduino calls), so it can be tested on a computer and run on the M5Stack StickS3.
// It ports the Echome-style page's scale mode: the same signals (tilt, roll, spin, speed), the same note
// logic, the same instruments and the same speed-driven volume and reverb send.
#pragma once
#include <math.h>
#include <stdint.h>
#include <string.h>

namespace es {

constexpr float SR = 32000.0f;          // audio sample rate
constexpr int   BLOCK = 256;            // samples per audio block (8 ms)
constexpr float PI_F = 3.14159265358979f;
constexpr float DEG = PI_F / 180.0f;

inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }
inline float mtof(float m) { return 440.0f * powf(2.0f, (m - 69.0f) / 12.0f); }

// ======================================================================================
// Settings shared with the control page. IDs must match the page's table.
// ======================================================================================
enum PID {
  P_VOL, P_INST, P_SCALE, P_KEY, P_OCTAVE, P_SENS, P_SPEEDFULL,
  P_SWAP, P_INVTILT, P_INVROLL, P_ONTILT, P_ONROLL, P_ONSPIN,
  P_REVERB, P_SCREEN, P_SPKVOL, P_OUTPUT, P_DACVOL, P_DETAIL, P_COUNT
};
struct ParamDef { float def, lo, hi; };
static const ParamDef PDEF[P_COUNT] = {
  {0.7f, 0, 1},        // P_VOL        master volume
  {0, 0, 9},           // P_INST       0 piano 1 xylophone 2 celesta 3 marimba 4 cello 5 harp 6 guitar 7 accordion 8 percussion 9 multi
  {0, 0, 5},           // P_SCALE      0 major 1 minor 2 minor pentatonic 3 iwato 4 niavent 5 blues
  {0, 0, 11},          // P_KEY        0 = C
  {5, 2, 6},           // P_OCTAVE     base octave (5 = C5; the small speaker has little below ~300 Hz)
  {6, 0, 12},          // P_SENS       sensitivity, as Echome: notes over the tilt range = 2 + s*10/12
  {300, 60, 720},      // P_SPEEDFULL  rotation (°/s) that counts as full speed
  {0, 0, 1}, {0, 0, 1}, {0, 0, 1},   // P_SWAP, P_INVTILT, P_INVROLL
  {1, 0, 1}, {1, 0, 1}, {1, 0, 1},   // P_ONTILT, P_ONROLL, P_ONSPIN
  {1, 0, 1},           // P_REVERB     reverb amount (scales Echome's send)
  {1, 0, 1},           // P_SCREEN     stick screen on/off
  {0.7f, 0, 1},        // P_SPKVOL     built-in speaker level (keep below ~0.75 on battery)
  {0, 0, 2},           // P_OUTPUT     0 built-in speaker, 1 DAC board (Hat2 G5/G6/G7), 2 both
  {0.5f, 0, 1},        // P_DACVOL     DAC board level
  {0, 0, 2},           // P_DETAIL     0 auto (full when the DAC is in use), 1 light, 2 full
};
// commands (sent with the same id/value format)
enum CMD { C_KEY1 = 200, C_KEY2 = 201, C_MUTE = 202, C_SAVE = 203, C_TEST = 204, C_DEFAULTS = 205 };

struct Params {
  float v[P_COUNT];
  Params() { reset(); }
  void reset() { for (int i = 0; i < P_COUNT; i++) v[i] = PDEF[i].def; }
  bool set(int id, float x) {
    if (id < 0 || id >= P_COUNT || x != x) return false;
    v[id] = clampf(x, PDEF[id].lo, PDEF[id].hi); return true;
  }
  int  i(int id) const { return (int)lroundf(v[id]); }
  bool b(int id) const { return v[id] >= 0.5f; }
};

// ======================================================================================
// Orientation: Mahony filter + Echome-style signals (port of the pages' engine)
// ======================================================================================
struct V3 { float x, y, z; };
inline V3 v3(float x, float y, float z) { V3 r = {x, y, z}; return r; }
inline V3 add(V3 a, V3 b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); }
inline V3 sub(V3 a, V3 b) { return v3(a.x - b.x, a.y - b.y, a.z - b.z); }
inline V3 mul(V3 a, float s) { return v3(a.x * s, a.y * s, a.z * s); }
inline float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 cross(V3 a, V3 b) { return v3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
inline float len(V3 a) { return sqrtf(dot(a, a)); }
inline V3 norm(V3 a) { float l = len(a); return l > 0 ? mul(a, 1.0f / l) : a; }

struct Quat { float w, x, y, z; };
inline Quat qmul(Quat a, Quat b) {
  Quat r = {a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z, a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y,
            a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w};
  return r;
}
inline Quat qconj(Quat q) { Quat r = {q.w, -q.x, -q.y, -q.z}; return r; }
inline Quat qnorm(Quat q) { float l = sqrtf(q.w * q.w + q.x * q.x + q.y * q.y + q.z * q.z); if (l <= 0) l = 1; Quat r = {q.w / l, q.x / l, q.y / l, q.z / l}; return r; }
inline V3 qrot(Quat q, V3 v) { Quat p = {0, v.x, v.y, v.z}; Quat r = qmul(qmul(q, p), qconj(q)); return v3(r.x, r.y, r.z); }   // body -> world
inline V3 qinv(Quat q, V3 v) { Quat p = {0, v.x, v.y, v.z}; Quat r = qmul(qmul(qconj(q), p), q); return v3(r.x, r.y, r.z); }   // world -> body
inline Quat qfromTo(V3 u, V3 v) { float d = dot(u, v); if (d < -0.9999f) { Quat r = {0, 1, 0, 0}; return r; } V3 c = cross(u, v); Quat r = {1 + d, c.x, c.y, c.z}; return qnorm(r); }

struct Orient {
  Quat q = {1, 0, 0, 0}; bool hasQ = false;
  V3 restUp = {0, 0, 1}; bool hasRest = false;     // body-frame "up" in the resting pose (set by KEY1)
  V3 u0, f0, s0; bool frameOk = false;
  float yaw0 = 0; bool hasYaw0 = false;
  float tilt = 0, roll = 0, spin = 0, speed = 0, speedRaw = 0, rotDps = 0;
  float pitchDeg = 0, rollDeg = 0, yawDeg = 0;

  void buildFrame(V3 up) {
    // forward = the first body axis (x, then y, then z) that isn't close to "up", so the choice is stable
    V3 axes[3] = {v3(1, 0, 0), v3(0, 1, 0), v3(0, 0, 1)};
    V3 best = axes[0];
    for (int k = 0; k < 3; k++) if (fabsf(dot(axes[k], up)) < 0.7f) { best = axes[k]; break; }
    u0 = up; f0 = norm(sub(best, mul(up, dot(best, up)))); s0 = cross(u0, f0); frameOk = true;
  }
  // KEY1: the current pose becomes the resting pose, and the heading resets to 0
  void setRest() { if (!hasQ) return; restUp = qinv(q, v3(0, 0, 1)); hasRest = true; frameOk = false; hasYaw0 = false; }

  // a = accelerometer (g), w = gyroscope (°/s), dt = seconds since the last sample
  void update(V3 a, V3 wdeg, float dt, const Params& P) {
    float an = len(a);
    if (!hasQ) { if (an < 0.3f) return; q = qfromTo(mul(a, 1.0f / an), v3(0, 0, 1)); hasQ = true; }
    V3 w = mul(wdeg, DEG);
    if (an > 0.6f && an < 1.4f) {
      V3 vUp = qinv(q, v3(0, 0, 1));                       // estimated "up" in the body frame
      V3 e = cross(mul(a, 1.0f / an), vUp);
      w = add(w, mul(e, 2.0f));
    }
    Quat qd = {0.5f * (-q.x * w.x - q.y * w.y - q.z * w.z), 0.5f * (q.w * w.x + q.y * w.z - q.z * w.y),
               0.5f * (q.w * w.y - q.x * w.z + q.z * w.x), 0.5f * (q.w * w.z + q.x * w.y - q.y * w.x)};
    Quat nq = {q.w + qd.w * dt, q.x + qd.x * dt, q.y + qd.y * dt, q.z + qd.z * dt};
    q = qnorm(nq);

    if (!frameOk) buildFrame(hasRest ? restUp : qinv(q, v3(0, 0, 1)));
    V3 F = qrot(q, f0), U = qrot(q, u0), Sd = qrot(q, s0);
    if (!hasYaw0) { yaw0 = atan2f(F.y, F.x); hasYaw0 = true; }
    float pitch = asinf(clampf(F.z, -1, 1));
    float yaw = atan2f(F.y, F.x) - yaw0; yaw = atan2f(sinf(yaw), cosf(yaw));
    float rl = atan2f(Sd.z, U.z);
    pitchDeg = pitch / DEG; rollDeg = rl / DEG; yawDeg = yaw / DEG;
    rotDps = len(wdeg);
    setSignals(pitch / (PI_F / 2), sinf(rl), fabsf(yaw) / PI_F, rotDps, P);
  }
  void setSignals(float t, float r, float s, float dps, const Params& P) {
    if (P.b(P_SWAP)) { float x = t; t = r; r = x; }
    if (P.b(P_INVTILT)) t = -t;
    if (P.b(P_INVROLL)) r = -r;
    tilt = P.b(P_ONTILT) ? clampf(t, -1, 1) : 0;
    roll = P.b(P_ONROLL) ? clampf(r, -1, 1) : 0;
    spin = P.b(P_ONSPIN) ? clampf(s, 0, 1) : 0;
    speedRaw = clampf(dps / P.v[P_SPEEDFULL], 0, 1);
  }
  // called at the 100 Hz control rate, like the page's loop: quick rise, short fall
  void smoothSpeed() { speed += (speedRaw > speed ? 0.5f : 0.08f) * (speedRaw - speed); }
};

// ======================================================================================
// "Orientation plays a scale" (port of the Echome-style page's mode A)
// ======================================================================================
static const int8_t SCALE_NOTES[6][8] = {      // exact pitch sets from the Echome patch
  {0, 2, 4, 5, 7, 9, 11, -1},   // major
  {0, 2, 3, 5, 7, 8, 12, -1},   // minor (as in the patch)
  {0, 2, 3, 7, 8, -1},          // minor pentatonic
  {0, 1, 5, 6, 10, -1},         // iwato
  {0, 2, 3, 6, 7, 8, 11, -1},   // niavent
  {0, 3, 5, 6, 7, 10, -1},      // blues
};
inline int scaleLen(int s) { int n = 0; while (n < 8 && SCALE_NOTES[s][n] >= 0) n++; return n; }
static const int MULTI_INST[10] = {-1, 1, 2, 3, 0, 4, 5, 6, 7, 8};   // speed-picked instrument (Echome's order)

struct NoteEvent { int midi; float vel; int inst; };

struct ScalePlayer {
  int last = -1, pending = -1;
  float sinceLast = 10;          // seconds since the last note played
  float vel = 0.6f, multiSpeed = 0, prevSpeed = 0;
  int multiInst = 0;
  int tiltIdx = 0, addIdx = 0, deg = 0, octShift = 0; bool useRoll = false, vertical = false;
  float volTarget = 0, revSend = 0;

  int computeNote(const Orient& O, const Params& P) {
    float T = O.tilt, R = O.roll, Sp = O.spin;
    int sc = P.i(P_SCALE), ln = scaleLen(sc);
    float sens = P.v[P_SENS];
    float N = 2 + sens * 10.0f / 12.0f, Mx = sens / 2.0f;     // Echome: scale 0 12 2 12 and scale 0 12 0 6
    tiltIdx = (int)floorf((clampf(T, -0.8f, 0.8f) + 0.8f) / 1.6f * N);
    vertical = fabsf(T) > 0.7f;
    useRoll = vertical || !P.b(P_ONTILT);                      // Echome: roll adds when vertical (or tilt off)
    addIdx = useRoll ? (int)floorf((R + 1) / 2 * Mx) : (int)floorf(Sp * Mx);
    if (addIdx < 0) addIdx = 0;
    deg = tiltIdx + addIdx;
    int oct = P.i(P_OCTAVE) + deg / ln;
    if (vertical) octShift = T > 0 ? 1 : -1;
    else octShift = (int)truncf((R + 1) / 2 * 3 - 1);
    oct += octShift;
    return 12 * (oct + 1) + P.i(P_KEY) + SCALE_NOTES[sc][deg % ln];   // MIDI 60 = C4
  }
  // 100 Hz. Returns true and fills ev when a note should play now.
  bool tick(const Orient& O, const Params& P, float dt, NoteEvent& ev) {
    int note = computeNote(O, P);
    if (note != last) { last = note; pending = note; }
    sinceLast += dt;
    float gap = clampf(0.3f * (1 - O.speed), 0, 0.5f);         // Echome: speed 0..1 -> 300..0 ms between notes
    vel += (50 + 77 * O.speed - vel * 127) / 127 * 0.1f;       // velocity 50..127, smoothed (~100 ms)
    multiSpeed += (O.speed - multiSpeed) * 0.01f;              // ~1 s smoothing for "multi"
    int inst = P.i(P_INST);
    if (inst == 9) { int k = (int)lroundf(multiSpeed * 12); if (k >= 1 && k <= 9) multiInst = MULTI_INST[k]; inst = multiInst; }
    volTarget = powf(O.speed, 0.6f);                           // volume follows speed^0.6 (~500 ms)
    revSend = clampf(0.4f - 2 * fabsf(O.speed - prevSpeed) * 10, 0, 0.4f) * P.v[P_REVERB];   // steadier = more reverb
    prevSpeed = O.speed;
    if (pending >= 0 && sinceLast >= gap) {
      ev.midi = pending; ev.vel = clampf(vel, 0.3f, 1); ev.inst = inst;
      pending = -1; sinceLast = 0; return true;
    }
    return false;
  }
};

// ======================================================================================
// Synth: polyphonic voices that copy the page's instruments, a speed-driven bus, reverb
// ======================================================================================
struct Rng { uint32_t s = 0x9E3779B9u; inline float next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return (float)(int32_t)s * (1.0f / 2147483648.0f); } };

struct SinTab {
  float t[1025];
  float big[8192];                                   // for integer-phase partials (no interpolation needed)
  SinTab() { for (int k = 0; k <= 1024; k++) t[k] = sinf(2 * PI_F * k / 1024); for (int k = 0; k < 8192; k++) big[k] = sinf(2 * PI_F * k / 8192); }
  inline float atI(uint32_t ph) const { return big[ph >> 19]; }
  inline float at(float ph) const { float x = ph * 1024.0f; int k = (int)x; float f = x - k; return t[k] + (t[k + 1] - t[k]) * f; }
};

// TPT state-variable filter
struct SVF {
  float ic1 = 0, ic2 = 0, a1 = 0, a2 = 0, a3 = 0, k = 1;
  void set(float fc, float Q) {
    fc = clampf(fc, 20, SR * 0.45f); float g = tanf(PI_F * fc / SR); k = 1.0f / Q;
    a1 = 1.0f / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2;
  }
  inline void run(float v0, float& lp, float& bp) {
    float v3_ = v0 - ic2, v1 = a1 * ic1 + a2 * v3_, v2 = ic2 + a2 * ic1 + a3 * v3_;
    ic1 = 2 * v1 - ic1; ic2 = 2 * v2 - ic2; lp = v2; bp = v1;
  }
  void reset() { ic1 = ic2 = 0; }
};

inline float polyblep(float t, float dt) {
  if (t < dt) { t /= dt; return t + t - t * t - 1; }
  if (t > 1 - dt) { t = (t - 1) / dt; return t * t + t + t + 1; }
  return 0;
}
inline float sawBL(float ph, float inc) { return 2 * ph - 1 - polyblep(ph, inc); }

enum VType { V_OFF, V_PARTIALS, V_PIANO, V_SUSTAIN, V_PLUCK, V_DRUM };
constexpr int MAXP = 12;

struct Osc { uint32_t phi, inci; float ph, inc, peak, env, rise, k1, k2, k1s, k2s, t2; int stage; };  // stage 0 rise, 1 decay to tgt1, 2 decay to 0; k*s = per 16 samples

struct Voice {
  VType type = V_OFF;
  float age = 0, end = 0, out = 0;              // seconds; out = output gain
  int nOsc = 0; Osc osc[MAXP];
  float tgt1Frac = 0;                           // piano: first decay target as a fraction of each partial's peak
  // filter (piano, sustain, pluck)
  bool useLP = false; SVF lp; float lpQ = 0.7f, cut0 = 1000, cut1 = 1000, cutT = 1, cutTau = 0; int cutMode = 0; // 0 fixed, 1 exp ramp, 2 exp target
  // sustain / pluck / drum oscillators
  float f = 220, ph1 = 0, ph2 = 0, det = 1.004f, vibCents = 0, vibPh = 0; int wave = 0; // 0 saw, 1 square
  float amp = 0, peak = 0, attack = 0.01f, hold = 1, rel = 0.15f, decTau = 0.3f;
  float f0 = 220, f1 = 220;                     // drum pitch drop
  // noise click
  float nAmp = 0, nK = 0, nOut = 1; SVF nbp; bool nOn = false;
  uint32_t serial = 0;
};

struct Reverb {   // small Schroeder reverb (4 damped combs + 2 allpasses)
  static constexpr int NC = 4, NA = 2;
  float cbuf[NC][1100]; int clen[NC] = {810, 862, 927, 984}, cpos[NC] = {0, 0, 0, 0}; float cstore[NC] = {0, 0, 0, 0};
  float abuf[NA][420]; int alen[NA] = {403, 320}, apos[NA] = {0, 0};
  float fb = 0.83f, damp = 0.25f;
  Reverb() { memset(cbuf, 0, sizeof(cbuf)); memset(abuf, 0, sizeof(abuf)); }
  inline float run(float x) {
    float y = 0; x *= 0.25f;
    for (int c = 0; c < NC; c++) {
      float o = cbuf[c][cpos[c]];
      cstore[c] = o * (1 - damp) + cstore[c] * damp;
      cbuf[c][cpos[c]] = x + cstore[c] * fb;
      if (++cpos[c] >= clen[c]) cpos[c] = 0;
      y += o;
    }
    for (int a = 0; a < NA; a++) {
      float b = abuf[a][apos[a]], o = -y + b;
      abuf[a][apos[a]] = y + b * 0.5f; if (++apos[a] >= alen[a]) apos[a] = 0;
      y = o;
    }
    return y;
  }
};

struct Synth {
  static constexpr int NV = 8;
  Voice v[NV];
  SinTab sin;
  Rng rng;
  Reverb rev;
  uint32_t serialNext = 1;
  float busVol = 0, busVolTgt = 0, send = 0, sendTgt = 0, master = 0.7f, masterTgt = 0.7f;
  bool muted = false;
  bool full = false;                            // full detail: the original piano partials, no 7 kHz cap
  float lastLoad = 0;

  Voice& alloc() {
    int best = 0; float bestScore = -1;
    for (int k = 0; k < NV; k++) {
      if (v[k].type == V_OFF) { best = k; break; }
      float score = v[k].age / (v[k].end > 0 ? v[k].end : 1);   // steal the voice nearest its end
      if (score > bestScore) { bestScore = score; best = k; }
    }
    Voice& x = v[best]; x = Voice(); x.serial = serialNext++; return x;
  }
  static float tauK(float tau) { return expf(-1.0f / (fmaxf(tau, 1e-4f) * SR)); }
  void addOsc(Voice& x, float freq, float peak, float attack, float tau1, float tgt1Frac, float t2, float tau2) {
    if (x.nOsc >= MAXP || freq > (full ? SR * 0.45f : 7000.0f)) return;   // light detail: the small speaker gains little above ~7 kHz
    Osc& o = x.osc[x.nOsc++];
    o.ph = 0; o.inc = freq / SR; o.phi = 0; o.inci = (uint32_t)((double)freq / SR * 4294967296.0); o.peak = peak; o.env = 0; o.rise = peak / fmaxf(1.0f, attack * SR);
    o.k1 = tauK(tau1); o.k2 = tauK(tau2); o.k1s = powf(o.k1, 16); o.k2s = powf(o.k2, 16); o.t2 = t2; o.stage = 0;
    x.tgt1Frac = tgt1Frac;
  }
  void click(Voice& x, float freq, float amp, float dur, float outScale) {
    x.nOn = true; x.nAmp = amp; x.nK = expf(logf(0.0005f / fmaxf(amp, 1e-4f)) / (dur * SR)); x.nOut = outScale;
    x.nbp.set(freq, 1.2f);
  }

  // port of the page's playInstrument()
  void noteOn(int inst, int midi, float vel) {
    float f = mtof((float)midi);
    Voice& x = alloc();
    switch (inst) {
      case 0: {  // piano
        x.type = V_PIANO; x.out = vel * 0.2f;
        float dur = 4 * powf(261.6f / f, 0.35f);
        int nMax = full ? 9 : 8, nPair = full ? 3 : 1;      // full: 9 partials, the first 3 as detuned pairs (as the page)
        for (int n = 1; n <= nMax; n++) {
          float fn = n * f * sqrtf(1 + 0.00035f * n * n); if (fn > SR * 0.45f) break;
          float a = n == 1 ? 1 : powf((float)n, -1.15f) * (fabsf(sinf(PI_F * n / 7)) + 0.12f), tau = dur / (1 + 0.45f * (n - 1));
          if (n <= nPair) { addOsc(x, fn * (1 - 0.00045f), a * 0.5f, 0.004f, tau * 0.07f, 0.15f, 0.004f + tau * 0.2f, tau * 0.45f);
                        addOsc(x, fn * (1 + 0.00045f), a * 0.5f, 0.004f, tau * 0.07f, 0.15f, 0.004f + tau * 0.2f, tau * 0.45f); }
          else addOsc(x, fn, a, 0.004f, tau * 0.07f, 0.15f, 0.004f + tau * 0.2f, tau * 0.45f);
        }
        x.useLP = true; x.lpQ = 0.4f; x.cutMode = 1; x.cut0 = fminf(SR * 0.45f, f * (8 + 10 * vel)); x.cut1 = fmaxf(f * 3, 500); x.cutT = 1.6f;
        click(x, clampf(f * 4, 900, 5000), 0.12f * vel, 0.05f, 1);
        x.end = dur * 1.6f; break;
      }
      case 1: { static const float L[3][3] = {{1, 1, 0.35f}, {3.0f, .45f, .1f}, {6.3f, .2f, .05f}};
                partials(x, f, vel, 3, L, 7, 0.24f, 0.003f); break; }                                                      // xylophone
      case 2: { static const float L[4][3] = {{1, 1, 1.8f}, {2, .35f, 1}, {3, .15f, .6f}, {4.1f, .08f, .35f}};
                partials(x, f, vel, 4, L, 0, 0.18f, 0.002f); break; }                                                      // celesta
      case 3: { float d = 1.1f * powf(261.6f / f, 0.3f);
                const float L[3][3] = {{1, 1, d}, {3.93f, .35f, .3f}, {9.2f, .12f, .09f}};
                partials(x, f, vel, 3, L, 6, 0.28f, 0.003f); break; }                                                      // marimba
      case 4: sustained(x, f, vel, 0, 0.09f, 0.9f, f * 5, 14); break;     // cello
      case 5: pluck(x, f, vel, 4, 2.4f); break;                          // harp
      case 6: pluck(x, f, vel, 9, 1.6f); break;                          // guitar
      case 7: sustained(x, f, vel, 1, 0.04f, 0.7f, f * 4, 6); break;      // accordion
      default: {                                                         // percussion
        x.type = V_DRUM; x.out = 1; x.f0 = f * 2; x.f1 = f; x.peak = vel * 0.5f; x.attack = 0.002f; x.decTau = 0.35f / 3; x.end = 0.6f;
        click(x, clampf(f * 8, 1500, 8000), 0.25f * vel, 0.06f, 1);
      }
    }
    if (x.useLP) { x.lp.set(x.cut0, x.lpQ); }
  }
  void partials(Voice& x, float f, float vel, int n, const float (*L)[3], float clickMul, float level, float attack) {
    x.type = V_PARTIALS; x.out = vel * level; float longest = 0;
    for (int k = 0; k < n; k++) { addOsc(x, f * L[k][0], L[k][1], attack, L[k][2] / 3, 0, 1e9f, 1); longest = fmaxf(longest, L[k][2]); }
    if (clickMul > 0) click(x, clampf(f * clickMul, 800, 6000), 0.15f * vel, 0.04f, 1);
    x.end = longest * 1.6f + 0.1f;
  }
  void sustained(Voice& x, float f, float vel, int wave, float attack, float hold, float cutoff, float vib) {
    x.type = V_SUSTAIN; x.out = 1; x.f = f; x.wave = wave; x.det = 1.004f; x.vibCents = vib;
    x.peak = vel * 0.12f; x.attack = attack; x.hold = hold; x.rel = 0.15f;
    x.useLP = true; x.lpQ = 0.7f; x.cutMode = 0; x.cut0 = cutoff; x.end = hold + 1.0f;
  }
  void pluck(Voice& x, float f, float vel, float bright, float len) {
    x.type = V_PLUCK; x.out = 1; x.f = f; x.det = 1.003f;
    x.peak = vel * 0.22f; x.attack = 0.002f; x.decTau = len / 3;
    x.useLP = true; x.lpQ = 2; x.cutMode = 2; x.cut0 = fminf(12000, f * (bright + 12 * vel)); x.cut1 = f * 1.2f; x.cutTau = 0.12f;
    x.end = len * 1.5f;
  }

  // render one block (mono). Continuous controls glide towards their targets.
  void render(float* outBuf, int n) {
    float buf[BLOCK]; memset(buf, 0, sizeof(buf));
    for (int k = 0; k < NV; k++) if (v[k].type != V_OFF) renderVoice(v[k], buf, n);
    const float kVol = 1 - expf(-1.0f / (0.17f * SR)), kSend = 1 - expf(-1.0f / (0.05f * SR)), kM = 1 - expf(-1.0f / (0.02f * SR));
    float mt = muted ? 0 : masterTgt;
    for (int s = 0; s < n; s++) {
      busVol += (busVolTgt - busVol) * kVol; send += (sendTgt - send) * kSend; master += (mt - master) * kM;
      float dry = buf[s] * busVol;
      float wet = rev.run(dry * send);
      float y = (dry + wet) * master * 1.6f;
      y = y / (1 + fabsf(y));                     // soft limit, never above full scale
      outBuf[s] = y;
    }
  }
  void renderVoice(Voice& x, float* buf, int n) {
    const float dt = 1.0f / SR;
    // filter cutoff for this block
    if (x.useLP) {
      float c = x.cut0;
      if (x.cutMode == 1) c = x.age < x.cutT ? x.cut0 * powf(x.cut1 / x.cut0, x.age / x.cutT) : x.cut1;
      else if (x.cutMode == 2) c = x.cut1 + (x.cut0 - x.cut1) * expf(-x.age / x.cutTau);
      x.lp.set(c, x.lpQ);
    }
    float tmp[BLOCK];
    switch (x.type) {
      case V_PARTIALS: case V_PIANO: {
        // envelopes are worked out every 16 samples and ramped linearly in between (much cheaper than per sample)
        for (int s = 0; s < n; s++) tmp[s] = 0;
        int live = 0;
        for (int i = 0; i < x.nOsc; i++) {
          Osc& o = x.osc[i];
          if (o.stage > 0 && o.env < 3e-4f) continue;                       // finished partial (below about -70 dB)
          live++;
          float t = x.age;
          for (int s0 = 0; s0 < n; s0 += 16) {
            float e0 = o.env, e1;
            if (o.stage == 0) { e1 = e0 + o.rise * 16; if (e1 >= o.peak) { e1 = o.peak; o.stage = 1; } }
            else if (o.stage == 1) { float tg = o.peak * x.tgt1Frac; e1 = tg + (e0 - tg) * o.k1s; if (t >= o.t2) o.stage = 2; }
            else e1 = e0 * o.k2s;
            o.env = e1;
            float e = e0, de = (e1 - e0) * (1.0f / 16); uint32_t ph = o.phi; const uint32_t inc = o.inci;
            int s1 = s0 + 16 < n ? s0 + 16 : n;
            for (int s = s0; s < s1; s++) { tmp[s] += e * sin.atI(ph); e += de; ph += inc; }   // phase wraps by itself
            o.phi = ph; t += 16 * dt;
          }
        }
        if (live == 0 && !x.nOn) { x.type = V_OFF; return; }
        if (x.useLP) for (int s = 0; s < n; s++) { float l, b; x.lp.run(tmp[s], l, b); tmp[s] = l; }
        break;
      }
      case V_SUSTAIN: {
        float t = x.age; const float kRel = expf(-1.0f / (x.rel * SR));
        float vibInc = 5.3f / SR;
        for (int s = 0; s < n; s++) {
          float vib = 1.0f + 0.000577623f * x.vibCents * sin.at(x.vibPh);   // 2^(cents/1200) for a few cents, without powf x.vibPh += vibInc; if (x.vibPh >= 1) x.vibPh -= 1;
          float i1 = x.f * vib / SR, i2 = x.f * x.det * vib / SR;
          float a, b;
          if (x.wave == 0) { a = sawBL(x.ph1, i1); b = sawBL(x.ph2, i2); }
          else { float p1 = x.ph1 + 0.5f; if (p1 >= 1) p1 -= 1; float p2 = x.ph2 + 0.5f; if (p2 >= 1) p2 -= 1;
                 a = sawBL(x.ph1, i1) - sawBL(p1, i1); b = sawBL(x.ph2, i2) - sawBL(p2, i2); }
          x.ph1 += i1; if (x.ph1 >= 1) x.ph1 -= 1; x.ph2 += i2; if (x.ph2 >= 1) x.ph2 -= 1;
          if (t < x.attack) x.amp = x.peak * t / x.attack; else if (t < x.hold) x.amp = x.peak; else x.amp *= kRel;
          float l, bp; x.lp.run(a + b, l, bp); tmp[s] = l * x.amp; t += dt;
        }
        break;
      }
      case V_PLUCK: {
        float t = x.age; const float kD = expf(-1.0f / (x.decTau * SR));
        float i1 = x.f / SR, i2 = x.f * x.det / SR;
        for (int s = 0; s < n; s++) {
          float a = sawBL(x.ph1, i1);
          float tri = x.ph2 < 0.5f ? 4 * x.ph2 - 1 : 3 - 4 * x.ph2;
          x.ph1 += i1; if (x.ph1 >= 1) x.ph1 -= 1; x.ph2 += i2; if (x.ph2 >= 1) x.ph2 -= 1;
          if (t < x.attack) x.amp = x.peak * t / x.attack; else x.amp = (t - x.attack < dt * 1.5f ? x.peak : x.amp * kD);
          float l, bp; x.lp.run(a + tri, l, bp); tmp[s] = l * x.amp; t += dt;
        }
        break;
      }
      case V_DRUM: {
        float t = x.age; const float kD = expf(-1.0f / (x.decTau * SR));
        const float kF = powf(x.f1 / x.f0, 1.0f / (0.06f * SR));        // pitch drop per sample
        if (x.age == 0) x.f = x.f0;
        for (int s = 0; s < n; s++) {
          float fr = x.f; if (t < 0.06f) x.f *= kF; else x.f = x.f1;
          if (t < x.attack) x.amp = x.peak * t / x.attack; else x.amp = (t - x.attack < dt * 1.5f ? x.peak : x.amp * kD);
          tmp[s] = x.amp * sin.at(x.ph1); x.ph1 += fr / SR; if (x.ph1 >= 1) x.ph1 -= 1; t += dt;
        }
        break;
      }
      default: return;
    }
    for (int s = 0; s < n; s++) {
      float y = tmp[s] * x.out;
      if (x.nOn) { float l, bp; x.nbp.run(rng.next() * x.nAmp, l, bp); y += bp * x.nOut * x.out; x.nAmp *= x.nK; if (x.nAmp < 1e-5f) x.nOn = false; }
      buf[s] += y;
    }
    x.age += n * dt;
    if (x.age >= x.end) x.type = V_OFF;
  }
};

// ======================================================================================
// Event queue: the control loop posts notes, the audio task plays them (single producer, single consumer)
// ======================================================================================
struct NoteQueue {
  static constexpr int N = 16;
  NoteEvent e[N]; volatile int w = 0, r = 0;
  bool push(const NoteEvent& x) { int nw = (w + 1) % N; if (nw == r) return false; e[w] = x; w = nw; return true; }
  bool pop(NoteEvent& x) { if (r == w) return false; x = e[r]; r = (r + 1) % N; return true; }
};

}  // namespace es
