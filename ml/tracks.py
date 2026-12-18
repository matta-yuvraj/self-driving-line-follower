"""Build clockwise training tracks in metres on a 90 cm floor."""
from pathlib import Path
import cv2
import numpy as np

worlds = Path(__file__).resolve().parents[1] / 'worlds'
def arc(x, y, radius, start, end):
    a = np.linspace(start, end, 150)
    return np.column_stack((x + radius*np.cos(a), y + radius*np.sin(a)))

pi = np.pi
sharp = [arc(x, y, .135, i*pi/2, (i+1)*pi/2)
         for i, (x,y) in enumerate([(.145,.145),(-.145,.145),(-.145,-.145),(.145,-.145)])]
y = np.linspace(-.21,.21,300)
offset = .032*(1 + np.cos(pi*y/.21))
sbend = [arc(0,.21,.17,0,pi), np.column_stack((- .17 + offset[::-1],y[::-1])),
         arc(0,-.21,.17,pi,2*pi), np.column_stack((.17 + offset,y))]
for name, parts, start in [('sharp',sharp,.28), ('sbend',sbend,.234)]:
    pixels = np.rint(255.5 + np.vstack(parts)*[512/.9,-512/.9]).astype(np.int32)
    floor = np.full((512,512,3),255,np.uint8)
    cv2.polylines(floor,[pixels],True,(0,0,0),16,cv2.LINE_AA)
    assert cv2.imwrite(str(worlds/'textures'/f'{name}.png'),floor)
    world = (worlds/'collect_loop.wbt').read_text().replace('loop_track.png',name+'.png')
    world = world.replace('translation 0.22',f'translation {start}').replace('1.5708','-1.5708')
    world = world.replace('controller "collect_loop"',f'controller "collect_tracks"\n  controllerArgs [ "{name}" ]')
    (worlds/f'{name}.wbt').write_text(world)
