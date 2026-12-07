import pandas as pd
from pathlib import Path
from experiments.peak_correction.hoang_an_niw import cham_bien_the as G, cham_niw as C, chan_doan_niw as D
R=G.ROOT; tr=C.load_trace(); rows=[]
LEAD={4:dict(ih=1791.25,p95=3.0540,miss=10.629,iw=515,niw=725,mins=16.26),5:dict(ih=1787.75,p95=3.0562,miss=10.647,iw=512,niw=204,mins=17.72)}
for pol in ("original","paced","hybrid"):
    for s in range(6):
        if pol=="paced" and s>=4:
            L=LEAD[s]; rows.append(dict(policy=pol,seed=s,niw_ton=L["niw"],llama2_east_ton=None,niw_tre_han=None,ih=L["ih"],p95=L["p95"],miss=L["miss"],iw_ton=L["iw"],niw_tb_phut=L["mins"])); continue
        sc=G.points(pol,s,"hybrid").loc["ALL"]; run=G.find(pol,s,"hybrid"); n=D.niw_table(run,tr)
        tt=n[n.tondong&(n.model_type=="llama2-70b")]
        late=int(n.tre_that.sum()) if C.run_end(run)>C.END else None
        rows.append(dict(policy=pol,seed=s,niw_ton=int(sc.niw_pending),llama2_east_ton=int((tt.region=="eastus").sum()),niw_tre_han=late,ih=sc.ih,p95=sc.p95_s,miss=sc.miss_pct,iw_ton=int(sc.iw_pending),niw_tb_phut=sc.niw_elapsed_mean_s/60))
d=pd.DataFrame(rows); out=R/"_phan_tich/xacnhan"; d.to_csv(out/"bang_6seed_3chinh_sach.csv",index=False)
pd.set_option("display.width",250)
print(d.round(3).to_string(index=False))
o=d[d.policy=="original"].set_index("seed")
cols=["ih","p95","miss","iw_ton","niw_ton","niw_tb_phut"]
pc=[]
for pol in ("paced","hybrid"):
    x=d[d.policy==pol].set_index("seed")
    for s in range(6): pc.append(dict(policy=pol,seed=s,**{c+"_pct":100*(x.loc[s,c]-o.loc[s,c])/o.loc[s,c] for c in cols}))
pc=pd.DataFrame(pc); pc.to_csv(out/"pct_so_ltua_6seed.csv",index=False)
print(pc.round(2).to_string(index=False))
print(pc.groupby("policy").agg(["mean","min","max"]).round(2).T.to_string())
print(d.groupby("policy")[["niw_ton","llama2_east_ton","ih","p95","miss"]].agg(["mean","min","max"]).round(3).T.to_string())
