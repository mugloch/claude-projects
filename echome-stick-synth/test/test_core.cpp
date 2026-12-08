// Test harness: renders the stick synth on a computer and checks it.
#include "../echome-stick-synth/stick_core.h"
#include <cstdio>
#include <vector>
#include <chrono>
using namespace es;

static void writeWav(const char* path, const std::vector<float>& x) {
  FILE* f = fopen(path, "wb"); int n = x.size(), sr = (int)SR, br = sr * 2, ds = n * 2, rs = 36 + ds;
  fwrite("RIFF", 1, 4, f); fwrite(&rs, 4, 1, f); fwrite("WAVEfmt ", 1, 8, f);
  int fl = 16; short fmt = 1, ch = 1, ba = 2, bps = 16; fwrite(&fl, 4, 1, f); fwrite(&fmt, 2, 1, f); fwrite(&ch, 2, 1, f);
  fwrite(&sr, 4, 1, f); fwrite(&br, 4, 1, f); fwrite(&ba, 2, 1, f); fwrite(&bps, 2, 1, f); fwrite("data", 1, 4, f); fwrite(&ds, 4, 1, f);
  for (float v : x) { short s = (short)lroundf(clampf(v, -1, 1) * 32767); fwrite(&s, 2, 1, f); }
  fclose(f);
}
static const char* INST[] = {"piano","xylophone","celesta","marimba","cello","harp","guitar","accordion","percussion"};

int main() {
  // 1) each instrument: a short phrase at a fixed bus level, check level and NaNs
  static Synth syn; std::vector<float> all;
  int phrase[] = {72, 76, 79, 84};
  double busy = 0; long blocks = 0;
  for (int inst = 0; inst < 9; inst++) {
    std::vector<float> out; syn.busVol = syn.busVolTgt = 0.8f; syn.send = syn.sendTgt = 0.25f;
    int t = 0; float peak = 0, ss = 0; bool nan = false;
    for (int b = 0; b < (int)(2.4f * SR / BLOCK); b++) {
      if (b % 25 == 0 && b / 25 < 4) syn.noteOn(inst, phrase[b / 25], 0.8f);
      float blk[BLOCK];
      auto t0 = std::chrono::high_resolution_clock::now();
      syn.render(blk, BLOCK);
      busy += std::chrono::duration<double>(std::chrono::high_resolution_clock::now() - t0).count(); blocks++;
      for (int s = 0; s < BLOCK; s++) { if (blk[s] != blk[s]) nan = true; peak = fmaxf(peak, fabsf(blk[s])); ss += blk[s] * blk[s]; out.push_back(blk[s]); }
    }
    printf("%-11s peak %.2f  rms %.3f  %s\n", INST[inst], peak, sqrtf(ss / out.size()), nan ? "NaN!" : "ok");
    all.insert(all.end(), out.begin(), out.end());
  }
  writeWav("instruments.wav", all);
  printf("render cost on this computer: %.1f us per 8 ms block (%.2f%% of real time)\n", busy / blocks * 1e6, busy / blocks / (BLOCK / SR) * 100);

  // 2) the scale mode driven by signals: sweep tilt while moving, then stop
  Params P; Orient O; ScalePlayer A; static Synth s2; std::vector<float> out; std::vector<int> notes;
  P.set(P_INST, 4);  // cello
  float ctrlAcc = 0; int played = 0;
  for (int b = 0; b < (int)(8 * SR / BLOCK); b++) {
    float tsec = b * BLOCK / SR;
    // control at 100 Hz (as the stick does) - about 3 control ticks per block (8 ms)
    ctrlAcc += BLOCK / SR;
    while (ctrlAcc >= 0.01f) {
      ctrlAcc -= 0.01f;
      float tilt = tsec < 5 ? -0.8f + 1.6f * fmodf(tsec / 2.5f, 1.0f) : 0.2f;        // sweep up twice, then hold
      float dps = tsec < 5 ? 150.0f : (tsec < 5.2f ? 150.0f * (1 - (tsec - 5) / 0.2f) : 0);   // moving, then stop
      O.setSignals(tilt, 0.0f, 0.0f, dps, P); O.smoothSpeed();
      NoteEvent ev; if (A.tick(O, P, 0.01f, ev)) { s2.noteOn(ev.inst, ev.midi, ev.vel); notes.push_back(ev.midi); played++; }
      s2.busVolTgt = A.volTarget; s2.sendTgt = A.revSend;
    }
    float blk[BLOCK]; s2.render(blk, BLOCK); out.insert(out.end(), blk, blk + BLOCK);
  }
  writeWav("scale_mode_cello.wav", out);
  printf("scale mode: %d notes:", played); for (int m : notes) printf(" %d", m); printf("\n");
  float lastSec = 0; for (size_t k = out.size() - (size_t)SR; k < out.size(); k++) lastSec = fmaxf(lastSec, fabsf(out[k]));
  printf("peak in the last second (still): %.4f\n", lastSec);

  // 3) orientation: hold the stick flat, then tip the forward end up 45 degrees, then roll 30 degrees
  Orient o2; Params p2;
  for (int k = 0; k < 200; k++) o2.update(v3(0, 0, 1), v3(0, 0, 0), 0.01f, p2);   // flat, at rest
  o2.setRest();
  for (int k = 0; k < 50; k++) o2.update(v3(0, 0, 1), v3(0, 0, 0), 0.01f, p2);
  printf("flat: tilt %.2f roll %.2f spin %.2f (forward axis %.0f,%.0f,%.0f)\n", o2.tilt, o2.roll, o2.spin, o2.f0.x, o2.f0.y, o2.f0.z);
  // rotate about the body y axis by -45 deg over 0.5 s (raises +x), keeping gravity consistent
  for (int k = 0; k < 50; k++) { float ang = -45.0f * (k + 1) / 50 * DEG; o2.update(v3(-sinf(-ang) * 1.0f, 0, cosf(ang)), v3(0, -90, 0), 0.01f, p2); }
  for (int k = 0; k < 300; k++) { float ang = -45.0f * DEG; o2.update(v3(sinf(ang) , 0, cosf(ang)), v3(0, 0, 0), 0.01f, p2); }
  printf("tipped 45 deg: tilt %.2f (expect +-0.50) roll %.2f pitch %.1f deg\n", o2.tilt, o2.roll, o2.pitchDeg);
  return 0;
}
