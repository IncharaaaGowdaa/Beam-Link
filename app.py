from flask import Flask, request, render_template
from flask import Flask, render_template, request, redirect, url_for, session
import joblib
import re
import pickle
import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler
from flask_mysqldb import MySQL
import joblib
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.preprocessing import StandardScaler
from flask import send_from_directory
import MySQLdb.cursors
from dotenv import load_dotenv 

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Set the secret key
#app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

ALLOWED_EXTENSIONS = set(['png', 'jpg', 'jpeg', 'gif', 'bmp'])

# Load environment variables from .env file
load_dotenv()

# Enter your database connection details below
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'railway'
app.secret_key = "dont tell any one"

# Intialize MySQL
mysql = MySQL(app)

# Load models and encoders
with open("label_encoders.pkl", "rb") as f:
    label_encoders = pickle.load(f)

with open("scaler.pkl", "rb") as f:
    scaler = pickle.load(f)

with open("model.pkl", "rb") as f:
    model = pickle.load(f)






@app.route('/', methods=['GET', 'POST'])
def login():
    msg = ''
    # Check if "username" and "password" POST requests exist (user submitted form)
    if request.method == 'POST' and 'username' in request.form and 'password' in request.form:
        # Create variables for easy access
        username = request.form['username']
        password = request.form['password']

        # Check if account exists using MySQL
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM accounts WHERE username = %s AND password = %s', (username, password))
        account = cursor.fetchone()

        if account:
            session['loggedin'] = True
            session['id'] = account['id']
            session['username'] = account['username']
            return render_template('index.html')
        else:
            msg = 'Incorrect username/password!'
    return render_template('login.html', msg=msg)




@app.route('/register', methods=['GET', 'POST'])
def register():
    msg = ''
    if request.method == 'POST' and 'username' in request.form and 'password' in request.form and 'email' in request.form:
        username = request.form['username']
        password = request.form['password']
        email = request.form['email']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM accounts WHERE username = %s', (username,))
        account = cursor.fetchone()

        if account:
            msg = 'Account already exists!'
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            msg = 'Invalid email address!'
        elif not re.match(r'[A-Za-z0-9]+', username):
            msg = 'Username must contain only characters and numbers!'
        elif not username or not password or not email:
            msg = 'Please fill out the form!'
        else:
            cursor.execute('INSERT INTO accounts (username, password, email) VALUES (%s, %s, %s)', (username, password, email))
            mysql.connection.commit()
            msg = 'You have successfully registered!'
    elif request.method == 'POST':
        msg = 'Please fill out the form!'
    return render_template('register.html', msg=msg)

@app.route('/reset_password', methods=['GET', 'POST'])
def reset_password():
    msg = ''
    if request.method == 'POST' and 'username' in request.form and 'newpassword' in request.form and 'confirmpassword' in request.form:
        username = request.form['username']
        new_password = request.form['newpassword']
        confirm_password = request.form['confirmpassword']

        # Check if the user exists in the database
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM accounts WHERE username = %s', (username,))
        account = cursor.fetchone()

        if not account:
            msg = 'Account does not exist!'
        elif new_password != confirm_password:
            msg = 'Passwords do not match!'
        else:
            # Update the password
            cursor.execute('UPDATE accounts SET password = %s WHERE username = %s', (new_password, username))
            mysql.connection.commit()
            msg = 'Password successfully updated!'
    elif request.method == 'POST':
        msg = 'Please fill out the form!'

    return render_template('reset_password.html', msg=msg)

@app.route('/home')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/prediction')
def prediction():
    return render_template('service.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/causes', methods=['GET', 'POST'])
