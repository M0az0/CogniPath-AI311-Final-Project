"""Interactive Tkinter application for CogniPath."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tkinter as tk
from tkinter import ttk, messagebox
from cognipath.core import TOPICS, analyse

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title('CogniPath | Cognitive AI Study Coach'); self.geometry('1120x720'); self.configure(bg='#f5f7fb')
        self.vars={}; form=ttk.LabelFrame(self,text='Student evidence'); form.pack(fill='x',padx=15,pady=12)
        specs=[('Mastery (0-1)','0.50'),('Attendance (0-1)','0.75'),('Hours available','5'),('Days to assessment','7'),('Prior prerequisite passed (0/1)','1')]
        for i,(label,value) in enumerate(specs):
            ttk.Label(form,text=label).grid(row=0,column=i,padx=7,pady=5)
            v=tk.StringVar(value=value); self.vars[label]=v; ttk.Entry(form,textvariable=v,width=14).grid(row=1,column=i,padx=7,pady=5)
        self.topic=tk.StringVar(value='Learning'); self.correct=tk.BooleanVar(value=True)
        ttk.Label(form,text='Target topic').grid(row=0,column=5,padx=7); ttk.Combobox(form,textvariable=self.topic,values=TOPICS,width=13,state='readonly').grid(row=1,column=5)
        ttk.Checkbutton(form,text='Self-check correct',variable=self.correct).grid(row=1,column=6,padx=10)
        ttk.Button(form,text='Generate explainable plan',command=self.run).grid(row=1,column=7,padx=10)
        self.out=tk.Text(self,wrap='word',font=('Consolas',10),bg='white'); self.out.pack(fill='both',expand=True,padx=15,pady=(0,15))
        self.run()
    def run(self):
        try:
            values=list(self.vars.values()); p={'mastery':float(values[0].get()),'attendance':float(values[1].get()),'hours':float(values[2].get()),'days':float(values[3].get()),'prior_passed':float(values[4].get())}
            if not (0<=p['mastery']<=1 and 0<=p['attendance']<=1 and p['hours']>=0 and p['days']>=0 and p['prior_passed'] in (0,1)): raise ValueError
            r=analyse(p,self.topic.get(),self.correct.get()); self.out.delete('1.0','end')
            self.out.insert('end',f'COGNIPATH DECISION\nRisk: {r["risk"]} | Predicted pass probability: {r["pass_probability"]:.1%}\n\n')
            self.out.insert('end',f'1. Bayesian belief update\nPrior mastery = {p["mastery"]:.2f}; likelihood = {r["likelihood"]:.2f}; evidence = {r["evidence"]:.3f}; posterior = {r["posterior"]:.3f}\n\n')
            self.out.insert('end','2. Rule-based reasoning trace\n'+('\n'.join(f"{', '.join(sorted(a))} -> {b}: {m}" for a,b,m in r['trace']) or 'No risk rule fired.')+'\n\n')
            self.out.insert('end','3. BFS prerequisite study sequence\n'+' -> '.join(r['path'])+'\n\n')
            self.out.insert('end','4. Similar learner cases (distance, outcome)\n'+'\n'.join(f"{d:.3f}, {'passed' if c['passed'] else 'did not pass'}" for d,c in r['neighbors'])+'\n\n')
            self.out.insert('end','5. Attention-style resource retrieval\n'+'\n'.join(f"{x['topic']}: attention weight {w:.1%} | {x['text']}" for x,w in r['attention'][:3])+'\n\n')
            self.out.insert('end',f'6. Linear model explanation\nP(pass)=sigmoid(w.x+b), weights={[round(x,2) for x in r["weights"]]}, bias={r["bias"]:.2f}.')
        except Exception:
            messagebox.showerror('Invalid input','Use mastery and attendance between 0 and 1, nonnegative time values, and 0 or 1 for prerequisite status.')
if __name__=='__main__': App().mainloop()
