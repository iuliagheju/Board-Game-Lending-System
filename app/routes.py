from datetime import datetime, timedelta
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import or_

from . import db
from .models import Comment, Game, GameNight, GameNightAttendee, Loan

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    total_games = Game.query.count()
    active_loans = Loan.query.filter_by(returned=False).count()
    upcoming_nights = GameNight.query.filter(GameNight.scheduled_for >= datetime.utcnow()).count()

    highlight_games = Game.query.order_by(Game.created_at.desc()).limit(3).all()
    return render_template(
        "home.html",
        total_games=total_games,
        active_loans=active_loans,
        upcoming_nights=upcoming_nights,
        highlight_games=highlight_games,
    )


@main_bp.route("/dashboard")
@login_required
def dashboard():
    active_loans = Loan.query.filter_by(user_id=current_user.id, returned=False).order_by(Loan.due_date).all()
    completed_loans = (
        Loan.query.filter_by(user_id=current_user.id, returned=True)
        .order_by(Loan.returned_at.desc().nullslast())
        .limit(5)
        .all()
    )
    nights = (
        GameNight.query.filter_by(organizer_id=current_user.id)
        .order_by(GameNight.scheduled_for)
        .all()
    )
    return render_template(
        "dashboard.html",
        active_loans=active_loans,
        completed_loans=completed_loans,
        nights=nights,
    )


@main_bp.route("/games")
def list_games():
    query = request.args.get("q", "").strip()
    status_filter = request.args.get("status")

    games_query = Game.query
    if query:
        like_term = f"%{query}%"
        games_query = games_query.filter(
            or_(Game.title.ilike(like_term), Game.description.ilike(like_term), Game.keywords.ilike(like_term))
        )

    games = games_query.order_by(Game.title).all()

    if status_filter == "available":
        games = [game for game in games if game.available_copies > 0]
    elif status_filter == "borrowed":
        games = [game for game in games if game.available_copies == 0]

    return render_template("games.html", games=games, query=query, status_filter=status_filter)


@main_bp.route("/games/<int:game_id>")
def game_detail(game_id):
    game = Game.query.get_or_404(game_id)
    comments = Comment.query.filter_by(game_id=game_id).order_by(Comment.created_at.desc()).all()
    nights = (
        GameNight.query.filter_by(game_id=game_id)
        .filter(GameNight.scheduled_for >= datetime.utcnow())
        .order_by(GameNight.scheduled_for)
        .all()
    )

    user_can_comment = False
    if current_user.is_authenticated:
        user_can_comment = Loan.query.filter_by(user_id=current_user.id, game_id=game_id).count() > 0

    return render_template(
        "game_detail.html",
        game=game,
        comments=comments,
        nights=nights,
        user_can_comment=user_can_comment,
    )


@main_bp.route("/games/<int:game_id>/borrow", methods=["POST"])
@login_required
def borrow_game(game_id):
    game = Game.query.get_or_404(game_id)

    existing_active = Loan.query.filter_by(user_id=current_user.id, game_id=game_id, returned=False).first()
    if existing_active:
        flash("You already have this game checked out.", "warning")
        return redirect(url_for("main.game_detail", game_id=game_id))

    if game.available_copies <= 0:
        flash("All copies are currently loaned out.", "warning")
        return redirect(url_for("main.game_detail", game_id=game_id))

    days = request.form.get("loan_days", type=int) or 7
    due_date = datetime.utcnow() + timedelta(days=max(days, 1))

    loan = Loan(user_id=current_user.id, game_id=game_id, due_date=due_date)
    db.session.add(loan)
    db.session.commit()
    flash("Enjoy your game!", "success")
    return redirect(url_for("main.dashboard"))


@main_bp.route("/loans/<int:loan_id>/return", methods=["POST"])
@login_required
def return_loan(loan_id):
    loan = Loan.query.get_or_404(loan_id)
    if not current_user.is_admin and loan.user_id != current_user.id:
        abort(403)
    if loan.returned:
        flash("Loan already closed.", "info")
    else:
        loan.mark_returned()
        db.session.commit()
        flash("Loan closed. Thanks!", "success")
    return redirect(request.referrer or url_for("main.dashboard"))


@main_bp.route("/games/<int:game_id>/comments", methods=["POST"])
@login_required
def add_comment(game_id):
    game = Game.query.get_or_404(game_id)
    content = request.form.get("content", "").strip()
    has_loan = Loan.query.filter_by(user_id=current_user.id, game_id=game_id).count() > 0

    if not has_loan:
        flash("You can only comment on games you have loaned.", "danger")
    elif not content:
        flash("Comment cannot be empty.", "warning")
    else:
        comment = Comment(content=content, user_id=current_user.id, game_id=game.id)
        db.session.add(comment)
        db.session.commit()
        flash("Comment posted.", "success")

    return redirect(url_for("main.game_detail", game_id=game_id))


@main_bp.route("/game-nights")
def game_nights():
    nights = (
        GameNight.query.filter(GameNight.scheduled_for >= datetime.utcnow())
        .order_by(GameNight.scheduled_for)
        .all()
    )
    return render_template("game_nights.html", nights=nights)


@main_bp.route("/game-nights/new", methods=["GET", "POST"])
@login_required
def new_game_night():
    game_id = request.args.get("game_id") or request.form.get("game_id")
    selected_game = Game.query.get(game_id) if game_id else None

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("location", "").strip()
        scheduled_raw = request.form.get("scheduled_for", "").strip()
        game_id = request.form.get("game_id", type=int)
        game = Game.query.get(game_id)

        if not all([title, location, scheduled_raw, game]):
            flash("All fields are required to plan a game night.", "warning")
        else:
            try:
                scheduled_for = datetime.fromisoformat(scheduled_raw)
            except ValueError:
                flash("Date must be in ISO format (YYYY-MM-DD HH:MM).", "warning")
            else:
                night = GameNight(
                    title=title,
                    description=description,
                    location=location,
                    scheduled_for=scheduled_for,
                    game_id=game.id,
                    organizer_id=current_user.id,
                )
                db.session.add(night)
                db.session.commit()
                flash("Game night scheduled!", "success")
                return redirect(url_for("main.game_nights"))

    games = Game.query.order_by(Game.title).all()
    return render_template("plan_game_night.html", games=games, selected_game=selected_game)


@main_bp.route("/game-nights/<int:night_id>/join", methods=["POST"])
@login_required
def join_game_night(night_id):
    night = GameNight.query.get_or_404(night_id)

    if night.is_past:
        flash("This game night is already in the past.", "warning")
        return redirect(request.referrer or url_for("main.game_nights"))

    existing = GameNightAttendee.query.filter_by(user_id=current_user.id, game_night_id=night.id).first()
    if existing:
        flash("You have already joined this game night.", "info")
    else:
        attendee = GameNightAttendee(user_id=current_user.id, game_night_id=night.id)
        db.session.add(attendee)
        db.session.commit()
        flash("You're in! See you there.", "success")

    return redirect(request.referrer or url_for("main.game_nights"))
