import subprocess
import random

def generate_all_notes(a=1, b=8):
    notes = []
    for note in 'ABCDEFG':
        for octave in range(a, b + 1):
            notes.append(f"{note}{octave}")
            notes.append(f"{note}#{octave}")

    return notes

NOTES = generate_all_notes(3, 5)
NOTES_QUANTITY = len(NOTES)

class Player:
    def __init__(self, wave: str):
        self.wave = wave

    def generate_wave(self, chord: list[str]) -> list[tuple[str, str]]:
        command_waves = []

        for note in chord:
            command_waves.append(( self.wave, note ))

        return command_waves

def play_waves(waves: list[tuple[str, str]], duration: float = 0.1, volume: float = 0.5):
    command = ['play', '-nq', 'synth', str(duration) ]

    print('chord: ', end='')

    for wave in waves:
        command.append(wave[0])
        command.append(wave[1])

        print(wave[1], end=' ')

    command += [ 'vol', str(volume) ]

    print(':', duration)

    if not waves:
        subprocess.call([ 'play', '-n', 'synth', str(duration), 'vol', '0'], stderr=subprocess.DEVNULL)
        return

    subprocess.call(command, stderr=subprocess.DEVNULL)

waves_formats = [
    'sine',
    'triangle',
    # 'pluck',
     'square',
    #'sawtooth',
    # 'noise',
    # 'pinknoise',
    #'brownnoise',
]

player_volume = 0.5
players = [ Player(wave) for wave in waves_formats ]

chords_quantity = 7
chords_table = [ [ [ note  for note in random.sample(NOTES, k=random.randint(0, 3))] for _ in range(chords_quantity) ] + [ [] ] for _ in players ]

q_table = [ [[ 0 for _ in range(chords_quantity) ] for _ in range(chords_quantity) ] for _ in players  ]

train_epochs = 20
song_size = 3

for _ in range(train_epochs):
    training_players = [
        [ random.randint(0, chords_quantity - 1) for _ in players ] for _ in range(song_size)
    ]

    for chord in training_players:
        waves = []
        for player_index in range(len(players)):
            waves += players[player_index].generate_wave(chords_table[player_index][chord[player_index]]) 

        play_waves(waves)

    rate = int(input('how do you rate this song? 1-5 '))

    for player_index in range(len(players)):
        for i in range(1, song_size):
            q_table[player_index][training_players[i - 1][player_index]][training_players[i][player_index]] += rate - 3


print("PLAYING AN A.I GENERATED SONG!!!!!!")

song_size = 1000;
stack = [ ([ random.randint(0, chords_quantity - 1) for _ in players ], 1) ]

while stack:
    players_chord, depth = stack.pop()

    if depth == song_size:
        break

    waves = []

    for player_index, chord_index in enumerate(players_chord):
        waves += players[player_index].generate_wave(chords_table[player_index][chord_index]) 

    play_waves(waves)

    next_players_chord = []
    
    for player_index, chord_index in enumerate(players_chord):
        neighbors_quantity = chords_quantity * 0.8
        player_chords = random.sample(range(chords_quantity), k=int(neighbors_quantity))
        player_chords = sorted(player_chords, key=lambda x: q_table[player_index][chord_index][x] * sum(q_table[player_index][x]) / NOTES_QUANTITY, reverse=True)
        next_players_chord.append(player_chords[0])

    stack.append((next_players_chord, depth + 1))

