
from flask import Flask, render_template, request
import os
from werkzeug.utils import secure_filename
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def read_resume(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except:
        return ""

def rank_resumes(keyword_string):
    files = os.listdir(UPLOAD_FOLDER)
    resumes = [read_resume(os.path.join(UPLOAD_FOLDER, f)) for f in files]
    vectorizer = CountVectorizer().fit_transform([keyword_string] + resumes)
    vectors = vectorizer.toarray()
    cosine_matrix = cosine_similarity(vectors)
    scores = cosine_matrix[0][1:]
    ranked = sorted(zip(files, scores), key=lambda x: x[1], reverse=True)
    return ranked

@app.route("/", methods=["GET", "POST"])
def index():
    ranked_resumes = []
    if request.method == "POST":
        keyword_string = request.form.get("keywords", "")
        uploaded_files = request.files.getlist("resumes")
        for file in uploaded_files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        ranked_resumes = rank_resumes(keyword_string)
    return render_template("index.html", ranked_resumes=ranked_resumes)

if __name__ == "__main__":
    app.run(debug=True)
