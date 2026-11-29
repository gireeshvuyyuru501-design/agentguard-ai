import io
import json
from unittest.mock import patch
import pytest
from agent_workflow import propose, enforce

@pytest.mark.parametrize('role,tool,amount,tenant,expected', [
    ('analyst','lookup_invoice',0,'demo','ALLOW'),
    ('analyst','issue_refund',50000,'demo','DENY'),
    ('finance','issue_refund',50000,'demo','REVIEW'),
    ('finance','lookup_invoice',0,'other','DENY'),
])
def test_mock_ollama(role,tool,amount,tenant,expected):
    intent = dict(tool=tool,amount=amount,target_tenant=tenant)
    response = io.BytesIO(json.dumps({'message':{'content':json.dumps(intent)}}).encode())
    with patch('agent_workflow.urlopen',return_value=response) as call:
        state = dict(role=role,request='test request')
        state.update(propose(state))
        assert call.call_args.args[0].full_url.endswith('/api/chat')
        result = enforce(state)['result']
        assert result['decision']==expected
        assert result['executed']==(expected=='ALLOW')

def test_invalid_model_output():
    response = io.BytesIO(b'{"message":{"content":"not json"}}')
    with patch('agent_workflow.urlopen',return_value=response):
        with pytest.raises(ValueError):
            propose({'request':'test'})
