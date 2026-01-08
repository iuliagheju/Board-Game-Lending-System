from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash
from sqlalchemy import func

from . import db


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class User(db.Model, UserMixin, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

    loans = db.relationship("Loan", backref="user", lazy=True)
    comments = db.relationship("Comment", backref="user", lazy=True)
    game_nights = db.relationship("GameNight", backref="organizer", lazy=True)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Game(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    publisher = db.Column(db.String(120))
    designer = db.Column(db.String(120))
    description = db.Column(db.Text)
    keywords = db.Column(db.String(255))
    min_players = db.Column(db.Integer, default=1)
    max_players = db.Column(db.Integer)
    play_time = db.Column(db.String(50))
    difficulty = db.Column(db.String(50))
    total_copies = db.Column(db.Integer, default=1)

    loans = db.relationship("Loan", backref="game", lazy=True)
    comments = db.relationship("Comment", backref="game", lazy=True)
    game_nights = db.relationship("GameNight", backref="game", lazy=True)

    @property
    def active_loans(self):
        return [loan for loan in self.loans if not loan.returned]

    @property
    def available_copies(self):
        return max(self.total_copies - len(self.active_loans), 0)

    def keyword_matches(self, query: str) -> bool:
        lowered = query.lower()
        haystack = " ".join(filter(None, [self.title, self.description, self.keywords or ""])).lower()
        return lowered in haystack


class Loan(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    game_id = db.Column(db.Integer, db.ForeignKey("game.id"), nullable=False)
    borrowed_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    due_date = db.Column(db.DateTime, nullable=False)
    returned = db.Column(db.Boolean, default=False)
    returned_at = db.Column(db.DateTime)

    def mark_returned(self) -> None:
        self.returned = True
        self.returned_at = datetime.utcnow()


class Comment(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    game_id = db.Column(db.Integer, db.ForeignKey("game.id"), nullable=False)


class GameNight(db.Model, TimestampMixin):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    scheduled_for = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(150), nullable=False)
    game_id = db.Column(db.Integer, db.ForeignKey("game.id"), nullable=False)
    organizer_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    attendees = db.relationship(
        "GameNightAttendee",
        backref="game_night",
        lazy=True,
        cascade="all, delete-orphan",
    )

    @property
    def is_past(self) -> bool:
        return datetime.utcnow() > self.scheduled_for

    @property
    def attendee_count(self) -> int:
        return len(self.attendees)


class GameNightAttendee(db.Model, TimestampMixin):
    __table_args__ = (db.UniqueConstraint("user_id", "game_night_id", name="uq_gamenight_attendee"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    game_night_id = db.Column(db.Integer, db.ForeignKey("game_night.id"), nullable=False)
