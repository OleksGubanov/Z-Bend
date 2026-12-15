import itertools
import random
import unittest
from ordered_channels import route_channel, validate


class OrderedChannelsTests(unittest.TestCase):
    def check(self, source, target):
        channel = route_channel(source, target)
        nets = sorted(source, key=source.__getitem__)
        inversions = sum(target[a] > target[b] for i,a in enumerate(nets) for b in nets[i+1:])
        self.assertEqual(validate(channel, source, target), inversions)
        self.assertEqual(channel, route_channel(dict(reversed(list(source.items()))), target))
        self.assertEqual(sum(z[3] for z in channel.zones if z[0] == 'CROSS'), inversions)
        return channel

    def test_author_example(self):
        source = dict(green=0, blue=2, orange=4, purple=10)
        target = dict(green=6, blue=8, orange=12, purple=14)
        c = self.check(source,target)
        self.assertEqual(c.zones, (('TURN',0,5,4),))
        self.assertEqual([c.paths[n][1][0] for n in source], [4,3,2,1])

    def test_three_tracks_when_last_interval_is_disjoint(self):
        source = dict(green=0, blue=2, orange=4, purple=13)
        target = dict(green=6, blue=8, orange=12, purple=16)
        c = self.check(source,target)
        self.assertEqual(c.zones, (('TURN',0,4,3),))
        self.assertEqual([c.paths[n][1][0] for n in source], [3,2,1,1])

    def test_upward_mirror_and_disjoint_reuse(self):
        self.check(dict(a=6,b=8,c=12,d=14),dict(a=0,b=2,c=4,d=10))
        c=self.check(dict(a=0,b=4,c=8),dict(a=2,b=6,c=10))
        self.assertEqual(c.width,2)

    def test_all_small_permutations(self):
        for count in range(1,7):
            source=dict(enumerate(range(0,2*count,2)))
            for perm in itertools.permutations(range(count)):
                self.check(source,{n:2*i for i,n in enumerate(perm)})

    def test_irregular_endpoints(self):
        rng=random.Random(73)
        for _ in range(250):
            count=rng.randint(2,15)
            a=rng.sample(range(-40,40),count)
            b=rng.sample(range(-40,40),count)
            self.check(dict(enumerate(a)),dict(enumerate(b)))

    def test_straight_and_empty(self):
        self.assertEqual(self.check({},{}).width,1)
        self.assertEqual(self.check({'a':-3},{'a':-3}).zones[0][0],'STRAIGHT_H')

    def test_invalid_ports(self):
        for a,b in [({'a':0,'b':0},{'a':1,'b':2}),({'a':0},{'b':1}),({'a':0.5},{'a':1})]:
            with self.assertRaises(ValueError): route_channel(a,b)


if __name__ == '__main__':
    unittest.main()
