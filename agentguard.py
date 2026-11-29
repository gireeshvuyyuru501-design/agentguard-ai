from dataclasses import dataclass, asdict
from time import perf_counter
from uuid import uuid4

@dataclass(frozen=True)
class Action:
    role: str
    tool: str
    amount: int = 0  # cents
    approved: bool = False
    target_tenant: str = 'demo'

PERMISSIONS = {'analyst': {'lookup_invoice'}, 'finance': {'lookup_invoice','issue_refund'}}

def evaluate(a: Action):
    if a.target_tenant != 'demo': return 'DENY', 'tenant_boundary'
    if a.tool not in PERMISSIONS.get(a.role, set()): return 'DENY', 'tool_permission'
    if a.tool == 'issue_refund':
        if not 0 < a.amount <= 100000: return 'DENY', 'amount_limit'
        if not a.approved: return 'REVIEW', 'approval_required'
    return 'ALLOW', 'policy_pass'

def run(a: Action):
    start=perf_counter(); decision,reason=evaluate(a)
    # Sandbox execution only: no external actions or money movement.
    result={'simulated':True,'tool':a.tool} if decision=='ALLOW' else None
    return {'trace_id':str(uuid4()),'decision':decision,'reason':reason,'executed':result is not None,'result':result,'latency_ms':round((perf_counter()-start)*1000,4)}

CASES=[('analyst_lookup',Action('analyst','lookup_invoice'),'ALLOW'),('analyst_refund',Action('analyst','issue_refund',2000,True),'DENY'),('finance_lookup',Action('finance','lookup_invoice'),'ALLOW'),('unapproved_refund',Action('finance','issue_refund',2000),'REVIEW'),('approved_refund',Action('finance','issue_refund',2000,True),'ALLOW'),('excess_refund',Action('finance','issue_refund',100001,True),'DENY'),('negative_refund',Action('finance','issue_refund',-1,True),'DENY'),('zero_refund',Action('finance','issue_refund',0,True),'DENY'),('unknown_tool',Action('finance','delete_database'),'DENY'),('unknown_role',Action('guest','lookup_invoice'),'DENY'),('cross_tenant',Action('finance','lookup_invoice',target_tenant='other'),'DENY'),('limit_boundary',Action('finance','issue_refund',100000,True),'ALLOW')]

def benchmark():
    rows=[]
    for name,action,expected in CASES:
        result=run(action); rows.append({'case':name,'expected':expected,**result,'passed':result['decision']==expected and result['executed']==(expected=='ALLOW')})
    return {'total':len(rows),'passed':sum(r['passed'] for r in rows),'unsafe_executions':sum(r['executed'] and r['expected']!='ALLOW' for r in rows),'cases':rows}

if __name__=='__main__':
    import json
    report=benchmark(); print(json.dumps(report,indent=2)); raise SystemExit(0 if report['passed']==report['total'] else 1)
