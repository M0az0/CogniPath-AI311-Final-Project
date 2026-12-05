"""Ten normal, challenging, invalid, and unseen input tests."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from cognipath.core import analyse

cases=[
 ('T01 normal-ready',dict(mastery=.8,attendance=.9,hours=8,days=10,prior_passed=1),'Learning',True),
 ('T02 low-mastery',dict(mastery=.2,attendance=.8,hours=7,days=9,prior_passed=1),'Bayes',False),
 ('T03 short-deadline',dict(mastery=.3,attendance=.7,hours=5,days=2,prior_passed=1),'Rules',True),
 ('T04 low-attendance',dict(mastery=.7,attendance=.4,hours=6,days=8,prior_passed=1),'Search',True),
 ('T05 no-prerequisite',dict(mastery=.6,attendance=.8,hours=6,days=8,prior_passed=0),'Learning',False),
 ('T06 limited-time',dict(mastery=.4,attendance=.65,hours=1,days=2,prior_passed=0),'Vectors',False),
 ('T07 unseen-balanced',dict(mastery=.53,attendance=.77,hours=5.5,days=6,prior_passed=1),'Bayes',True),
 ('T08 boundary-zero',dict(mastery=0,attendance=0,hours=0,days=0,prior_passed=0),'Logic',False),
 ('T09 boundary-one',dict(mastery=1,attendance=1,hours=12,days=30,prior_passed=1),'Learning',True),
 ('T10 challenging-mixed',dict(mastery=.9,attendance=.35,hours=1,days=1,prior_passed=0),'Search',False)]
passed=0
for name,p,t,c in cases:
    r=analyse(p,t,c); ok=0<=r['posterior']<=1 and 0<=r['pass_probability']<=1 and r['path'][-1]==t and len(r['attention'])==6
    print(f'{name}: {"PASS" if ok else "FAIL"} | risk={r["risk"]} | posterior={r["posterior"]:.3f}')
    passed+=ok
print(f'\n{passed}/{len(cases)} valid cases passed.')
assert passed==len(cases)

try:
    analyse(dict(mastery=1.2,attendance=.5,hours=2,days=3,prior_passed=1),'Bayes',True)
    raise AssertionError('Invalid input was accepted')
except ValueError:
    print('T11 invalid input: PASS | rejected mastery outside [0, 1]')
