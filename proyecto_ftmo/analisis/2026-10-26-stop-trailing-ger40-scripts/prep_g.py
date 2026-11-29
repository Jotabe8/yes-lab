import sys,os,pickle,numpy as np,pandas as pd
os.environ["HOME"]="/home/claude/g"; os.makedirs("/home/claude/g/work",exist_ok=True)
sys.path.insert(0,"/mnt/user-data/uploads/Prop Firm Challenges/nuevo_sistema")
import engine
engine.SESS["DEUIDXEUR"]=("Europe/Berlin",9*60,17*60+25); engine.SESS["GER40_FTMO"]=("Europe/Berlin",9*60,17*60+25)
def load(inst):
    f="/mnt/user-data/uploads/Prop Firm Challenges/data/DEUIDXEUR_M1_DUKA.csv" if inst=="DEUIDXEUR" else "/mnt/user-data/uploads/Prop Firm Challenges/data/GER40_M1_FTMO.csv"
    m=pd.read_csv(f,parse_dates=["time"]).set_index("time"); return m[["open","high","low","close","spread"]]
engine.load_m1=load
A=engine.build_days("DEUIDXEUR"); B=engine.build_days("GER40_FTMO")
start=min(B); D={d:x for d,x in A.items() if d<start}; D.update(B)
pickle.dump(D,open("ger_days.pkl","wb")); print(len(A),len(B),len(D),min(D),max(D))
