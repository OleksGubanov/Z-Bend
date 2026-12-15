import itertools
import random
import unittest
from ordered_channels import route_channel, validate, route_branch, validate_branch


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

    def test_cross_outside_detour(self):
        c=self.check(dict(a=0,b=4),dict(a=4,b=0))
        self.assertEqual(c.paths["a"], [(0,0),(2,0),(2,-2),(4,-2),(4,4),(6,4)])
        self.assertEqual(c.paths["b"], [(0,4),(3,4),(3,0),(6,0)])

    def test_invalid_ports(self):
        for a,b in [({'a':0,'b':0},{'a':1,'b':2}),({'a':0},{'b':1}),({'a':0.5},{'a':1})]:
            with self.assertRaises(ValueError): route_channel(a,b)


class BranchTests(unittest.TestCase):
    def test_shared_stem(self):
        targets=dict(top=0,middle=4,bottom=8)
        c=route_branch(0,targets)
        self.assertEqual(c.width,2)
        self.assertEqual(c.paths['bottom'],[(0,0),(1,0),(1,4),(1,8),(2,8)])
        self.assertEqual(validate_branch(c,0,targets),2)
        self.assertEqual(len(c.edges),6)

    def test_separate_far_first(self):
        targets=dict(top=0,middle=4,bottom=8)
        c=route_branch(0,targets,shared=False)
        self.assertEqual(c.paths['bottom'],[(0,0),(1,0),(1,8),(3,8)])
        self.assertEqual(c.paths['middle'],[(0,0),(1,0),(2,0),(2,4),(3,4)])
        self.assertEqual(validate_branch(c,0,targets),2)

    def test_branch_random(self):
        rng=random.Random(74)
        for _ in range(250):
            source=rng.randint(-20,20)
            targets=dict(enumerate(rng.sample(range(-40,40),rng.randint(1,15))))
            for shared in (True,False):
                c=route_branch(source,targets,shared=shared)
                validate_branch(c,source,targets)
                self.assertEqual(sum(1 for n,p in c.paths.items() if p[-1]==(c.width,targets[n])),len(targets))
                self.assertEqual(c,route_branch(source,dict(reversed(list(targets.items()))),shared=shared))

    def test_branch_invalid(self):
        for y,targets in [(0,{}),(0,{'a':2,'b':2}),(0.5,{'a':0})]:
            with self.assertRaises(ValueError): route_branch(y,targets)


if __name__ == '__main__':
    unittest.main()
