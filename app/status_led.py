from PyQt5.QtGui import QMovie


class StatusLED:

    def __init__(self):
        self.movies = {}

    def set(self, label, gif):

        movie = QMovie(gif)
        label.setMovie(movie)
        movie.start()
        self.movies[label] = movie