import pandas as pd
from pathlib import Path
from experiments.peak_correction.hoang_an_niw import cham_bien_the as G, cham_niw as C, chan_doan_niw as D
R=G.ROOT; tr=C.load_trace(); rows=[]
for s in range(6):
    sc=G.points("original",s,"xacnhan").reset_index()
    run=G.find("original",s,"xacnhan"); n=D.niw_table(run,tr)
    tt=n[n.tondong]; ll=tt[tt.model_type=="llama2-70b"]
    late=int(n.tre_that.sum()); unf=int(n.completion.isna().sum())
    ev=int(((ll.region=="eastus")).sum())
    for m in [*C.MODELS,"ALL"]:
        r=sc[sc.model==m].iloc[0]
        rows.append(dict(seed=s,model=m,ih=r.ih,p95_s=r.p95_s,miss_pct=r.miss_pct,niw_ton=int(r.niw_pending),iw_ton=int(r.iw_pending),
            llama2_eastus_ton=ev if m=="ALL" else None,niw_tre_han_that=late if m=="ALL" else None,niw_chua_xong_khi_ket_thuc=unf if m=="ALL" else None))
d=pd.DataFrame(rows); out=Path(R/"_phan_tich/xacnhan"); d.to_csv(out/"ltua_goc_seed0_5.csv",index=False)
pd.set_option("display.width",250)
print(d[d.seed>=4].round(4).to_string(index=False))
g=d.groupby("model")[["ih","p95_s","miss_pct","niw_ton","iw_ton"]].agg(["mean","min","max"]).round(4)
print(g.to_string())
a=d[d.model=="ALL"]; print(a[["seed","niw_ton","llama2_eastus_ton","niw_tre_han_that","niw_chua_xong_khi_ket_thuc"]].to_string(index=False))
print(a[["niw_ton","llama2_eastus_ton"]].agg(["mean","min","max"]).round(1))
