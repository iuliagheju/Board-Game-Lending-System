from datetime import datetime, timedelta
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from . import db
from .models import Comment, Game, Loan, User
from .utils import admin_required

admin_bp = Blueprint("admin", __name__, template_folder="templates/admin")


@admin_bp.before_request
def ensure_admin_access():
    if not current_user.is_authenticated or not current_user.is_admin:
        return redirect(url_for("auth.login"))


@admin_bp.route("/")
@admin_required
def dashboard():
    total_members = User.query.filter_by(is_admin=False).count()
    total_games = Game.query.count()
    open_loans = Loan.query.filter_by(returned=False).count()
    overdue_loans = Loan.query.filter(Loan.returned.is_(False), Loan.due_date < datetime.utcnow()).count()
    return render_template(
        "admin/dashboard.html",
        total_members=total_members,
        total_games=total_games,
        open_loans=open_loans,
        overdue_loans=overdue_loans,
    )


@admin_bp.route("/games", methods=["GET", "POST"])
@admin_required
def manage_games():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        publisher = request.form.get("publisher", "").strip()
        designer = request.form.get("designer", "").strip()
        description = request.form.get("description", "").strip()
        keywords = request.form.get("keywords", "").strip()
        min_players = request.form.get("min_players", type=int) or 1
        max_players = request.form.get("max_players", type=int)
        play_time = request.form.get("play_time", "").strip()
        difficulty = request.form.get("difficulty", "").strip()
        total_copies = request.form.get("total_copies", type=int) or 1

        if not title:
            flash("Title is required.", "warning")
        else:
            game = Game(
                title=title,
                publisher=publisher,
                designer=designer,
                description=description,
                keywords=keywords,
                min_players=min_players,
                max_players=max_players,
                play_time=play_time,
                difficulty=difficulty,
                total_copies=max(total_copies, 1),
            )
            db.session.add(game)
            db.session.commit()
            flash("Game added to the library.", "success")
            return redirect(url_for("admin.manage_games"))

    games = Game.query.order_by(Game.title).all()
    return render_template("admin/games.html", games=games)


@admin_bp.route("/loans", methods=["GET", "POST"])
@admin_required
def manage_loans():
    users = User.query.order_by(User.name).all()
    games = Game.query.order_by(Game.title).all()

    if request.method == "POST":
        user_id = request.form.get("user_id", type=int)
        game_id = request.form.get("game_id", type=int)
        days = request.form.get("loan_days", type=int) or 7

        user = User.query.get(user_id)
        game = Game.query.get(game_id)

        if not user or not game:
            flash("Select a valid member and game.", "warning")
        elif game.available_copies <= 0:
            flash("No copies available to loan.", "danger")
        else:
            due_date = datetime.utcnow() + timedelta(days=max(days, 1))
            loan = Loan(user_id=user.id, game_id=game.id, due_date=due_date)
            db.session.add(loan)
            db.session.commit()
            flash("Loan created.", "success")
            return redirect(url_for("admin.manage_loans"))

    active_loans = (
        Loan.query.filter_by(returned=False)
        .order_by(Loan.due_date)
        .all()
    )
    return render_template("admin/loans.html", users=users, games=games, active_loans=active_loans)


@admin_bp.route("/loans/<int:loan_id>/close", methods=["POST"])
@admin_required
def close_loan(loan_id):
    loan = Loan.query.get_or_404(loan_id)
    if loan.returned:
        flash("Loan is already closed.", "info")
    else:
        loan.mark_returned()
        db.session.commit()
        flash("Loan closed.", "success")
    return redirect(url_for("admin.manage_loans"))


@admin_bp.route("/comments", methods=["GET"])
@admin_required
def moderate_comments():
    comments = Comment.query.order_by(Comment.created_at.desc()).all()
    return render_template("admin/comments.html", comments=comments)


@admin_bp.route("/comments/<int:comment_id>/delete", methods=["POST"])
@admin_required
def delete_comment(comment_id):
    comment = Comment.query.get_or_404(comment_id)
    db.session.delete(comment)
    db.session.commit()
    flash("Comment removed.", "info")
    return redirect(url_for("admin.moderate_comments"))
