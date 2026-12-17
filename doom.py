
"""A simple MP3 music player."""

import tkinter as tk
from pathlib import Path
from tkinter import messagebox

import pygame


FOLDER = Path(__file__).resolve().parent

SONGS = [
	{"title": "Should I Stay or Should I Go", "artist": "The Clash", "file": "should_i_stay_or_should_i_go.mp3"},
	{"title": "Purple Rain", "artist": "Prince", "file": "purple_rain.mp3"},
	{"title": "Song 3", "artist": "Unknown Artist", "file": "song3.mp3"},
]


window = tk.Tk()
window.title("Python Music Player")
window.geometry("420x330")

current_song = None
paused = False

pygame.mixer.init()

label = tk.Label(window, text="Playlist", font=("Arial", 18, "bold"))
label.pack(pady=(15, 8))

song_list = tk.Listbox(window, height=6, font=("Arial", 11))
song_list.pack(fill="x", padx=24)

for song in SONGS:
	song_list.insert(tk.END, song["title"] + " — " + song["artist"])

status = tk.Label(window, text="Choose a song from the playlist")
status.pack(pady=10)


def play_song(index):
	global current_song, paused
	current_song = index
	paused = False

	song = SONGS[index]
	status.config(text="Now playing: " + song["title"])

	music_file = FOLDER / "music" / song["file"]
	if not music_file.is_file():
		messagebox.showerror("Missing MP3", "Place the song at:\n" + str(music_file))
		return

	pygame.mixer.music.load(str(music_file))
	pygame.mixer.music.play()


def play_selected():
	selection = song_list.curselection()
	if selection:
		play_song(selection[0])


def play_pause():
	global paused

	if current_song is None:
		play_selected()
	elif paused:
		pygame.mixer.music.unpause()
		paused = False
	elif pygame.mixer.music.get_busy():
		pygame.mixer.music.pause()
		paused = True
	else:
		play_song(current_song)


def next_song():
	index = 0 if current_song is None else (current_song + 1) % len(SONGS)
	play_song(index)


def previous_song():
	index = len(SONGS) - 1 if current_song is None else (current_song - 1) % len(SONGS)
	play_song(index)


def close_player():
	pygame.mixer.music.stop()
	pygame.mixer.quit()
	window.destroy()


controls = tk.Frame(window)
controls.pack(pady=12)

tk.Button(controls, text="Previous", command=previous_song).pack(side="left", padx=5)
tk.Button(controls, text="Play / Pause", command=play_pause).pack(side="left", padx=5)
tk.Button(controls, text="Next", command=next_song).pack(side="left", padx=5)

song_list.bind("<Double-Button-1>", lambda event: play_selected())
window.protocol("WM_DELETE_WINDOW", close_player)

window.mainloop()

