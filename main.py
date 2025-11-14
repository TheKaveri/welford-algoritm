import numpy as np
from dataclasses import dataclass
import serial.tools.list_ports as lib

@dataclass
class RunningStats:
    def __post_init__(self):
        self.curr_value = None

    def update(self, value: float):
        value = float(value)
        if self.curr_value is None:
            self.maximum = value
            self.minimum = value
            self.span = 0.0

            self.n = 1
            self.mean = value
            self.variance = 0.0
            self.std = 0.0

            self.curr_value = value
            return

        self.maximum = max(self.maximum, value)
        self.minimum = min(self.minimum, value)
        self.span = self.maximum - self.minimum

        # A custom implementation of Welford's
        # Algorithm for running mean and variance
        # Credit: https://changyaochen.github.io/welford/
        # Note: The credit source has some typos but the
        # below code is correct and well tested.
        self.n += 1
        prev_mean = self.mean
        self.mean = ((self.n - 1) * prev_mean + value) / self.n
        self.variance = (
            self.variance
            + ((value - prev_mean) * (value - self.mean) - self.variance) / self.n
        )
        self.std = np.sqrt(self.variance)

        self.curr_value = value

"""
NOTE:
For performance benchmarks, I initialized a numpy array 'data' of size 100,000. 
Then, I assigned random numbers, using np.random.normal(), to each index of 'data'
in the order 0 to 99,999.

After each assignment to a particular index, say 'i', I computed the mean and standard
deviation of the segment data[:i + 1] using twp approaches:
1. np.mean() & np.std()
2. Welford's algorithm implemented in RunningStats.
Hence, each approach calculates the mean and standard deviation a 100,000 times.

The cumulative time that numpy library functions took was 20 secs whereas Welford's
algorithm managed to do it in 0.08 seconds!!! Thats 250X faster!
"""
