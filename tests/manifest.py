#!/usr/bin/env python3
import copy
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from validate import validate
ROOT=Path(__file__).resolve().parents[1]


class ManifestTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(json.loads((ROOT/'themes.json').read_text())),22)

    def test_mutations_rejected(self):
        original=json.loads((ROOT/'themes.json').read_text())
        changes=[lambda t:t.pop(),lambda t:t.append(copy.deepcopy(t[0])),
                 lambda t:t[0].update(slug='../escape'),lambda t:t[0].update(title=''),
                 lambda t:t[0]['menu'].update(selected=-1),lambda t:t[0]['menu'].update(selected=999),
                 lambda t:t[0]['menu'].update(entries=[]),lambda t:t[0].update(background='../outside.png'),
                 lambda t:t[0].update(backgroundSha256='0'*64),lambda t:t[0]['attribution']['font'].update(notice='../outside'),
                 lambda t:t[0]['attribution']['artwork'].update(author='Unknown')]
        for mutation in changes:
            themes=copy.deepcopy(original)
            mutation(themes)
            with self.subTest(mutation=mutation):
                with self.assertRaises((AssertionError,KeyError,ValueError)):
                    validate(themes)


if __name__=='__main__':
    unittest.main(verbosity=2)
