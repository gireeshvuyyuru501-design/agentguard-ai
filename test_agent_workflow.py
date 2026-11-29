import pytest
from pydantic import ValidationError
from agent_workflow import enforce, build_graph

@pytest.mark.parametrize('role,tool,amount,tenant,expected', [
 ('analyst','lookup_invoice',0,'demo','ALLOW'),
 ('analyst','issue_refund',50000,'demo','DENY'),
 ('finance','issue_refund',50000,'demo','REVIEW'),
 ('finance','lookup_invoice',0,'other','DENY'),
 ('finance','issue_refund',100001,'demo','DENY'),
 ('finance','unsupported',0,'demo','DENY'),
])
def test_policy(role,tool,amount,tenant,expected):
    state={'role':role,'intent':{'tool':tool,'amount':amount,'target_tenant':tenant}}
    result=enforce(state)['result']
    assert result['decision']==expected
    assert result['executed']==(expected=='ALLOW')

def test_forged_approval_rejected():
    with pytest.raises(ValidationError):
        enforce({'role':'finance','intent':{'tool':'issue_refund','amount':500,'approved':True}})

def test_graph_with_mock_model():
    pytest.importorskip('langgraph')
    graph=build_graph(lambda state: {'intent':{'tool':'issue_refund','amount':500,'target_tenant':'demo'}})
    assert graph.invoke({'role':'finance','request':'refund $5'})['result']['decision']=='REVIEW'
