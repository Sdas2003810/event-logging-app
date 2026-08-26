#imports
from flask import Flask, render_template, request,redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
import os
import datetime
import click


def create_app(test_config = None):
    
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_pyfile('config.py',silent=True)
    app.config.from_mapping(SECRET_KEY="dev")
    
    os.makedirs(app.instance_path,exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///event_database.db"
    
    class Base(DeclarativeBase):
        pass
    
    db = SQLAlchemy(model_class=Base)
    db.init_app(app)
    
    class Event(db.Model):
        id: Mapped[int] = mapped_column(primary_key=True)
        date: Mapped[str] = mapped_column(db.String)
        event: Mapped[str] = mapped_column(db.String)
        
    @click.command("init-db")
    def init_db_command():
        with app.app_context():
            db.create_all()
            click.echo("Database created successfully")
            
    app.cli.add_command(init_db_command)
    
    @app.route('/', methods=['GET', 'POST'])
    def home():
        if request.method == 'POST':
            db.session.add(
                Event (
                    date = datetime.datetime.now().__str__(),
                    event = request.form['eventBox']
                    )
            )
            db.session.commit()
            return redirect(url_for('home'))
        return render_template('home.html',
              eventsList = db.session.execute(
                  db.select(Event).order_by(Event.date)
              ).scalars().all() 
                              )             
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)

       