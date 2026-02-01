import time

class ObjectTracker:
    def __init__(self, loiter_time=30):
        self.object_times = {}
        self.loiter_time = loiter_time

    def update(self, track_id):
        current_time = time.time()

        if track_id not in self.object_times:
            self.object_times[track_id] = current_time

        duration = current_time - self.object_times[track_id]

        if duration > self.loiter_time:
            return True, duration

        return False, duration