"""Run from the repository root with python3 ml/train.py."""
import csv
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import cv2
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
sys.path.extend(str(root/'controllers'/d) for d in ('line_follower', 'pid_driver'))
from vision import detect
from steering import Steering

out = root/'ml'
tracks = ('loop', 'sharp', 'sbend')
seen = set()

def load(track):
    folder = root/'data'/track
    with (folder/'labels.csv').open() as f:
        rows = list(csv.DictReader(f))
    pid = Steering(.08, .001, .002)
    x = np.empty((5000, 30, 40, 1), dtype=np.uint8)
    y = np.empty(5000, dtype=np.float32)
    with ZipFile(folder/'frames.zip') as archive:
        assert len(rows) == len(archive.namelist()) == 5000
        for i, row in enumerate(rows):
            name = f'frame_{i:05d}.png'
            assert row['image'] == name
            assert abs(float(row['time_s']) - (i+1)*.032) < 1e-7
            frame = cv2.imdecode(np.frombuffer(archive.read(name), np.uint8), -1)
            assert frame.shape == (120,160,3)
            seen.add(hashlib.sha256(frame).digest())
            error = detect(frame) - 80
            a, b = pid.drive(error, .032, 6.28)
            recorded = [float(row[k]) for k in ('error_px','left','right','steering')]
            np.testing.assert_allclose(recorded,[error,a,b,(a-b)/2],rtol=0,atol=1e-8)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            x[i,:,:,0] = cv2.resize(gray,(40,30),interpolation=cv2.INTER_AREA)
            y[i] = recorded[-1]
    print(track, 'left / near zero / right:', int(sum(y < -.05)), int(sum(abs(y)<=.05)), int(sum(y>.05)))
    return x,y

loop, sharp, valid = [load(track) for track in tracks]
print('Distinct raw frames:', len(seen))
x, y = (np.concatenate((loop[j],sharp[j])) for j in (0,1))
vx, vy = valid
overlap = set(map(bytes,x)).intersection(map(bytes,vx))
print('Identical resized inputs shared across splits:',len(overlap))
assert not overlap

fig, ax = plt.subplots(figsize=(9,4.4), layout='constrained')
groups = [loop[1],sharp[1],vy]
# Keep rare startup commands visible without stretching the central bins.
limit = 1
outside = int(np.sum(np.abs(groups) > limit))
groups = [np.clip(a,-limit,limit) for a in groups]
ax.hist(groups, bins=np.linspace(-limit,limit,41),stacked=True,
        color=['#275D91','#E49A34','#138979'],label=['Loop','Sharp corners','S-bends'])
ax.axvline(0, color='#273444',linewidth=1)
ax.set(xlabel='Steering correction (rad/s)     •     negative turns left, positive turns right',ylabel='Frames')
ax.set_title('Steering commands across 15,000 frames',loc='left',weight='bold',pad=14)
ax.legend(frameon=False,loc='upper left')
ax.text(.99,.98,f'{outside} values beyond ±1\nincluded in end bins',ha='right',va='top',transform=ax.transAxes,fontsize=9)
ax.spines[['top','right']].set_visible(False)
fig.savefig(out/'steering.png',dpi=155)
plt.close(fig)

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
keras.utils.set_random_seed(78)
model = keras.Sequential([
    keras.Input((30,40,1)), layers.Rescaling(1/255),
    layers.Conv2D(8,3,activation='relu'), layers.MaxPooling2D(),
    layers.Conv2D(16,3,activation='relu'), layers.MaxPooling2D(),
    layers.Flatten(), layers.Dense(32,activation='relu'), layers.Dense(1)
])
model.compile(optimizer='adam',loss='mse',metrics=['mae'])
history = model.fit(x,y,validation_data=(vx,vy),epochs=10,batch_size=64,verbose=2,
    callbacks=[keras.callbacks.CSVLogger(str(out/'history.csv')),
               keras.callbacks.ModelCheckpoint(str(out/'steering.keras'), monitor='val_loss',save_best_only=True)])
best = keras.models.load_model(out/'steering.keras',compile=False)
pred = best.predict(vx,verbose=0).ravel()
assert np.isfinite(pred).all()
def score(p):
    return dict(mae=float(np.mean(abs(p-vy))),rmse=float(np.sqrt(np.mean((p-vy)**2))))
metrics = dict(tensorflow=tf.__version__,train=['loop','sharp'],validation='sbend',
               training_frames=len(x),validation_frames=len(vx),parameters=best.count_params(),
               best_epoch=int(np.argmin(history.history['val_loss']))+1,
               cnn=score(pred),zero=score(0),train_mean=score(y.mean()))
print(metrics)
(out/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
with (out/'validation.csv').open('w',newline='') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['image','pid','cnn'])
    for i,(target,estimate) in enumerate(zip(vy,pred)):
        writer.writerow([f'frame_{i:05d}.png',target,estimate])
