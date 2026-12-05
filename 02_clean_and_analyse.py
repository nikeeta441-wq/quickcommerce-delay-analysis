import pandas as pd, numpy as np, json
df = pd.read_csv("data/raw_orders.csv", parse_dates=["order_time"]); log = []
n0 = len(df)
df = df.drop_duplicates("order_id"); log.append(f"Removed {n0-len(df)} duplicate order_ids")
df["store"] = df["store"].str.strip().str.title().str.replace("Phase 1","Phase 1"); log.append(f"Store names standardised: {df.store.nunique()} unique stores")
df["payment_mode"] = df["payment_mode"].str.upper()
bad = df.actual_min > 120; log.append(f"Dropped {bad.sum()} rows with actual_min > 120 (data-entry errors, 999)"); df = df[~bad]
log.append(f"Filled {df.weather.isna().sum()} missing weather as 'Unknown' (kept, not dropped)"); df["weather"] = df.weather.fillna("Unknown")
log.append(f"Imputed {df.distance_km.isna().sum()} missing distances with store median"); df["distance_km"] = df.distance_km.fillna(df.groupby("store").distance_km.transform("median"))
log.append(f"Left {df.rating.isna().sum()} missing ratings blank (customer didn't rate)")
df["hour"] = df.order_time.dt.hour; df["delay"] = df.actual_min - df.promised_min; df["late"] = df.delay > 0
df["month"] = df.order_time.dt.month_name()
df.to_csv("data/clean_orders.csv", index=False)
r = lambda s: [round(float(x),1) for x in s]
g = lambda col: df.groupby(col)
out = {"log": log, "n": len(df), "late_pct": round(df.late.mean()*100,1), "avg_delay": round(df.delay.mean(),1), "avg_rating": round(df.rating.mean(),2)}
h = g("hour").late.mean()*100; out["hour"] = {"x": list(range(24)), "late": r(h), "orders": g("hour").size().tolist()}
w = g("weather"); out["weather"] = {"x": list(w.groups), "late": r(w.late.mean()*100), "delay": r(w.delay.mean())}
s = (g("store").late.mean()*100).sort_values(); out["store"] = {"x": list(s.index), "late": r(s)}
ev = df[df.hour>=21]; out["store_night"] = {"x": list(s.index), "late": r((ev.groupby("store").late.mean()*100).reindex(s.index))}
df["dbin"] = pd.cut(df.distance_km,[0,1,2,3,4,5,8],labels=["<1","1-2","2-3","3-4","4-5","5+"]); out["dist"] = {"x": list(df.groupby("dbin",observed=True).groups), "late": r(df.groupby("dbin",observed=True).late.mean()*100)}
df["lbin"] = df.riders_busy_at_order.clip(0,6); out["load"] = {"x": sorted(df.lbin.unique().tolist()), "late": r(g("lbin").late.mean()*100)}
df["dl"] = pd.cut(df.delay,[-99,0,3,7,12,99],labels=["On time","1-3 min late","4-7","8-12","13+"]); out["rating"] = {"x": list(df.groupby("dl",observed=True).groups), "avg": [round(float(x),2) for x in df.groupby("dl",observed=True).rating.mean()]}
X = np.column_stack([np.ones(len(df)), df.distance_km, df.riders_busy_at_order, df.weather.eq("Rain"), df.weather.eq("Fog"), df.hour.between(19,22), (df.store=="Sector 17 Chandigarh")&(df.hour>=21), df.store.eq("Zirakpur Vip Road")]).astype(float)
b = np.linalg.lstsq(X, df.delay.values, rcond=None)[0]
out["drivers"] = dict(zip(["Per extra km","Per extra busy rider","Rain","Fog","Peak 7-10pm","Sector 17 after 9pm","Zirakpur store"], r(b[1:])))
json.dump(out, open("data/analysis_output.json","w"), indent=1)
print(json.dumps({k:v for k,v in out.items() if k not in("hour",)}, indent=0)[:3800])
print(out["hour"]["late"])
