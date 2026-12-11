#include "../echome-stick-synth/stick_core.h"
#include <cstdio>
#include <chrono>
using namespace es;
int main(int argc, char**) { bool full = argc > 1;
  const char* N[] = {"piano","xylophone","celesta","marimba","cello","harp","guitar","accordion","percussion"};
  for (int inst = 0; inst < 9; inst++) {
    static Synth s; s = Synth(); s.full = full; s.busVol = s.busVolTgt = 0.8f;
    float blk[BLOCK]; double t = 0; int nb = 0;
    for (int b = 0; b < 1250; b++) {           // 10 s, a note every 4 blocks (fast playing, voices pile up)
      if (b % 4 == 0) s.noteOn(inst, 72 + (b / 4) % 12, 0.9f);
      auto t0 = std::chrono::high_resolution_clock::now(); s.render(blk, BLOCK);
      t += std::chrono::duration<double>(std::chrono::high_resolution_clock::now() - t0).count(); nb++;
    }
    printf("%-11s %.1f us/block\n", N[inst], t / nb * 1e6);
  }
}
