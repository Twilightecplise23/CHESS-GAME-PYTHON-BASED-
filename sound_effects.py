import math
import struct
import random
import pygame

class SoundManager:
    def __init__(self):
        self.enabled = False
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.sounds = {
                'move': self._create_sound([(440, 0.06), (554, 0.06)], volume=0.25, wave='sine'),
                'capture': self._create_sound([(220, 0.04), (180, 0.08)], volume=0.35, wave='square'),
                'check': self._create_sound([(880, 0.08), (1174, 0.12)], volume=0.3, wave='sine'),
                'castle': self._create_sound([(330, 0.06), (440, 0.06), (554, 0.08)], volume=0.25, wave='sine'),
                'game_over': self._create_sound([(440, 0.1), (349, 0.15), (293, 0.25)], volume=0.35, wave='sine')
            }
            self.enabled = True
        except Exception as e:
            print(f"Sound initialization note: {e}")
            self.sounds = {}

    def _create_sound(self, note_list, volume=0.3, wave='sine'):
        sample_rate = 22050
        buf = bytearray()
        
        for freq, duration in note_list:
            n_samples = int(sample_rate * duration)
            for i in range(n_samples):
                t = float(i) / sample_rate
                if wave == 'sine':
                    val = math.sin(2.0 * math.pi * freq * t)
                elif wave == 'square':
                    val = 0.5 if math.sin(2.0 * math.pi * freq * t) > 0 else -0.5
                elif wave == 'noise':
                    val = random.uniform(-0.5, 0.5)
                else:
                    val = math.sin(2.0 * math.pi * freq * t)

                # Smooth exponential decay envelope
                envelope = math.exp(-4.0 * t / duration)
                sample_val = val * envelope * volume
                sample_val = max(-1.0, min(1.0, sample_val))
                sample_int = int(sample_val * 32767)
                buf.extend(struct.pack("<h", sample_int))

        try:
            return pygame.mixer.Sound(buffer=bytes(buf))
        except Exception:
            return None

    def play(self, sound_name):
        if self.enabled and sound_name in self.sounds and self.sounds[sound_name]:
            try:
                self.sounds[sound_name].play()
            except Exception:
                pass
