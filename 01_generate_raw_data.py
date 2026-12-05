"""Simulated quick-commerce orders for Chandigarh tricity (Sep-Nov 2026).
No public dataset exists for this, so I simulated one with realistic patterns
AND realistic mess (typos, duplicates, nulls, outliers) to practise cleaning."""
import numpy as np, pandas as pd
rng = np.random.default_rng(2026)
N = 12500
stores = ["Sector 17 Chandigarh","Sector 35 Chandigarh","Industrial Area Phase 1","Sector 5 Panchkula",
          "Sector 20 Panchkula","Phase 7 Mohali","Zirakpur VIP Road","Manimajra"]
store = rng.choice(stores, N, p=[.17,.14,.09,.14,.10,.15,.11,.10])
day = rng.integers(0, 91, N)
hw = np.array([1,.5,.3,.2,.2,.4,1,2,3,3,3.5,4,5,5.5,4,3.5,4,5,6,8,9,8,5,2.5]); hw /= hw.sum()
hour = rng.choice(24, N, p=hw)
ts = pd.Timestamp("2026-09-01") + pd.to_timedelta(day, "D") + pd.to_timedelta(hour*60 + rng.integers(0,60,N), "m")
m = ts.month.values
rain = rng.random(N) < np.select([m==9, m==10], [.25, .08], .03)
fog = (~rain) & (m==11) & ((hour>=21)|(hour<=8)) & (rng.random(N) < .35)
weather = np.where(rain, "Rain", np.where(fog, "Fog", "Clear"))
dist = np.clip(rng.gamma(2.2,.9,N)+.4, .3, 7.5).round(2)
peak = ((hour>=19)&(hour<=22)).astype(int)
load = rng.poisson(1.0 + 1.6*peak + .5*((hour>=12)&(hour<=14)))
s17n = ((store==stores[0])&(hour>=21)).astype(int)
zk = (store==stores[6]).astype(int)
promised = np.where(dist<1.5, 10, np.where(dist<3, 15, 20))
actual = (2.5+3.0*dist+1.3*load+5.5*rain+4*fog+2*peak+5*s17n+2*zk + rng.gamma(2,1.6,N) - 3.2).clip(3).round()
delay = actual - promised
rating = np.clip(np.round(4.7 - .16*np.clip(delay-3,0,None) + rng.normal(0,.5,N)), 1, 5)
df = pd.DataFrame({"order_id": np.arange(100000,100000+N), "order_time": ts, "store": store,
  "distance_km": dist, "items": rng.integers(1,12,N), "order_value": (rng.lognormal(5.5,.55,N)).round(0),
  "riders_busy_at_order": load, "weather": weather, "promised_min": promised, "actual_min": actual,
  "payment_mode": rng.choice(["UPI","Card","COD"], N, p=[.62,.2,.18]), "rating": rating})
# ---- add mess ----
i = rng.choice(N, int(N*.06), replace=False)
df.loc[i,"store"] = [s.upper()+" " if k%2 else s.lower() for k,s in enumerate(df.loc[i,"store"])]
j = rng.choice(N, int(N*.05), replace=False); df.loc[j,"payment_mode"] = df.loc[j,"payment_mode"].str.lower()
df.loc[rng.choice(N,int(N*.03),replace=False),"weather"] = np.nan
df.loc[rng.choice(N,int(N*.01),replace=False),"distance_km"] = np.nan
df.loc[rng.choice(N,40,replace=False),"actual_min"] = 999
df.loc[rng.random(N)<.28,"rating"] = np.nan
df = pd.concat([df, df.sample(190, random_state=1)]).sample(frac=1, random_state=3)
df.to_csv("data/raw_orders.csv", index=False); print(df.shape)
