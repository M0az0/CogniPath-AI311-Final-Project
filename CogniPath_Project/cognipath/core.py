"""Core cognitive components for CogniPath. Uses only the Python standard library."""
from __future__ import annotations
import csv, json, math
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ["Vectors", "Logic", "Rules", "Search", "Bayes", "Learning"]

def sigmoid(z):
    z = max(-35, min(35, z))
    return 1.0 / (1.0 + math.exp(-z))

def dot(a, b): return sum(x*y for x, y in zip(a, b))
def norm(a): return math.sqrt(dot(a, a))
def cosine(a, b):
    d = norm(a) * norm(b)
    return dot(a, b) / d if d else 0.0

class LogisticFromScratch:
    """Binary logistic model optimized with batch gradient descent."""
    def __init__(self, lr=0.35, epochs=700): self.lr, self.epochs, self.w, self.b = lr, epochs, [], 0.0
    def fit(self, X, y):
        n, p = len(X), len(X[0]); self.w, self.b = [0.0]*p, 0.0
        for _ in range(self.epochs):
            probs = [sigmoid(dot(self.w, row)+self.b) for row in X]
            err = [q-t for q, t in zip(probs, y)]
            for j in range(p): self.w[j] -= self.lr * sum(e*r[j] for e,r in zip(err,X))/n
            self.b -= self.lr * sum(err)/n
        return self
    def predict_proba(self, row): return sigmoid(dot(self.w, row)+self.b)

def load_cases():
    with open(ROOT/'data/learner_cases.csv', newline='', encoding='utf8') as f:
        return [{k: float(v) for k,v in row.items()} for row in csv.DictReader(f)]

def train_model():
    cases = load_cases()
    X = [[c[k] for k in ('mastery','attendance','hours','days','prior_passed')] for c in cases]
    # Scale hours / days to preserve interpretable input range.
    X = [[r[0],r[1],r[2]/10,r[3]/14,r[4]] for r in X]
    return LogisticFromScratch().fit(X, [c['passed'] for c in cases])

def bayes_update(prior, correct):
    """P(mastery|answer) with P(correct|mastery)=.85, P(correct|not)=.25."""
    likelihood = .85 if correct else .15
    alt = .25 if correct else .75
    numerator = likelihood * prior
    evidence = numerator + alt * (1-prior)
    return numerator/evidence, likelihood, evidence

def forward_chain(profile):
    facts = set(); trace=[]
    if profile['mastery'] < .45: facts.add('low_mastery')
    if profile['attendance'] < .70: facts.add('low_attendance')
    if profile['hours'] < 4: facts.add('low_time')
    if profile['days'] <= 3: facts.add('urgent_deadline')
    if profile['prior_passed'] < .5: facts.add('missing_prerequisite')
    rules = [
        ({'low_mastery','urgent_deadline'}, 'prioritize_core_review', 'Low mastery with a near deadline needs a focused review.'),
        ({'low_attendance'}, 'recommend_catch_up', 'Attendance evidence suggests revisiting missed material.'),
        ({'low_time'}, 'use_micro_sessions', 'Limited time calls for short targeted sessions.'),
        ({'missing_prerequisite'}, 'start_with_prerequisites', 'Prerequisite evidence triggers foundation-first planning.'),
        ({'low_mastery','low_time'}, 'high_risk', 'Low mastery and limited time jointly indicate elevated risk.')]
    changed=True
    while changed:
        changed=False
        for conditions, conclusion, message in rules:
            if conditions <= facts and conclusion not in facts:
                facts.add(conclusion); trace.append((conditions, conclusion, message)); changed=True
    return facts, trace

def bfs_path(target):
    kb=json.loads((ROOT/'data/knowledge_base.json').read_text(encoding='utf8'))['prerequisites']
    # Reverse prerequisite graph. BFS starts at foundations and returns target-relevant order.
    needed=set()
    def visit(t):
        for p in kb[t]:
            if p not in needed: needed.add(p); visit(p)
    visit(target); needed.add(target)
    indeg={t:sum(1 for p in kb[t] if p in needed) for t in needed}
    q=deque(sorted(t for t,d in indeg.items() if d==0)); ordered=[]
    while q:
        x=q.popleft(); ordered.append(x)
        for child, pre in kb.items():
            if x in pre and child in needed:
                indeg[child]-=1
                if indeg[child]==0:q.append(child)
    return ordered

def similar_cases(profile, k=3):
    cases=load_cases(); vector=[profile[x] for x in ('mastery','attendance','hours','days','prior_passed')]
    # normalize compatible numeric features before Euclidean distance
    v=[vector[0],vector[1],vector[2]/10,vector[3]/14,vector[4]]
    scored=[]
    for c in cases:
        r=[c['mastery'],c['attendance'],c['hours']/10,c['days']/14,c['prior_passed']]
        d=math.sqrt(sum((a-b)**2 for a,b in zip(v,r)))
        scored.append((d,c))
    return sorted(scored, key=lambda x:x[0])[:k]

def attend_resources(target):
    resources=json.loads((ROOT/'data/resources.json').read_text(encoding='utf8'))
    query=[1 if t==target else 0 for t in TOPICS]
    scores=[cosine(query,r['vector']) for r in resources]
    exps=[math.exp(s/.35) for s in scores]; z=sum(exps)
    return sorted(zip(resources,[e/z for e in exps]), key=lambda x:x[1], reverse=True)

def analyse(profile, target, correct):
    if (not 0 <= profile['mastery'] <= 1 or not 0 <= profile['attendance'] <= 1 or
        profile['hours'] < 0 or profile['days'] < 0 or profile['prior_passed'] not in (0, 1) or target not in TOPICS):
        raise ValueError('Invalid learner profile or target topic')
    posterior, likelihood, evidence=bayes_update(profile['mastery'],correct)
    model=train_model()
    row=[posterior,profile['attendance'],profile['hours']/10,profile['days']/14,profile['prior_passed']]
    pass_probability=model.predict_proba(row)
    facts, trace=forward_chain({**profile,'mastery':posterior})
    neighbors=similar_cases({**profile,'mastery':posterior})
    attention=attend_resources(target)
    return {'posterior':posterior,'likelihood':likelihood,'evidence':evidence,'pass_probability':pass_probability,
            'risk':'High' if pass_probability<.45 else 'Moderate' if pass_probability<.70 else 'Low',
            'facts':facts,'trace':trace,'path':bfs_path(target),'neighbors':neighbors,'attention':attention,
            'weights':model.w,'bias':model.b,'row':row}