def causes():
    prediction = None
    suggestion = None

    if request.method == "POST":
        try:
            # Get form data
            from_location = request.form["From_Location"]
            to_location = request.form["To_Location"]
            capital = request.form["Capital"]
            longitude = float(request.form["Longitude"])
            latitude = float(request.form["Latitude"])
            avg_passengers = int(request.form["Avg_passengers"])
            no_of_trains_stopping = int(request.form["No_of_trains_stopping"])
            no_of_tracks = int(request.form["No_of_tracks"])
            population = int(request.form["Population"])
            no_of_trains_passing = int(request.form["No_of_trains_passing"])
            avg_train_speed = float(request.form["Avg_train_speed"])

            # Encode categorical variables
            from_location_encoded = label_encoders["From_Location"].transform([from_location])[0]
            to_location_encoded = label_encoders["To_Location"].transform([to_location])[0]
            capital_encoded = label_encoders["Capital"].transform([capital])[0]

            # Create feature array
            features = np.array([
                longitude, avg_passengers, no_of_trains_stopping, no_of_tracks, population,
                latitude, to_location_encoded, no_of_trains_passing, avg_train_speed,
                capital_encoded, from_location_encoded
            ]).reshape(1, -1)

            # Scale features
            features_scaled = scaler.transform(features)

            # Predict
            result = model.predict(features_scaled)[0]
            prediction = "Reliable Beam Found" if result == 1 else "Reliable Beam Not Found"

            # Generate suggestions based on input
            if result == 1:
                suggestion = (
                    "✅ The rail route seems structurally reliable.\n"
                    "💡 Continue regular inspections and monitor traffic load."
                )
            else:
                # Smart suggestions
                suggestion_parts = ["⚠️ The beam may be unreliable due to:"]

                if avg_train_speed > 120:
                    suggestion_parts.append("- High average train speed (reduce speed if possible).")
                if population > 2000000:
                    suggestion_parts.append("- Dense population near the location (reinforce structure).")
                if avg_passengers > 20000:
                    suggestion_parts.append("- Excessive daily passenger load (increase support infrastructure).")
                if no_of_tracks < 4:
                    suggestion_parts.append("- Fewer tracks causing congestion (evaluate expansion).")

                suggestion_parts.append("📌 Suggest inspection, load reduction, or structural reinforcement.")
                suggestion = "\n".join(suggestion_parts)

        except Exception as e:
            prediction = f"Error: {str(e)}"
            suggestion = None

    return render_template("causes.html", prediction=prediction, suggestion=suggestion)



@app.route('/donate')
def donate():
    return render_template('donate.html')

@app.route('/service')
def service():
    return render_template('service.html')



import plotly.express as px
import plotly.io as pio



@app.route('/eda', methods=['GET', 'POST'])
def eda():
    df = pd.read_csv("Indian_Railways_Transport_Dataset.csv")

    # Dropdown options
    from_locations = sorted(df["From_Location"].unique())
    to_locations = sorted(df["To_Location"].unique())
    chart_types = ["Scatter", "Bar", "Pie", "Line"]

    # Get selected values
    selected_from = request.form.get("From_Location", from_locations[0])
    selected_to = request.form.get("To_Location", to_locations[0])
    selected_chart = request.form.get("Chart_Type", "Scatter")

    # Filter data
    filtered_df = df[(df["From_Location"] == selected_from) & (df["To_Location"] == selected_to)]

    # Generate chart
    if selected_chart == "Scatter":
        fig = px.scatter(
            filtered_df, x="Avg_train_speed", y="Avg_passengers",
            size="Population", color="Capital",
            title=f"Scatter: Speed vs Passengers - {selected_from} → {selected_to}",
            hover_data=["No_of_tracks", "No_of_trains_passing"]
        )
    elif selected_chart == "Bar":
        fig = px.bar(
            filtered_df, x="Capital", y="Avg_passengers", color="Capital",
            title=f"Bar: Avg Passengers per Capital - {selected_from} → {selected_to}"
        )
    elif selected_chart == "Pie":
        fig = px.pie(
            filtered_df, names="Capital", values="Avg_passengers",
            title=f"Pie: Avg Passengers by Capital - {selected_from} → {selected_to}"
        )
    elif selected_chart == "Line":
        fig = px.line(
            filtered_df.sort_values("Avg_train_speed"), x="Avg_train_speed", y="Avg_passengers",
            title=f"Line: Speed vs Passengers - {selected_from} → {selected_to}"
        )
    else:
        fig = px.scatter(title="Invalid Chart Type Selected")

    graph_html = pio.to_html(fig, full_html=False)

    return render_template(
        "eda.html",
        graph_html=graph_html,
        from_locations=from_locations,
        to_locations=to_locations,
        chart_types=chart_types,
        selected_from=selected_from,
        selected_to=selected_to,
        selected_chart=selected_chart
    )



ALLOWED_EXTENSIONS = set(['png', 'jpg', 'jpeg', 'gif'])
class_names = ['Defective', 'Non defective']
img_height = 300
img_width = 300
def allowed_file(filename):
	return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.models import Sequential
