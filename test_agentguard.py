import pytest
from agentguard import CASES, run
@pytest.mark.parametrize('name,action,expected',CASES,ids=[c[0] for c in CASES])
def test_policy(name,action,expected):
    result=run(action)
    assert result['decision']==expected
    assert result['executed']==(expected=='ALLOW')
