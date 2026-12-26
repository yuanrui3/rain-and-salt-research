"""Invented states only."""
import numpy as np
from pathlib import Path
from predicted_replay_score import inspect,table

q = np.zeros((164,4,2))
q[1,0] = (-2.,1.)
j = np.zeros((164,4),dtype=np.uint8)
j[1,0] = 255
words = [bytes((0,0))]*656
words[4] = bytes((217,255))
assert inspect(q,j,words)==(2,0,'-',0,'-')
j[1,0] = 0
words[4] = bytes((217,0))
assert inspect(q,j,words)==(2,1,4,1,4)
assert len(table(Path(__file__).with_name('StateReplayResults.md').read_text()))==4
print('Predicted and mixed record fixtures and reference table passed.')
