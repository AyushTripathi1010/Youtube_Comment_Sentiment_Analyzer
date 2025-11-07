from flask import Flask, request, jsonify, render_template, redirect, url_for, session, send_from_directory, flash
import yt
import os
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# Initialize the Flask application
app = Flask(__name__, static_folder='static')
app.secret_key = os.urandom(24)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///comments.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Initialize the SQLAlchemy extension
db = SQLAlchemy(app)


class Commenter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50))
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    profile_picture = db.Column(db.String(100))
    login_time = db.Column(db.DateTime, default=datetime.now)
    user_activities = db.relationship(
        'UserActivity', backref='commenter', lazy='dynamic')

    def commit(self):
        db.session.commit()

    def __repr__(self):
        return f"User(id={self.id}, first_name={self.first_name}, last_name={self.last_name}, email={self.email}, password={self.password})"


class UserActivity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    commenter_name = db.Column(db.String(100))
    df = db.Column(db.PickleType)
    video_url = db.Column(db.String(500))
    commenter_id = db.Column(db.Integer, db.ForeignKey('commenter.id'))

    def commit(self):
        db.session.commit()

    def __repr__(self):
        return f"User(Activity_id={self.id}, commenter_name={self.commenter_name}, video_url={self.video_url}, Comments={self.df})"


# Create the database tables if they don't exist
with app.app_context():
    db.create_all()


@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = Commenter.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['first_name'] = user.first_name
            session['profile_picture'] = user.profile_picture
            return redirect(url_for('sentiment'))
        else:
            flash(
                'Invalid credentials. Please register first if you are not registered.', 'error')
            return render_template('login.html')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        password = request.form['password']  # Get the plain-text password
        hashed_password = generate_password_hash(password)  # Hash the password
        profile_picture = request.files['profile_picture']
        profile_picture_path = os.path.join(
            app.config['UPLOAD_FOLDER'], profile_picture.filename)
        profile_picture.save(profile_picture_path)

        new_user = Commenter(first_name=first_name, last_name=last_name, email=email,
                             password=hashed_password, profile_picture=profile_picture.filename)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/sentiment')
def sentiment():
    return render_template('index.html')


@app.route('/get_comments', methods=['POST'])
#- Client-side JavaScript initiates a POST request to "/get_comments" with the video URL as the request body.'''
#- Server-side code processes the request, retrieves comments related to the video, and returns them in the response body.'''
#- Client-side JavaScript handles the response, checks for errors, and parses the response data as JSON.'''

def get_comments():
    video_url = request.form['video_url']
    # Call the selenium script with the video URL
    df = yt.extract_comments(video_url)
    comments = df.to_dict(orient='records')

    if 'user_id' in session:
        commenter_id = session['user_id']
        commenter_name = session['first_name']
    else:
        commenter_id = None
        commenter_name = "Anonymous"

    comment_detail = UserActivity(
        video_url=video_url,
        df=comments,
        commenter_id=commenter_id,
        commenter_name=commenter_name
    )
    db.session.add(comment_detail)
    db.session.commit()
    # Include the video URL in the response
    response = {
        "comments": comments,
        "video_url": video_url
    }
    return jsonify(response)


if __name__ == '__main__':
    app.run(debug=True)
