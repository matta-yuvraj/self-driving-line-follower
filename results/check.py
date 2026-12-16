from pathlib import Path

import numpy as np

# Require all five baseline runs so missing logs cannot silently pass.
for run in ('P_1', 'PD_1', 'PID_1', 'Tuned_1', 'Tuned_5'):
    path = Path(__file__).parent / f'{run}.csv'
    data = np.loadtxt(path, delimiter=',', skiprows=1)
    lap, time, x, y, error, left, right = data.T
    assert np.isfinite(data).all()
    assert np.allclose(np.diff(time, prepend=0), 0.032)
    count = int(path.stem.split('_')[-1])
    for i in range(1, count + 1):
        section = data[lap == i]
        top = np.flatnonzero(section[:, 3] > .28)[0]
        far = np.flatnonzero(section[:, 2] < -.16)[0]
        bottom = np.flatnonzero(section[:, 3] < -.28)[0]
        assert top < far < bottom
        assert section[-2, 3] < 0 <= section[-1, 3]
        assert .16 < section[-1, 2] < .28
    straight = abs(y) < .14
    changes = np.count_nonzero(np.diff(np.sign(error[abs(error) > 1])))
    print(path.stem, len(time), time[-1], 'seconds')
    print('MAE, RMSE, peak, straight, bend, sign changes')
    print(abs(error).mean(), np.sqrt(np.mean(error**2)), abs(error).max(),
          abs(error[straight]).mean(), abs(error[~straight]).mean(), changes)
