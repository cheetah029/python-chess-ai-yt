import os

import pygame


def silent():
    """True when sound must not play: automated test runs (#420).

    Test suites drive the windows, which play the move and capture
    sounds. A test run is never allowed to reach the user's speakers, so
    the test conftests set LGREF_SILENT=1 (and the SDL audio driver to
    'dummy', which silences pygame a second way).
    """
    return os.environ.get('LGREF_SILENT') == '1'


class Sound:

    def __init__(self, path):
        self.path = path
        self.sound = pygame.mixer.Sound(path)

    def play(self):
        if silent():
            return
        pygame.mixer.Sound.play(self.sound)
