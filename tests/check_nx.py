"""Run with Python 3, installed ESPHome and g++ with C++20. No connected device required."""
from pathlib import Path
import esphome, subprocess, tempfile
base = Path(__file__).resolve().parents[1] / 'esphome/components/panaac_v2'
src = (base/'panaac_v2.cpp').read_text()
def section(first,last):
    i=src.index(first)
    return src[i:src.index(last,i)]
code = """
#include "definitions.h"
#include <array>
#include <span>
#include <cassert>
#include <cstdio>
#include <functional>
namespace esphome::panaac_v2 {
""" + section('inline climate::ClimateFanMode fan_level_to_standard','}  // namespace') + """
struct Harness {
  ClimateState ac_state{};
  bool nx_=true,supports_powerful_=false,supports_eco_=false,supports_quiet_=false,swing_horizontal_=false;
  int sends=0, reports=0;
  int *nanoex_switch_=&sends;
  bool supports_cool_=true, supports_heat_=false, supports_fan_only_=true, fan_5level_=true;
  bool nx_nanoex_(){return nx_ && nanoex_switch_;}
  void sync_to_climate_(){}
  void update_selects_(){}
  std::function<void()> timer;
  void cancel_timeout(const char*){ timer=nullptr; }
  void set_timeout(const char*, unsigned, std::function<void()> cb){ timer=cb; }
  void transmit_data_(){cancel_timeout("nx_start"); ++sends;}
  void run_timer(){auto cb=timer; timer=nullptr; if(cb) cb();}
  void publish_state_by_mode_(){++reports;}
""" + section('void PanaACV2Climate::set_nanoex(', 'void PanaACV2Climate::publish_state_by_mode_').replace('PanaACV2Climate::','') + section('bool PanaACV2Climate::decode_state_(', '}  // namespace esphome::panaac_v2').replace('PanaACV2Climate::','') + """
  auto encode(){
""" + section('  static const std::array<uint8_t, 8> FIRST_FRAME', '#if (ESPHOME_LOG_LEVEL') + """
    return second_frame;
  }
};
}
using namespace esphome::panaac_v2;
int main(){
  Harness h;
  for (auto f : std::array{
"""
# Second-frame bytes after reversing each AEHA octet, with the common bytes factored out.
for mode,temp,fan,check in [(0x39,50,175,27),(0x39,52,175,29),(0x29,50,175,11),(0x69,54,175,79),
                             (0x39,50,63,171),(0x39,50,127,235),(0x39,50,161,13),(0x39,50,165,17),
                             (0x39,51,175,28),(0x38,50,175,26)]:
    code+=f'    std::array<uint8_t,19>{{2,32,224,4,0,{mode},{temp},128,{fan},0,0,14,224,0,0,137,0,4,{check}}},\n'
code+="""
  }){
    assert(h.decode_state_(f,h.ac_state) && h.ac_state.nanoex);
    if(f[5]==0x69) h.ac_state.temp=25;
    assert(h.encode()==f);
    f[17]=0;
    assert(!h.decode_state_(f,h.ac_state));
    f[18]-=4;
    assert(h.decode_state_(f,h.ac_state) && !h.ac_state.nanoex && h.encode()==f);
  }
  h.set_nanoex(true);
  assert(h.sends==0 && h.reports==1 && h.encode()[17]==4);
  h.ac_state.mode=esphome::climate::CLIMATE_MODE_COOL;
  h.set_nanoex(false);
  assert(h.sends==1 && h.reports==2);
  for(int i=32;i<=60;++i){h.ac_state.temp=i/2.0f; assert(h.encode()[6]==i);}
  using namespace esphome::climate;
  for(auto mode : {CLIMATE_MODE_COOL,CLIMATE_MODE_DRY,CLIMATE_MODE_FAN_ONLY}){
    assert(nx_start(CLIMATE_MODE_OFF,mode));
    assert(!nx_start(mode,mode));
    assert(!nx_start(mode,CLIMATE_MODE_COOL));
    assert(!nx_start(mode,CLIMATE_MODE_OFF));
  }
  Harness remote;
  auto start=h.encode();
  auto stop=start; stop[5]--;stop[18]--;
  assert(remote.decode_and_apply_(start) && remote.timer);
  remote.run_timer();
  assert(remote.sends==1 && remote.ac_state.nanoex);
  assert(remote.decode_and_apply_(start) && !remote.timer && !remote.ac_state.nanoex);
  assert(remote.decode_and_apply_(stop) && remote.decode_and_apply_(start));
  assert(remote.timer && remote.decode_and_apply_(stop));
  remote.run_timer();
  assert(remote.sends==1 && remote.ac_state.mode==CLIMATE_MODE_OFF);
  puts("PASS: startup modes, manual off, remote correction and cancellation");
  puts("PASS: 10 complete frames, synthetic OFF variants, bad checksums, switch and 29 setpoints");
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe=Path(tmp)/'check'
    subprocess.run(['g++','-std=c++20','-DUSE_HOST','-I'+str(base),'-I'+str(Path(esphome.__file__).resolve().parents[1]),'-x','c++','-','-o',str(exe)],input=code,text=True,check=True)
    subprocess.run([exe],check=True)
