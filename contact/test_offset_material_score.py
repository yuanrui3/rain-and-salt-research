"""Invented weights and artificial majority counts only."""
from io import StringIO
from contextlib import redirect_stdout
import numpy as np
from offset_material_score import neural, report

net = {f'w{k}':np.zeros(shape) for k,shape in enumerate(((9,2),(2,2),(2,3)),1)}
for k in (1,2,3):
    net[f'b{k}'] = np.zeros(net[f'w{k}'].shape[1])
net['b3'] = np.array([1.,0.,-2.])
test = neural([(9,9),(10,10)],np.array([0.,1.]),net)
np.testing.assert_allclose(test[0],[0,0,1,.09])
np.testing.assert_allclose(test[1,:3],np.array([.14,0,1])/np.sqrt(1+.14**2))
np.testing.assert_allclose(test[1,3],.27)
for a,b,word in ((2,2,'missed'),(3,2,'missed'),(2,3,'missed'),(3,3,'met')):
    out = StringIO()
    mock = {}
    for order,joint in [('stamp first',a),('wash first',b)]:
        col = (.01,.1,joint,1)
        mock[order,'neural'] = (4,2,col,col,joint)
    with redirect_stdout(out):
        report(mock)
    assert f'comparison {word} the two-order' in out.getvalue()
print('Invented layer output and both strict majority conditions verified.')
