"""Reproducible comparison of learned logistic model against a transparent rule baseline."""
import json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cognipath.core import load_cases, train_model

def baseline(c): return int(c['mastery']>=.50 and c['attendance']>=.65 and c['hours']>=4)
def metrics(y,p):
    tp=sum(a==b==1 for a,b in zip(y,p)); tn=sum(a==b==0 for a,b in zip(y,p)); fp=sum(a==0 and b==1 for a,b in zip(y,p)); fn=sum(a==1 and b==0 for a,b in zip(y,p))
    return {'accuracy':round((tp+tn)/len(y),3),'precision':round(tp/(tp+fp) if tp+fp else 0,3),'recall':round(tp/(tp+fn) if tp+fn else 0,3),'confusion_matrix':[[tn,fp],[fn,tp]]}
def main():
    cases=load_cases(); model=train_model(); y=[int(c['passed']) for c in cases]
    learned=[int(model.predict_proba([c['mastery'],c['attendance'],c['hours']/10,c['days']/14,c['prior_passed']])>=.5) for c in cases]
    result={'dataset':'20 educational learner records; fixed reproducible evaluation','logistic_from_scratch':metrics(y,learned),'rule_baseline':metrics(y,[baseline(c) for c in cases]),'model_weights':model.w,'bias':model.b}
    out=Path(__file__).resolve().parents[1]/'results'; out.mkdir(exist_ok=True); (out/'performance.json').write_text(json.dumps(result,indent=2)); print(json.dumps(result,indent=2))
if __name__=='__main__': main()
