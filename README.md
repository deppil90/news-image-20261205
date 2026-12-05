# One Day in the World — Saturday, 5 December 2026

A make.fun `news-image` entry: a pure-stdlib Python 3.13 program (`main.py`)
that draws a 1024×1024 newspaper front page summing up the world news of
Saturday 5 December 2026 and writes it to `/output/entry.png`.

## The day's stories

1. **United States — Justice:** the Army executes Fort Hood shooter Nidal
   Hasan by firing squad at 1pm in Texas, the first US military execution in
   65 years, after the Supreme Court clears the way.
2. **Russia — Nuclear:** a gunpowder blast at the Sarov nuclear-weapons
   research centre kills five; officials say there is no radiation risk.
3. **Pakistan — Security:** militants seize hostages at Barrick's Reko Diq
   copper-gold mine in Balochistan; security forces launch a rescue operation.
4. **Lebanon — Unrest:** a grenade blast wounds three soldiers as Hezbollah
   supporters protest in Beirut.
5. **India — Economy:** the Reserve Bank raises its key repo rate by half a
   point to 6% to tame inflation.
6. **Markets — Crypto:** Bitcoin slides below $50,000 on encryption-security
   fears.

Also noted: ex-Trump adviser John Bolton jailed for six months; the Papua
unrest death toll rises to 62; Gukesh draws Game 9 of the World Chess
Championship as Sindarov keeps the lead; 23 migrants die off Tunisia; World
Soil Day.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Deterministic: no network, no timestamps, no randomness — two runs write
byte-identical PNGs.
