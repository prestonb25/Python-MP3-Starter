"""A small Tkinter MP3 player. Put audio in ./music and covers in ./artwork."""

import tkinter as tk
from pathlib import Path
from tkinter import messagebox

try:
	import pygame
except ImportError:
	pygame = None

try:
	from PIL import Image, ImageTk
except ImportError:
	Image = ImageTk = None


ROOT_DIR = Path(__file__).resolve().parent
PLAYLIST = [
	{"title": "Song 1", "artist": "Unknown Artist", "file": "song1.mp3", "art": "song1.jpg"},
	{"title": "Song 2", "artist": "Unknown Artist", "file": "song2.mp3", "art": "song2.jpg"},
	{"title": "Song 3", "artist": "Unknown Artist", "file": "song3.mp3", "art": "song3.jpg"},
]


class MusicPlayer:
	def __init__(self, window):
		self.window = window
		self.window.title("Python Music Player")
		self.window.geometry("420x530")
		self.window.minsize(360, 460)
		self.current_index = None
		self.cover = None
		self.paused = False
		self.audio_ready = False

		tk.Label(window, text="Playlist", font=("Arial", 18, "bold")).pack(pady=(15, 8))
		self.songs = tk.Listbox(window, height=6, font=("Arial", 11), exportselection=False)
		self.songs.pack(fill="x", padx=24)
		for song in PLAYLIST:
			self.songs.insert(tk.END, f"{song['title']} — {song['artist']}")
		self.songs.bind("<Double-Button-1>", lambda _event: self.play_selected())

		self.artwork = tk.Label(window, text="Select a song", bg="#eeeeee", width=32, height=12)
		self.artwork.pack(pady=18)
		self.status = tk.Label(window, text="Choose a song from the playlist", wraplength=370)
		self.status.pack(pady=5)

		controls = tk.Frame(window)
		controls.pack(pady=12)
		tk.Button(controls, text="Previous", command=self.previous_song).pack(side="left", padx=5)
		self.play_button = tk.Button(controls, text="Play / Pause", command=self.toggle_play)
		self.play_button.pack(side="left", padx=5)
		tk.Button(controls, text="Next", command=self.next_song).pack(side="left", padx=5)

		if pygame is not None:
			try:
				pygame.mixer.init()
				self.audio_ready = True
			except pygame.error as error:
				self.status.config(text=f"Audio initialization failed: {error}")
		else:
			self.status.config(text="Install pygame to enable audio playback.")

		self.window.protocol("WM_DELETE_WINDOW", self.close)

	def play_selected(self):
		selection = self.songs.curselection()
		if selection:
			self.load_song(selection[0])

	def load_song(self, index):
		song = PLAYLIST[index]
		self.current_index = index
		self.paused = False
		self.songs.selection_clear(0, tk.END)
		self.songs.selection_set(index)
		self.songs.activate(index)
		self.status.config(text=f"Now playing: {song['title']} — {song['artist']}")
		self.show_art(ROOT_DIR / "artwork" / song["art"])

		if not self.audio_ready:
			return
		audio_file = ROOT_DIR / "music" / song["file"]
		if not audio_file.is_file():
			messagebox.showerror("Missing MP3", f"Place the song at:\n{audio_file}")
			return
		try:
			pygame.mixer.music.load(str(audio_file))
			pygame.mixer.music.play()
		except pygame.error as error:
			messagebox.showerror("Playback error", str(error))

	def show_art(self, path):
		self.cover = None
		if not path.is_file():
			self.artwork.config(image="", text="Album art not found")
			return
		try:
			if Image is not None:
				image = Image.open(path)
				image.thumbnail((260, 260))
				self.cover = ImageTk.PhotoImage(image)
			else:
				self.cover = tk.PhotoImage(file=str(path))
			self.artwork.config(image=self.cover, text="")
		except (OSError, tk.TclError):
			self.artwork.config(image="", text="Unable to load album art")

	def toggle_play(self):
		if self.current_index is None:
			self.play_selected()
			return
		if not self.audio_ready:
			messagebox.showinfo("Audio unavailable", "Install pygame to play music.")
			return
		if self.paused:
			pygame.mixer.music.unpause()
			self.paused = False
		elif pygame.mixer.music.get_busy():
			pygame.mixer.music.pause()
			self.paused = True
		else:
			self.load_song(self.current_index)

	def next_song(self):
		index = 0 if self.current_index is None else (self.current_index + 1) % len(PLAYLIST)
		self.load_song(index)

	def previous_song(self):
		index = len(PLAYLIST) - 1 if self.current_index is None else (self.current_index - 1) % len(PLAYLIST)
		self.load_song(index)

	def close(self):
		if self.audio_ready:
			pygame.mixer.music.stop()
			pygame.mixer.quit()
		self.window.destroy()


if __name__ == "__main__":
	app = tk.Tk()
	MusicPlayer(app)
	app.mainloop()

