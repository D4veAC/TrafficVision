"""Run with: python check_tracking.py. No camera or network required."""
import numpy as np
from server import app, state
from motion_pipeline import MotionPipeline


def crossing_check():
    tracker = MotionPipeline(mode='uncalibrated')
    tracker.tripwire_y = 60
    def step(boxes):
        frame = np.zeros((120, 160, 3), np.uint8)
        for x, y, w, h in boxes:
            frame[y:y+h, x:x+w] = (20, 80, 230) if x < 75 else (180, 45, 20)
        tracker._associate(boxes, frame, 0.1)
        return tracker.observation()
    first = step([(30, 34, 18, 14), (104, 70, 18, 14)])
    left, right = [o['id'] for o in first['objects']]
    assert tracker.set_lock(left)
    step([(104, 65, 18, 14), (30, 39, 18, 14)])
    # A short occlusion hides speed; the other object must not inherit the lock.
    assert step([(104, 59, 18, 14)])['target'] == dict(id=left, state='searching', speed=None, crossed=False)
    step([(30, 49, 18, 14), (104, 53, 18, 14)])
    for ly, ry in [(52,51), (54,49), (56,47), (58,45), (54,48), (51,53), (48,58)]:
        obs = step([(104, ry, 18, 14), (30, ly, 18, 14)])
    assert obs['target']['id'] == left and obs['target']['crossed'] and obs['target']['speed'] > 0
    assert {(e['id'],e['direction']) for e in obs['events']} == {(left,'down'), (right,'up')}
    assert tracker.vehicle_count == 2
    for _ in range(tracker.max_missed + 1): obs = step([(104,58,18,14)])
    assert obs['target'] == dict(id=left,state='lost',speed=None,crossed=True)
    assert not tracker.set_lock(left) and tracker.set_lock(None)
    # Two transient detections on opposite sides must not create a new passage.
    step([(55,40,18,14)]); step([(55,56,18,14)])
    assert tracker.vehicle_count == 2


def small_vehicle_check():
    # Two small silhouettes in dim footage; one disappears while crossing the line.
    p = MotionPipeline('objects', mode='uncalibrated', fps=30)
    p.tripwire_y = 90
    for n in range(100):
        frame = np.full((180, 300, 3), 64, np.uint8)
        if 30 <= n < 77:
            t = n-30
            if not 20 <= t < 28:
                y = 38+2*t
                frame[y:y+9, 80:92] = (39, 43, 47)
            y = 132-2*t
            frame[y:y+9, 196:208] = (110, 130, 140)
        p.process_frame(frame)
        if n == 47:
            left = min(p.observation()['objects'], key=lambda o:o['box'][0])['id']
            assert p.set_lock(left)
        if n == 56:
            assert p.observation()['target']['state'] == 'searching' and not p.lock_crossed
        if n == 61:
            assert p.observation()['target']['state'] == 'locked' and p.lock_crossed
    assert p.vehicle_count == 2 and {e['direction'] for e in p.events} == {'up','down'}


def replay_check():
    client = app.test_client()
    def post(path, **data): return client.post('/api/'+path, json=data)
    for right_lane in (False, True):
        rev = post('set_source',source='traffic_multi_object').get_json()['revision']
        for _ in range(42): state.read()
        objects = sorted(state.status()['objects'], key=lambda o:o['box'][0]); assert len(objects)==2
        i = objects[int(right_lane)]['id']
        assert post('target',id=i,revision=rev).get_json()['target']['state']=='locked'
        for _ in range(48):
            assert state.read()
            t=state.status()['target']; assert t['id']==i and t['state']=='locked'
        assert t['crossed'] == right_lane and state.status()['vehicle_count'] == 1
        assert state.status()['events'][0]['id'] == objects[1]['id']
        assert post('reset_counter').get_json()['target']['id'] == i
        assert post('target',id=None,revision=rev).get_json()['target']['state']=='none'
        assert client.get('/api/frame',query_string={'revision':rev}).get_json()['ended']
        assert post('set_source',source='browser_webcam').get_json()['target']['id'] is None
        assert post('target',id=i,revision=rev).status_code == 409
    assert post('set_source',source='http://example.invalid').status_code == 400


def neural_check():
    client = app.test_client()
    rev = client.post('/api/set_source', json={'source':'local_video'}).json['revision']
    def switch(name):
        return client.post('/api/set_detector', json={'revision':rev, 'detector':name})
    assert switch('unknown').status_code == 400
    for name in ('yolox_nano', 'yolox_tiny'):
        assert switch(name).json['detector'] == name
        p = state.pipeline
        frame = np.zeros((120,120,3), np.uint8)
        assert not p.process_frame(frame)['active_objects_count']
        p.tripwire_y = 60
        for y in (32,37,42,47,52,57):
            p._associate([(40,y,20,20)], frame, .04, ['Car'])
            if y == 37: assert p.set_lock(next(iter(p.active_objects)))
        assert p.events == [{'id':p.locked_id, 'label':'Car', 'direction':'down'}]
    assert switch('mog2').json['target']['state'] == 'none' and not state.pipeline.events


if __name__ == '__main__':
    crossing_check(); small_vehicle_check(); replay_check(); neural_check(); print('PASS: small vehicles, occlusion, transient boxes, lock, both directions, replay, model switching and labeled crossings')