from tensorflow import keras
import os
from tensorflow.keras.models import Sequential
from flask import Flask, render_template, request, redirect, url_for, session
import re
import os
from flask import Flask, flash, request, redirect, url_for, render_template
from werkzeug.utils import secure_filename
import matplotlib.pyplot as plt
import numpy as np
import cv2
import matplotlib.pyplot as plt
import numpy as np
import os
import PIL
import tensorflow as tf
from csv import writer
import pandas as pd
import joblib
from flask_material import Material
import cv2
import math
import cvzone
import torch
import torchvision
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
from torchvision.transforms import functional as F


UPLOAD_FOLDER = 'static/uploads/'

@app.route('/home2')
def home2():
    # Check if user is loggedin
        
        # User is loggedin show them the home page
    return render_template('predict.html')

@app.route('/upload_image2', methods=['POST'])
def upload_image2():
    if 'file' not in request.files:
        flash('No file part')
        return redirect(request.url)
    
    file = request.files['file']
    if file.filename == '':
        flash('No image selected for uploading')
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)

      
        lane = {
    'Defective': 'Unsuitable for transfusion; discard or send for further analysis.',
    'Non defective': 'Suitable for transfusion; proceed with standard compatibility checks.'
}


        # Define model structure
        model = Sequential([
            layers.experimental.preprocessing.Rescaling(1./255, input_shape=(img_height, img_width, 3)),
            layers.Conv2D(16, 3, padding='same', activation='relu'),
            layers.MaxPooling2D(),
            layers.Conv2D(32, 3, padding='same', activation='relu'),
            layers.MaxPooling2D(),
            layers.Conv2D(64, 3, padding='same', activation='relu'),
            layers.MaxPooling2D(),
            layers.Flatten(),
            layers.Dense(128, activation='relu'),
            layers.Dense(2)
        ])

        model.compile(
            optimizer='adam',
            loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True),
            metrics=['accuracy']
        )

        # Load pretrained weights
        model.load_weights("rail.h5")

        # Load and preprocess image
        img = keras.preprocessing.image.load_img(file_path, target_size=(img_height, img_width))
        img_array = keras.preprocessing.image.img_to_array(img)
        img_array = tf.expand_dims(img_array, 0)  # Create batch dimension

        # Predict
        predictions = model.predict(img_array)
        score = tf.nn.softmax(predictions[0])
        predicted_class_index = np.argmax(score)
        class_name = class_names[predicted_class_index]
        confidence = 100 * np.max(score)

        # Get suggestion
        suggestion = lane.get(class_name, "No suggestion available.")

        # Flash and render
        flash("This image is classified as '{}' with {:.2f}% confidence.".format(class_name, confidence))
        return render_template(
            'predict.html',
            filename=filename,
            class1=class_name,
            accuracy=confidence,
            suggestion=suggestion
        )
    else:
        flash('Allowed image types are -> png, jpg, jpeg, gif')
        return redirect(request.url)


        
@app.route('/display/<filename>')
def display_image(filename):
	#print('display_image filename: ' + filename)
	return redirect(url_for('static', filename='uploads/' + filename), code=301)

from flask import Flask, render_template
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

@app.route('/index1')
def index1():
    # Load dataset
    df = pd.read_csv("Indian_Railways_Transport_Dataset.csv")

    # Prepare data
    df["Route"] = df["From_Location"] + " ➔ " + df["To_Location"]

    # Create Scatter Mapbox
    fig = px.scatter_mapbox(
        df,
        lat="Latitude",
        lon="Longitude",
        color="Avg_passengers",              # Color scale
        size="No_of_trains_passing",         # Bubble size
        hover_name="Route",
        hover_data=["From_Location", "To_Location", "Avg_passengers", "No_of_trains_passing"],
        color_continuous_scale=px.colors.sequential.Rainbow,
        size_max=20,
        zoom=4,
        title="Indian Railways Transport Routes (Passengers & Trains)"
    )

    fig.update_layout(mapbox_style="open-street-map")
    fig.update_layout(margin={"r":0,"t":50,"l":0,"b":0})
    

    # Generate HTML
    graph_html = pio.to_html(fig, full_html=False)

    return render_template("map.html", graph_html=graph_html)

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
