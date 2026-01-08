import click

from . import db
from .models import Game, User


def register_cli_commands(app):
    @app.cli.command("init-db")
    def init_db_command():
        """Create database tables."""
        db.create_all()
        click.echo("Database initialized.")

    @app.cli.command("seed-data")
    def seed_data_command():
        """Populate the database with an admin user and sample games."""
        admin_email = "admin@ludoclub.local"
        admin = User.query.filter_by(email=admin_email).first()
        if not admin:
            admin = User(name="Admin", email=admin_email, is_admin=True)
            admin.set_password("adminpass")
            db.session.add(admin)

        sample_games = [
            {
                "title": "Catan",
                "publisher": "Kosmos",
                "designer": "Klaus Teuber",
                "description": "Trade, build, and settle on the island of Catan.",
                "keywords": "trading,resource,negotiation",
                "min_players": 3,
                "max_players": 4,
                "play_time": "60-90",
                "difficulty": "medium",
                "total_copies": 3,
            },
            {
                "title": "Azul",
                "publisher": "Plan B",
                "designer": "Michael Kiesling",
                "description": "Draft tiles and craft a beautiful mosaic for the King of Portugal.",
                "keywords": "pattern,abstract,families",
                "min_players": 2,
                "max_players": 4,
                "play_time": "30-45",
                "difficulty": "light",
                "total_copies": 2,
            },
            {
                "title": "Gloomhaven",
                "publisher": "Cephalofair",
                "designer": "Isaac Childres",
                "description": "Epic cooperative campaign full of tactical combat and leveling.",
                "keywords": "campaign,co-op,fantasy",
                "min_players": 1,
                "max_players": 4,
                "play_time": "120+",
                "difficulty": "heavy",
                "total_copies": 1,
            },
            {
                "title": "Ticket to Ride",
                "publisher": "Days of Wonder",
                "designer": "Alan R. Moon",
                "description": "Collect sets of train cards to claim routes across the map.",
                "keywords": "set-collection,family,trains",
                "min_players": 2,
                "max_players": 5,
                "play_time": "45-60",
                "difficulty": "light",
                "total_copies": 3,
            },
            {
                "title": "Monopoly",
                "publisher": "Hasbro",
                "designer": "Elizabeth Magie",
                "description": "Classic property trading and auction game of capitalism.",
                "keywords": "economy,auction,family",
                "min_players": 2,
                "max_players": 6,
                "play_time": "90+",
                "difficulty": "light",
                "total_copies": 2,
            },
            {
                "title": "Exploding Kittens",
                "publisher": "Exploding Kittens LLC",
                "designer": "Elan Lee",
                "description": "Push-your-luck party game with chaotic kitten defusing.",
                "keywords": "party,humor,push-your-luck",
                "min_players": 2,
                "max_players": 5,
                "play_time": "15",
                "difficulty": "light",
                "total_copies": 4,
            },
            {
                "title": "Unstable Unicorns",
                "publisher": "TeeTurtle",
                "designer": "Rami Badie",
                "description": "Build a unicorn army while sabotaging your friends.",
                "keywords": "take-that,party,card",
                "min_players": 2,
                "max_players": 8,
                "play_time": "30-45",
                "difficulty": "light",
                "total_copies": 2,
            },
            {
                "title": "221B Baker Street",
                "publisher": "Gibsons",
                "designer": "Jay Moriarty",
                "description": "Solve Holmesian mysteries by gathering clues around London.",
                "keywords": "deduction,mystery,classic",
                "min_players": 2,
                "max_players": 6,
                "play_time": "60-90",
                "difficulty": "medium",
                "total_copies": 1,
            },
            {
                "title": "Uno",
                "publisher": "Mattel",
                "designer": "Merle Robbins",
                "description": "Fast-paced shedding game of colorful cards and take-that actions.",
                "keywords": "family,shedding,party",
                "min_players": 2,
                "max_players": 10,
                "play_time": "20",
                "difficulty": "light",
                "total_copies": 5,
            },
            {
                "title": "Alias",
                "publisher": "Tactic",
                "designer": "Team Tactic",
                "description": "Explain words to your teammates without saying the exact term.",
                "keywords": "party,word,team",
                "min_players": 4,
                "max_players": 8,
                "play_time": "30",
                "difficulty": "light",
                "total_copies": 2,
            },
            {
                "title": "Zombie Kittens",
                "publisher": "Exploding Kittens LLC",
                "designer": "Exploding Kittens Team",
                "description": "Standalone expansion of Exploding Kittens with resurrecting cats.",
                "keywords": "party,humor,card",
                "min_players": 2,
                "max_players": 5,
                "play_time": "15",
                "difficulty": "light",
                "total_copies": 3,
            },
        ]

        for game_data in sample_games:
            if not Game.query.filter_by(title=game_data["title"]).first():
                game = Game(**game_data)
                db.session.add(game)

        db.session.commit()
        click.echo("Seed data created. Admin login: admin@ludoclub.local / adminpass")
